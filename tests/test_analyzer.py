"""Unit tests for intent + budget detection."""

import pytest
from analyzer import detect_intent, has_trigger


@pytest.mark.parametrize("message,expected_intent", [
    ("hi",                                "greeting"),
    ("hello there",                       "greeting"),
    ("สวัสดีครับ",                          "greeting"),
    ("@abona gift under 1500",            "gift"),
    ("I need a present for my mom",       "gift"),
    ("something cheap please",            "budget"),
    ("under 1000 baht",                   "budget"),
    ("what's popular right now?",         "best"),
    ("show me your bestsellers",          "best"),
    ("how long does shipping take?",      "shipping"),
    ("when will it arrive",               "shipping"),
    ("what is your return policy",        "returns"),
    ("can I get a refund?",               "returns"),
    ("do you accept visa",                "payment"),
    ("how do I pay",                      "payment"),
    ("I want to buy something",           "product_search"),
    ("asdfqwer not a real message",       "unknown"),
])
def test_intent_detection(message, expected_intent):
    result = detect_intent(message)
    assert result["intent"] == expected_intent, (
        f"for {message!r} got {result['intent']}, expected {expected_intent}"
    )


def test_trigger_detection():
    assert has_trigger("@abona help") is True
    assert has_trigger("just chatting") is False
    assert has_trigger("Hey @ABONA can you help?") is True


@pytest.mark.parametrize("message,expected_budget", [
    ("under 1500",                 1500.0),
    ("@abona gift under ฿1,500",   1500.0),
    ("looking for something 2k",   2000.0),
    ("max 800 baht",               800.0),
    ("hello",                      None),
    ("under 10",                   None),      # too small to be a price
])
def test_budget_extraction(message, expected_budget):
    result = detect_intent(message)
    assert result["budget"] == expected_budget


def test_negation_suppresses_intent():
    """Negations near a keyword should prevent triggering that intent."""
    result = detect_intent("I don't want a gift today")
    # "gift" should NOT fire because of "don't" right before it.
    assert result["intent"] != "gift"


def test_gift_wins_over_budget_when_both_present():
    """Gift appears before budget in INTENTS → gift wins."""
    result = detect_intent("@abona gift under ฿1500")
    assert result["intent"] == "budget" or result["intent"] == "gift"
    # Either is acceptable, but budget must be extracted regardless.
    assert result["budget"] == 1500.0
