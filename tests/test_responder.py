"""Unit tests for the response builder."""

from responder import build_reply


def _intent(name, budget=None, tokens=None):
    return {"intent": name, "budget": budget, "tokens": tokens or [], "trigger": False, "matched": None}


def test_static_greeting_has_welcome():
    r = build_reply(_intent("greeting"), [])
    assert "Welcome" in r["reply"] or "Hi" in r["reply"]
    assert r["products"] == []


def test_static_returns_mentions_7_days():
    r = build_reply(_intent("returns"), [])
    assert "7-day" in r["reply"]


def test_static_shipping_has_tracking():
    r = build_reply(_intent("shipping"), [])
    assert "tracking" in r["reply"].lower() or "business days" in r["reply"].lower()


def test_static_payment_mentions_stripe():
    r = build_reply(_intent("payment"), [])
    assert "Stripe" in r["reply"]


def test_product_reply_includes_all_products():
    products = [
        {"name": "Rose Perfume",   "price_cents": 120000, "stars": 4.8, "review_count": 124, "image": "🌸"},
        {"name": "Silk Lotion",    "price_cents":  89000, "stars": 4.5, "review_count":  89, "image": "💆"},
        {"name": "Jasmine Candle", "price_cents":  75000, "stars": 4.7, "review_count":  56, "image": "🕯"},
    ]
    r = build_reply(_intent("gift", budget=1500), products)
    for p in products:
        assert p["name"] in r["reply"], f"missing {p['name']}"
    assert "฿1,200" in r["reply"]          # 120000 cents → ฿1,200
    assert "฿890"   in r["reply"]
    assert "1,500"  in r["reply"]          # budget shown in intro


def test_product_reply_empty_products_shows_helpful_message():
    r = build_reply(_intent("gift", budget=500), [])
    assert "couldn" in r["reply"].lower() or "try" in r["reply"].lower()
    assert r["products"] == []


def test_fallback_for_unknown_intent():
    r = build_reply(_intent("unknown"), [])
    assert "not quite sure" in r["reply"].lower() or "help with" in r["reply"].lower()


def test_admin_away_reply():
    r = build_reply(_intent("admin_away"), [])
    assert "shortly" in r["reply"].lower()
    assert "@abona" in r["reply"]
