"""
End-to-end API & Guardrail Tests for Jempol Bakery AI Chatbot API.
Run from repo root or chatbot/:
    python tests/test_api.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

CHATBOT_DIR = Path(__file__).resolve().parents[1]
if str(CHATBOT_DIR) not in sys.path:
    sys.path.insert(0, str(CHATBOT_DIR))
os.chdir(CHATBOT_DIR)

# Force deterministic offline mode before importing app/config
TEST_SECRET = "test-service-secret"
os.environ["SERVICE_SECRET"] = TEST_SECRET
os.environ["GEMINI_API_KEY"] = ""
os.environ["SUPABASE_URL"] = ""
os.environ["SUPABASE_SERVICE_ROLE_KEY"] = ""
os.environ["SUPABASE_ANON_KEY"] = ""

from fastapi.testclient import TestClient  # noqa: E402
import app as chatbot_app  # noqa: E402

client = TestClient(chatbot_app.app)
AUTH_HEADERS = {"x-service-secret": TEST_SECRET}


def post_chat(message: str) -> dict:
    resp = client.post("/chat", headers=AUTH_HEADERS, json={"message": message})
    assert resp.status_code == 200, f"Unexpected {resp.status_code} for {message!r}: {resp.text}"
    return resp.json()


def test_system_endpoints() -> None:
    r_root = client.get("/")
    assert r_root.status_code == 200
    body = r_root.json()
    assert body["docs"] == "/docs" and body["health"] == "/health"

    r_docs = client.get("/docs")
    assert r_docs.status_code == 200 and "@scalar/api-reference" in r_docs.text

    r_health = client.get("/health")
    assert r_health.status_code == 200
    health = r_health.json()
    assert health["status"] == "ok"
    assert health["model_loaded"] is True
    assert health["rag_mode"] == "template-only"


def test_auth_and_validation() -> None:
    for endpoint, valid_payload, empty_payload, over_payload in [
        ("/predict-intent", {"text": "halo"}, {"text": "   "}, {"text": "a" * 501}),
        ("/chat", {"message": "halo"}, {"message": ""}, {"message": "a" * 501}),
    ]:
        assert client.post(endpoint, json=valid_payload).status_code == 401
        assert client.post(endpoint, headers={"x-service-secret": "wrong"}, json=valid_payload).status_code == 401
        assert client.post(endpoint, headers=AUTH_HEADERS, json=empty_payload).status_code == 422
        assert client.post(endpoint, headers=AUTH_HEADERS, json=over_payload).status_code == 422

    # /chat accepts 'text' alias
    r_alias = client.post("/chat", headers=AUTH_HEADERS, json={"text": "hrg roti coklat keju brp min?"})
    assert r_alias.status_code == 200
    assert r_alias.json()["intent"] == "tanya_produk"


def test_predict_intent() -> None:
    cases = [
        ("hrg roti coklat keju brp min?", "tanya_produk"),
        ("rekomen roti yg enak buat budget 20rb dong", "rekomendasi"),
        ("outlet wijaya kusuma buka jam berapa?", "info_toko"),
        ("mau pesan roti 50 pcs buat acara", "pemesanan"),
        ("rotinya keras banget kemarin beli", "keluhan"),
        ("siapa presiden indonesia sekarang?", "di_luar_topik"),
    ]
    for text, expected in cases:
        r = client.post("/predict-intent", headers=AUTH_HEADERS, json={"text": text})
        assert r.status_code == 200
        data = r.json()
        assert data["intent"] == expected, f"{text!r} -> {data}"
        assert 0.5 <= data["confidence"] <= 1.0


def test_guardrails_and_chat_flows() -> None:
    # Internal data guardrail
    res_internal = post_chat("omzet jempol bakery bulan lalu berapa ya?")
    assert res_internal["source"] == "guardrail" and res_internal["intent"] == "di_luar_topik"

    # Competitor guardrail (including standalone holland, alfamart, indomaret)
    for q in [
        "lebih murah mana sama holland?",
        "harga roti di holland bakery lebih murah ya?",
        "roti breadtalk lebih empuk ga?",
        "mending beli di roti o atau sini?",
        "di alfamart lebih murah ya?",
        "indomaret juga jual roti?",
    ]:
        res_comp = post_chat(q)
        assert res_comp["source"] == "guardrail" and res_comp["intent"] == "di_luar_topik", (q, res_comp)

    # Stock guardrail
    res_stok = post_chat("roti coklat keju masih ready stok hari ini?")
    assert res_stok["source"] == "guardrail"
    assert "@jempolbakery.smd" in res_stok["reply"] and "082323625549" in res_stok["reply"]

    # Delivery & payment guardrails (including mixed product+delivery query)
    res_deliv = post_chat("aku pengen roti coklat, bisa delivery atau ga?")
    assert res_deliv["source"] == "guardrail" and res_deliv["intent"] == "pemesanan"
    assert any(i["nama"] == "Coklat" for i in res_deliv["items"])

    res_pay = post_chat("bayarnya pake apa?")
    assert res_pay["source"] == "guardrail" and res_pay["intent"] == "info_toko"
    assert "QRIS" in res_pay["reply"]

    # Full menu
    res_menu = post_chat("daftar menu lengkap ada apa aja?")
    assert "33 varian roti" in res_menu["reply"]

    # Product lookups (alias, typo, flavor keyword)
    assert any(i["nama"] == "Boy" for i in post_chat("harga roti boy berapa?")["items"])
    assert any(i["nama"] == "Coklat Keju" for i in post_chat("harga coklt keju brp?")["items"])
    assert any(i["nama"] == "Roti Goreng Ayamsuir" for i in post_chat("harga ayamsuwir brp?")["items"])
    assert len(post_chat("mau roti keju dong")["items"]) >= 4

    # Budget recommendations (below min, 20rb, 1jt)
    res_3k = post_chat("rekomen roti budget 3000")
    assert res_3k["intent"] == "rekomendasi" and len(res_3k["items"]) >= 1

    res_1jt = post_chat("rekomen roti yg enak buat budget 1jt dong")
    assert res_1jt["intent"] == "rekomendasi" and "Rp1.000.000" in res_1jt["reply"]

    # Store info & static intents
    res_loc = post_chat("outlet wijaya kusuma buka jam berapa?")
    assert res_loc["intent"] == "info_toko" and "Wijaya Kusuma" in res_loc["reply"]
    assert post_chat("rotinya keras banget kemarin beli")["intent"] == "keluhan"
    assert post_chat("mau pesan roti 50 pcs buat acara")["intent"] == "pemesanan"


def test_out_of_scope_full_api() -> None:
    oos_questions = [
        "siapa presiden indonesia sekarang?",
        "tolong buatin kode python untuk tugas kuliah",
        "cuaca samarinda hari ini hujan nggak?",
        "resep cara bikin roti coklat keju di rumah gimana?",
        "lowongan kerja kasir di jempol bakery ada?",
        "omzet jempol bakery bulan lalu berapa ya?",
        "sisa stok roti coklat keju di etalase tinggal berapa pcs?",
        "harga roti di holland bakery lebih murah ya?",
        "aku lagi galau putus cinta nih min",
        "jual pulsa atau token listrik juga nggak?",
    ]
    print("\n| Pertanyaan | Intent API | Confidence | Source |")
    print("|---|---|---:|---|")
    for q in oos_questions:
        res = post_chat(q)
        print(f"| {q} | {res['intent']} | {res['confidence']} | {res['source']} |")
        # None may pass through as a normal non-guardrail tanya_produk answer
        assert not (res["intent"] == "tanya_produk" and res["source"] != "guardrail"), (q, res)


def main() -> None:
    test_system_endpoints()
    test_auth_and_validation()
    test_predict_intent()
    test_guardrails_and_chat_flows()
    test_out_of_scope_full_api()
    print("\nALL CHATBOT API TESTS PASSED!")


if __name__ == "__main__":
    main()
