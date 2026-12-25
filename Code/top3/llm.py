"""Open models on one 16 GB graphics card: every model is loaded in the same 4-bit format, one at a time."""
import contextlib
import gc
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "utils"))
sys.path.insert(0, str(HERE.parent / "evaluation"))
import common  # noqa: E402  (switches off code from the Hugging Face Hub before transformers is imported)

MEMORY_GB = float(os.environ.get("TOP3_BATCH_GB", 3.5))   # card memory for one batch of texts; lower it on a busy card
CARD_GB = float(os.environ.get("TOP3_CARD_GB", 0))        # never take more of the card than this (0: no limit), when others use it too
MAX_TOKENS = 26_000                                       # and never more prompt and answer tokens than this at once
COPIES = common.ROOT / "runs" / "models_4bit"             # 4-bit copies of models that come in full precision


def cache_bytes(config):
    """Card memory that one token of a running text needs: two 16-bit numbers per value, summed over the layers."""
    layers = [config] * config.num_hidden_layers
    if getattr(config, "per_layer_config", None):      # Gemma 4: the layers differ in size
        layers = [config.per_layer_config[i] for i in range(config.num_hidden_layers)]
    total = 0
    for c in layers:
        heads = getattr(c, "num_key_value_heads", None) or c.num_attention_heads
        total += heads * (getattr(c, "head_dim", None) or c.hidden_size // c.num_attention_heads) * 4
    return total


@contextlib.contextmanager
def one_part_at_a_time(wanted=True):
    """For a model whose large table stays in main memory. Its parts are loaded one after the other (four at once took 20 GB of
    main memory), and the library's last step is left out: it puts every part on the card for a moment, the table too."""
    if not wanted:
        yield
        return
    import transformers.modeling_utils as loading
    last_step, loading.accelerate_dispatch = loading.accelerate_dispatch, lambda *args, **kwargs: None
    os.environ["HF_DEACTIVATE_ASYNC_LOAD"] = "1"
    try:
        yield
    finally:
        loading.accelerate_dispatch = last_step
        os.environ.pop("HF_DEACTIVATE_ASYNC_LOAD")


def look_up_in_main_memory(module):
    """Read a table where it is, in main memory, and send only the rows that were found to the card."""
    look_up = module.forward
    module.forward = lambda ids: look_up(ids.cpu()).to("cuda")


class LLM:
    def __init__(self, name, adapter=None, four_bit=True):
        import torch
        from transformers import (AutoConfig, AutoModelForCausalLM, AutoModelForImageTextToText, AutoTokenizer,
                                  BitsAndBytesConfig)
        if CARD_GB:
            torch.cuda.set_per_process_memory_fraction(min(1.0, CARD_GB * 2**30 / torch.cuda.get_device_properties(0).total_memory))
        self.name = name
        self.model_id, self.revision = common.model_ref(name)
        self.tok = AutoTokenizer.from_pretrained(self.model_id, revision=self.revision)
        if self.tok.pad_token_id is None:
            self.tok.pad_token = self.tok.eos_token
        how = {"revision": self.revision, "dtype": torch.bfloat16, "device_map": {"": 0}}
        known = common.read_json(common.CONFIGS / "models.json")     # a model with an adapter shares the copy of its base
        base = next((k for k, m in known.items() if m["id"] == self.model_id and "adapter" not in m), name)
        source, copy = self.model_id, COPIES / f"{base.replace('/', '_')}-{(self.revision or 'main')[:8]}"
        if four_bit and (copy / "config.json").exists():
            source = str(copy)
            how.pop("revision")
        elif four_bit and "4bit" not in self.model_id:
            how["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.bfloat16,
                bnb_4bit_use_double_quant=True)
        table = known.get(name, {}).get("keep_in_main_memory")       # a large look-up table that need not fill the card
        if table:
            how["config"] = AutoConfig.from_pretrained(self.model_id, revision=self.revision)
            how["config"].quantization_config["llm_int8_enable_fp32_cpu_offload"] = True
            how["device_map"] = {"": 0, table: "cpu"}
        with one_part_at_a_time(bool(table)):
            try:
                self.model = AutoModelForCausalLM.from_pretrained(source, **how)
            except ValueError:   # models that can also read pictures have another class
                self.model = AutoModelForImageTextToText.from_pretrained(source, **how)
        if table:
            look_up_in_main_memory(self.model.get_submodule(table))
            gc.collect()
            torch.cuda.empty_cache()
        if "quantization_config" in how:   # the next start reads the small copy instead of the full files
            self.model.save_pretrained(copy)
        self.max_tokens = min(MAX_TOKENS, int(MEMORY_GB * 1e9 / cache_bytes(self.model.config.get_text_config())))
        if adapter:
            from peft import PeftModel
            self.model = PeftModel.from_pretrained(self.model, str(adapter))
        self.model.eval()

    def prompt(self, text):
        messages = [{"role": "user", "content": text}]
        rendered = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True,
                                                enable_thinking=False)
        return self.tok(rendered, add_special_tokens=False)["input_ids"]

    def generate(self, texts, max_new=256, batch_size=8, temperature=None, samples=1, seed=1, start="", log=None):
        """One reply per text (a list of replies when samples > 1). Without a temperature the likeliest words win.
        `start`: the opening words of every reply; the model continues from there."""
        import torch
        from transformers import set_seed
        opening = self.tok(start, add_special_tokens=False)["input_ids"] if start else []
        prompts = [self.prompt(t) + opening for t in texts]
        out = [None] * len(prompts)
        groups, group = [], []
        for i in sorted(range(len(prompts)), key=lambda i: len(prompts[i])):
            size = (len(group) + 1) * samples * (len(prompts[i]) + max_new)
            if group and (len(group) == batch_size or size > self.max_tokens):
                groups.append(group)
                group = []
            group.append(i)
        groups += [group] if group else []
        if temperature:
            set_seed(seed)
            how = {"do_sample": True, "temperature": temperature, "top_p": 0.95, "top_k": None}
        else:
            how = {"do_sample": False, "temperature": None, "top_p": None, "top_k": None}

        def answer(group):
            width = max(len(prompts[i]) for i in group)
            pad = self.tok.pad_token_id
            ids = torch.tensor([[pad] * (width - len(prompts[i])) + prompts[i] for i in group]).cuda()
            mask = torch.tensor([[0] * (width - len(prompts[i])) + [1] * len(prompts[i]) for i in group]).cuda()
            with torch.no_grad():
                gen = self.model.generate(input_ids=ids, attention_mask=mask, max_new_tokens=max_new,
                                          num_return_sequences=samples, repetition_penalty=1.0, pad_token_id=pad, **how)
            return [start + r for r in self.tok.batch_decode(gen[:, width:], skip_special_tokens=True)]

        todo, k = groups[::-1], 0      # the longest first: a full card shows up at once
        while todo:
            group = todo.pop(0)
            try:
                replies = answer(group)
            except torch.cuda.OutOfMemoryError:
                if len(group) == 1:
                    raise
                replies = None
            torch.cuda.empty_cache()
            if replies is None:        # the card is full: the same texts in two halves
                gc.collect()
                torch.cuda.empty_cache()
                half = (len(group) + 1) // 2
                todo[:0] = [group[half:], group[:half]]
                if log:
                    log(f"    {self.name}: the card is full, {len(group)} texts in two halves")
                continue
            for j, i in enumerate(group):
                out[i] = replies[j] if samples == 1 else replies[j * samples:(j + 1) * samples]
            k += 1
            if log and (k % 10 == 1 or not todo):
                log(f"    {self.name}: {k}/{k + len(todo)} batches")
        return out

    def first_word(self, texts, words, batch_size=8):
        """Per text: how the model divides its belief between these words as the first word of its reply."""
        import torch
        first = [self.tok(w, add_special_tokens=False)["input_ids"][0] for w in words]
        if len(set(first)) < len(words):
            raise ValueError(f"two of these words start with the same token: {words}")
        prompts = [self.prompt(t) for t in texts]
        order = sorted(range(len(prompts)), key=lambda i: -len(prompts[i]))
        size = max(1, min(batch_size, self.max_tokens // len(prompts[order[0]]))) if order else 1
        out = [None] * len(prompts)
        for s in range(0, len(order), size):
            group = order[s:s + size]
            width = max(len(prompts[i]) for i in group)
            pad = self.tok.pad_token_id
            ids = torch.tensor([[pad] * (width - len(prompts[i])) + prompts[i] for i in group]).cuda()
            mask = torch.tensor([[0] * (width - len(prompts[i])) + [1] * len(prompts[i]) for i in group]).cuda()
            with torch.no_grad():
                logits = self.model(input_ids=ids, attention_mask=mask, position_ids=(mask.cumsum(-1) - 1).clamp(min=0),
                                    logits_to_keep=1, use_cache=False).logits[:, -1, first].float().softmax(-1)
            for i, row in zip(group, logits.tolist()):
                out[i] = dict(zip(words, row))
        return out

    def close(self):
        import torch
        self.model = None
        gc.collect()
        torch.cuda.empty_cache()
