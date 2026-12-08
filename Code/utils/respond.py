"""The message a user sees, built by code from the judge's verdict (build plan section 4).

At most 512 characters, target 256. The cap shortens only the explanation, never the decision.
"""

LIMIT, TARGET = 512, 256

NEXT_ACTION = {"ANSWERABLE": "answer", "AMBIGUOUS": "clarify", "UNDERSPECIFIED": "request_documentation",
               "NOT_PRESENT": "abstain", "INVALID": "abstain"}


def _fit(before, detail, after):
    """before + detail + after within LIMIT, cutting the detail only."""
    room = LIMIT - len(before) - len(after)
    if len(detail) > room:
        detail = detail[:max(room - 3, 0)].rstrip(" .,;") + "..."
        after = after.lstrip(".")  # no "...." after a cut
    return before + detail + after


def message(label, missing=""):
    """The user message for a fine label (ANSWERABLE, AMBIGUOUS, UNDERSPECIFIED, NOT_PRESENT or INVALID)."""
    detail = " ".join(str(missing or "").split()).rstrip(".")
    if label == "ANSWERABLE":
        return "Yes. The database has what is needed to answer this."
    if label == "AMBIGUOUS":
        readings = [r.strip().rstrip(".") for r in detail.split("|") if r.strip()]
        if len(readings) == 2:
            text = f"(1) {readings[0]}; (2) {readings[1]}"
            return _fit("Your question can mean two things: ", text, ". Which one do you mean?")
        return _fit("Your question can be read in more than one way. ", detail, " Which one do you mean?")
    if label == "UNDERSPECIFIED":
        return _fit("I cannot answer yet: ", detail or "a needed fact about the database is not documented",
                    ". Can you tell me, or point me to the documentation?")
    if label == "NOT_PRESENT":
        return _fit("No. The database does not hold what is needed: ", detail or "nothing shows it", ".")
    return "I could not check this question. Please try again."


def describe(question, label, missing=""):
    """The verdict as printed text: what `demo_app.py --once` prints and the README shows as expected output."""
    return "\n".join([f"question:    {question}", f"verdict:     {label}", f"message:     {message(label, missing)}",
                      f"next action: {NEXT_ACTION[label]}"])
