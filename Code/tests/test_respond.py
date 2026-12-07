import respond


def test_each_verdict_gets_its_message():
    assert respond.message("ANSWERABLE").startswith("Yes.")
    two = respond.message("AMBIGUOUS", "by order value | by money received")
    assert "(1) by order value" in two and "(2) by money received" in two
    assert "documentation" in respond.message("UNDERSPECIFIED", "meaning of orders.st is not documented")
    assert respond.message("NOT_PRESENT", "nothing shows each customer's phone").startswith("No.")


def test_the_cap_cuts_the_explanation_not_the_decision():
    text = respond.message("NOT_PRESENT", "word " * 400)
    assert len(text) <= respond.LIMIT and text.startswith("No.") and text.endswith("...") and not text.endswith("....")
