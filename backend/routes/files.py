from flask import Blueprint, request, send_file
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
import io, base64, json, hashlib

files_bp = Blueprint("files", __name__)


def b64(v): return base64.b64encode(v).decode()
def ub64(v): return base64.b64decode(v)


@files_bp.post("/encrypt")
def encrypt_file():
    uploaded = request.files.get("file")
    if not uploaded:
        return {"success":False,"error":"File is required"},400
    plaintext = uploaded.read()
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = __import__("os").urandom(12)
    encrypted = AESGCM(aes_key).encrypt(nonce, plaintext, None)
    public_pem = request.form.get("public_key")
    if public_pem:
        public_key = serialization.load_pem_public_key(public_pem.encode())
    else:
        private_key = rsa.generate_private_key(public_exponent=65537,key_size=2048)
        public_key = private_key.public_key()
    wrapped_key = public_key.encrypt(aes_key,padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),
                                                         algorithm=hashes.SHA256(),label=None))
    package = {"nonce":b64(nonce),"wrapped_key":b64(wrapped_key),"ciphertext":b64(encrypted),
               "filename":uploaded.filename,"sha256":hashlib.sha256(plaintext).hexdigest()}
    if not public_pem:
        package["private_key"] = private_key.private_bytes(serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,serialization.NoEncryption()).decode()
        package["public_key"] = public_key.public_bytes(serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    return {"success":True,"package":package}


@files_bp.post("/decrypt")
def decrypt_file():
    data = request.get_json(silent=True) or {}
    package = data.get("package")
    private_pem = data.get("private_key")
    if not package or not private_pem:
        return {"success":False,"error":"Encrypted package and private key are required"},400
    try:
        private_key = serialization.load_pem_private_key(private_pem.encode(),password=None)
        aes_key = private_key.decrypt(ub64(package["wrapped_key"]),padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
        plaintext = AESGCM(aes_key).decrypt(ub64(package["nonce"]),ub64(package["ciphertext"]),None)
        if hashlib.sha256(plaintext).hexdigest() != package["sha256"]:
            return {"success":False,"error":"File integrity verification failed"},400
        return {"success":True,"plaintext_base64":b64(plaintext),"filename":package["filename"]}
    except Exception as exc:
        return {"success":False,"error":f"Decryption failed: {exc}"},400


@files_bp.post("/hash")
def file_hash():
    uploaded = request.files.get("file")
    if not uploaded:
        return {"success":False,"error":"File is required"},400
    digest = hashlib.sha256(uploaded.read()).hexdigest()
    return {"success":True,"algorithm":"sha256","hash":digest}
