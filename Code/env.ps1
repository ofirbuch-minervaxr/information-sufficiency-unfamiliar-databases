# Session settings for this project (nothing is changed permanently).
# Use from the repository root:
#   . .\Code\env.ps1
#   & "D:\venvs\suff312\Scripts\Activate.ps1"

$env:HF_HOME = "D:\hf"                        # Hugging Face cache (model weights), outside the repository
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = "1"    # Windows without developer mode cannot make symlinks
$env:PYTHONUTF8 = "1"                         # read and write UTF-8 everywhere
$env:USE_HUB_KERNELS = "NO"                   # transformers must not download and run code from the Hub
