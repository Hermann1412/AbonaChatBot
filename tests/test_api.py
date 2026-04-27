"""End-to-end tests against the FastAPI app using TestClient."""

import pytest

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_health():
    r = client.get("/")
    assert r.status_code == 200
    j = r.json()
    assert j["status"] == "ok"
    assert "endpoints" in j


def test_analyze_greeting():
    r = client.post("/analyze", json={"message": "hello"})
    assert r.status_code == 200
    j = r.json()
    assert j["intent"] == "greeting"
    assert "@abona" in j["reply"]


def test_analyze_gift_with_budget_returns_products():
    r = client.post("/analyze", json={"message": "@abona gift under ฿1500"})
    assert r.status_code == 200
    j = r.json()
    assert j["budget"] == 1500.0
    assert len(j["products"]) > 0
    for p in j["products"]:
        assert p["price_cents"] <= 150000, "a product exceeds the ฿1500 budget"


def test_analyze_return_policy():
    r = client.post("/analyze", json={"message": "what is your return policy?"})
    j = r.json()
    assert j["intent"] == "returns"
    assert "7-day" in j["reply"]


def test_analyze_force_auto_reply():
    r = client.post("/analyze", json={"message": "hello", "force_auto_reply": True})
    j = r.json()
    assert j["intent"] == "admin_away"
    assert "shortly" in j["reply"].lower()


def test_analyze_best():
    r = client.post("/analyze", json={"message": "show me your bestsellers"})
    j = r.json()
    assert j["intent"] == "best"
    assert len(j["products"]) > 0
    # "best" should return stars >= 4.5
    for p in j["products"]:
        assert p["stars"] >= 4.5


def test_analyze_unknown_returns_fallback():
    r = client.post("/analyze", json={"message": "qwerty gibberish zzz"})
    j = r.json()
    assert j["intent"] == "unknown"
    assert j["products"] == []
