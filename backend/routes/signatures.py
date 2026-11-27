from flask import Blueprint, request
from cryptography.hazmat.primitives.asymmetric import rsa, ec, ed25519, padding
from cryptography.hazmat.primitives import hashes, serialization
import base64

signatures_bp = Blueprint("signatures", __name__)


def b64(data):
    return base64.b64encode(data).decode()


def ub64(data):
    return base64.b64decode(data)


@signatures_bp.post("/generate-key")
def generate_key():
    data = request.get_json(silent=True) or {}
    kind = data.get("algorithm","ed25519").lower()
    if kind == "rsa":
        key = rsa.generate_private_key(public_exponent=65537,key_size=2048)
    elif kind == "ecdsa":
        key = ec.generate_private_key(ec.SECP256R1())
    else:
        key = ed25519.Ed25519PrivateKey.generate()
    private = key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption())
    public = key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo)
    return {"success":True,"private_key":private.decode(),"public_key":public.decode()}


@signatures_bp.post("/<algorithm>/<operation>")
def sign_verify(algorithm, operation):
    data = request.get_json(silent=True) or {}
    message = data.get("message","").encode()
    try:
        if operation == "sign":
            key = serialization.load_pem_private_key(data["private_key"].encode(),password=None)
            if algorithm.lower()=="rsa":
                sig = key.sign(message,padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                                   salt_length=padding.PSS.MAX_LENGTH),hashes.SHA256())
            elif algorithm.lower()=="ecdsa":
                sig = key.sign(message,ec.ECDSA(hashes.SHA256()))
            else:
                sig = key.sign(message)
            return {"success":True,"signature":b64(sig)}
        key = serialization.load_pem_public_key(data["public_key"].encode())
        sig = ub64(data["signature"])
        if algorithm.lower()=="rsa":
            key.verify(sig,message,padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                                               salt_length=padding.PSS.MAX_LENGTH),hashes.SHA256())
        elif algorithm.lower()=="ecdsa":
            key.verify(sig,message,ec.ECDSA(hashes.SHA256()))
        else:
            key.verify(sig,message)
        return {"success":True,"valid":True}
    except Exception as exc:
        if operation == "verify":
            return {"success":True,"valid":False,"error":"Signature verification failed"}
        return {"success":False,"error":str(exc)},400
