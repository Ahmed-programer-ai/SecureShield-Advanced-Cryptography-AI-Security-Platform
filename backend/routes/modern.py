from flask import Blueprint, request, current_app
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding, ec, ed25519, ed448, dh, x25519
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature, decode_dss_signature
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding
import base64, hashlib, hmac, json, os, secrets, time

modern_bp = Blueprint("modern", __name__)
symmetric_bp = modern_bp
asymmetric_bp = modern_bp


def b64(data):
    return base64.b64encode(data).decode()


def unb64(data):
    return base64.b64decode(data)


@modern_bp.post("/symmetric/generate-key")
def symmetric_key():
    data = request.get_json(silent=True) or {}
    bits = int(data.get("bits", 256))
    if bits not in (128, 192, 256):
        return {"success": False, "error": "AES key size must be 128, 192, or 256 bits"}, 400
    key = secrets.token_bytes(bits // 8)
    nonce = secrets.token_bytes(12)
    return {"success": True, "key": b64(key), "nonce": b64(nonce)}


@modern_bp.post("/symmetric/<algorithm>/<operation>")
def symmetric(algorithm, operation):
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    try:
        key = unb64(data["key"])
    except Exception:
        return {"success": False, "error": "Valid base64 key is required"}, 400
    mode_name = data.get("mode", "GCM").upper()
    try:
        if algorithm.upper() == "CHACHA20":
            nonce = unb64(data["nonce"])
            cipher = Cipher(algorithms.ChaCha20(key, nonce), mode=None)
            func = cipher.encryptor() if operation == "encrypt" else cipher.decryptor()
            result = func.update(text.encode()) + func.finalize()
            return {"success": True, "result": b64(result), "nonce": b64(nonce)}
        if algorithm.upper() == "AES-128":
            key = key[:16].ljust(16, b"\0")
        elif algorithm.upper() == "AES-192":
            key = key[:24].ljust(24, b"\0")
        elif algorithm.upper() in ("AES-256", "AES"):
            key = key[:32].ljust(32, b"\0")
        else:
            return {"success": False, "error": f"Unsupported algorithm: {algorithm}"}, 400
        if mode_name == "ECB":
            cipher_mode = modes.ECB()
        else:
            iv = unb64(data.get("iv") or b64(secrets.token_bytes(16)))
            if len(iv) != 16:
                return {"success": False, "error": "IV must be 16 bytes"}, 400
            cipher_mode = {
                "CBC": modes.CBC(iv), "CFB": modes.CFB(iv), "OFB": modes.OFB(iv),
                "CTR": modes.CTR(iv),
            }.get(mode_name)
            if cipher_mode is None:
                if mode_name == "GCM":
                    cipher_mode = modes.GCM(iv)
                else:
                    return {"success": False, "error": "Unsupported AES mode"}, 400
        cipher = Cipher(algorithms.AES(key), cipher_mode)
        if operation == "encrypt":
            encryptor = cipher.encryptor()
            result = encryptor.update(text.encode()) + encryptor.finalize()
            payload = {"success": True, "result": b64(result)}
            if mode_name == "GCM":
                payload["tag"] = b64(encryptor.tag)
                payload["iv"] = b64(iv)
            elif mode_name != "ECB":
                payload["iv"] = b64(iv)
            return payload
        if operation == "decrypt":
            if mode_name == "GCM":
                tag = unb64(data["tag"])
                cipher_mode = modes.GCM(iv, tag)
                cipher = Cipher(algorithms.AES(key), cipher_mode)
            decryptor = cipher.decryptor()
            plaintext = decryptor.update(unb64(text)) + decryptor.finalize()
            return {"success": True, "result": plaintext.decode("utf-8")}
        return {"success": False, "error": "Operation must be encrypt or decrypt"}, 400
    except ValueError as exc:
        return {"success": False, "error": f"Authentication or key error: {exc}"}, 400
    except Exception as exc:
        return {"success": False, "error": str(exc)}, 400


@modern_bp.post("/asymmetric/rsa/generate")
def rsa_generate():
    data = request.get_json(silent=True) or {}
    bits = int(data.get("bits", 2048))
    if bits not in (2048, 3072, 4096):
        return {"success": False, "error": "RSA size must be 2048, 3072, or 4096"}, 400
    key = rsa.generate_private_key(public_exponent=65537, key_size=bits)
    private = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                serialization.NoEncryption()).decode()
    public = key.public_key().public_bytes(serialization.Encoding.PEM,
                                           serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    return {"success": True, "private_key": private, "public_key": public}


@modern_bp.post("/asymmetric/rsa/<operation>")
def rsa_operation(operation):
    data = request.get_json(silent=True) or {}
    try:
        public_pem = data["public_key"].encode()
        public = serialization.load_pem_public_key(public_pem)
        if operation == "encrypt":
            ciphertext = public.encrypt(data["text"].encode(), padding.OAEP(
                mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
            return {"success": True, "result": b64(ciphertext)}
        private = serialization.load_pem_private_key(data["private_key"].encode(), password=None)
        plaintext = private.decrypt(unb64(data["text"]), padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
        return {"success": True, "result": plaintext.decode()}
    except Exception as exc:
        return {"success": False, "error": str(exc)}, 400


@modern_bp.post("/asymmetric/x25519/exchange")
def x25519_exchange():
    data = request.get_json(silent=True) or {}
    if "private1" not in data:
        private1 = x25519.X25519PrivateKey.generate()
        private2 = x25519.X25519PrivateKey.generate()
        public1 = private1.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        public2 = private2.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        secret1 = private1.exchange(private2.public_key())
        secret2 = private2.exchange(private1.public_key())
        if secret1 != secret2:
            raise RuntimeError("Key exchange mismatch")
        return {"success": True, "public1": b64(public1), "public2": b64(public2),
                "shared_secret": b64(secret1)}
    return {"success": False, "error": "Use exchange endpoint with generated public values"}
