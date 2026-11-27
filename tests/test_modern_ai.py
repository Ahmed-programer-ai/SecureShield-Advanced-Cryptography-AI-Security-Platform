import base64
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app import app
from backend.routes.ai import password_strength


def test_aes_gcm_api_round_trip():
    client = app.test_client()
    key_response = client.post("/api/symmetric/generate-key", json={"bits":256}).get_json()
    key = key_response["key"]
    encrypted = client.post("/api/symmetric/AES-256/encrypt",
                            json={"text":"secure message","key":key,"mode":"GCM"}).get_json()
    decrypted = client.post("/api/symmetric/AES-256/decrypt",
                            json={"text":encrypted["result"],"key":key,"mode":"GCM",
                                  "iv":encrypted["iv"],"tag":encrypted["tag"]}).get_json()
    assert decrypted["result"] == "secure message"


def test_aes_gcm_tampering_detected():
    client=app.test_client()
    key=client.post("/api/symmetric/generate-key",json={"bits":256}).get_json()["key"]
    encrypted=client.post("/api/symmetric/AES-256/encrypt",
                          json={"text":"secure","key":key,"mode":"GCM"}).get_json()
    tampered=encrypted["tag"][:-1]+("A" if encrypted["tag"][-1]!="A" else "B")
    response=client.post("/api/symmetric/AES-256/decrypt",
                         json={"text":encrypted["result"],"key":key,"mode":"GCM",
                               "iv":encrypted["iv"],"tag":tampered})
    assert response.status_code==400


def test_hash_api_and_verification():
    client=app.test_client()
    generated=client.post("/api/hashing/sha256",json={"text":"hello"}).get_json()
    compared=client.post("/api/hashing/compare",
                         json={"text":"hello","hash":generated["result"],"algorithm":"sha256"}).get_json()
    assert compared["match"] is True


def test_signature_api():
    client=app.test_client()
    keys=client.post("/api/signatures/generate-key",json={"algorithm":"ed25519"}).get_json()
    signed=client.post("/api/signatures/ed25519/sign",json={
        "message":"important","private_key":keys["private_key"]}).get_json()
    verified=client.post("/api/signatures/ed25519/verify",json={
        "message":"important","public_key":keys["public_key"],"signature":signed["signature"]}).get_json()
    modified=client.post("/api/signatures/ed25519/verify",json={
        "message":"changed","public_key":keys["public_key"],"signature":signed["signature"]}).get_json()
    assert verified["valid"] is True
    assert modified["valid"] is False


def test_password_analyzer():
    strong=password_strength("Correct-Horse-Battery-9")
    weak=password_strength("password")
    assert strong["entropy_bits"]>weak["entropy_bits"]
    assert weak["strength"]=="Very Weak"


def test_ai_endpoints():
    client=app.test_client()
    phishing=client.post("/api/ai/phishing",json={"url":"http://bank-security-alert.xyz/verify"}).get_json()
    message=client.post("/api/ai/message",json={"text":"URGENT verify your account now"}).get_json()
    assert "classification" in phishing
    assert "classification" in message
