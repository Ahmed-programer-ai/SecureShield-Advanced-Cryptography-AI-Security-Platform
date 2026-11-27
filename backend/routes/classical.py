from flask import Blueprint, request, current_app
import time
from backend.database.db import get_db
from backend.crypto.classical import substitution, transposition


classical_bp = Blueprint("classical", __name__)


@classical_bp.get("/algorithms")
def algorithms():
    return {
        "success": True,
        "substitution": ["caesar", "rot13", "additive", "multiplicative", "affine",
                         "autokey", "playfair", "hill", "vigenere", "otp"],
        "transposition": ["rail-fence", "block", "keyed-columnar",
                          "combined", "double-transposition"],
    }


@classical_bp.post("/<algorithm>/<operation>")
def unavailable(algorithm, operation):
    if operation not in ("encrypt", "decrypt"):
        return {"success": False, "error": "Operation must be encrypt or decrypt"}, 400
    data = request.get_json(silent=True) or {}
    text = data.get("text", "")
    key = data.get("key")
    decrypt = operation == "decrypt"
    start = time.perf_counter()
    try:
        if algorithm == "caesar":
            result = substitution.caesar(text, key, decrypt)
        elif algorithm == "rot13":
            result = substitution.rot13(text, key, decrypt)
        elif algorithm == "additive":
            result = substitution.additive(text, key, decrypt)
        elif algorithm == "multiplicative":
            result = substitution.multiplicative(text, key, decrypt)
        elif algorithm == "affine":
            result = substitution.affine(text, key, decrypt)
        elif algorithm == "autokey":
            result = substitution.autokey(text, key, decrypt)
        elif algorithm == "playfair":
            result = substitution.playfair(text, key, decrypt)
        elif algorithm == "hill":
            result = substitution.hill(text, key, decrypt)
        elif algorithm == "vigenere":
            result = substitution.vigenere(text, key, decrypt)
        elif algorithm == "otp":
            result = substitution.otp(text, key, decrypt)
        elif algorithm == "rail-fence":
            result = transposition.rail_fence(text, key, decrypt, pattern=data.get("pattern", False))
        elif algorithm == "block":
            result = transposition.block_transposition(text, key, decrypt, data.get("block_size"))
        elif algorithm == "keyed-columnar":
            result = transposition.keyed_columnar(text, key, decrypt, data.get("matrix", False))
        elif algorithm == "combined":
            result = transposition.combined(text, data.get("keyless_key"), key,
                                            data.get("keyless_method", "rail"), decrypt)
        elif algorithm == "double-transposition":
            result = transposition.double_transposition(text, key, data.get("key2"), decrypt)
        else:
            return {"success": False, "error": "Unknown algorithm"}, 404
    except (ValueError, TypeError) as exc:
        return {"success": False, "error": str(exc)}, 400
    elapsed_ms = (time.perf_counter()-start)*1000
    with get_db(current_app.config["DATABASE"]) as db:
        db.execute(
            "INSERT INTO operations(category,algorithm,operation,execution_time) VALUES(?,?,?,?)",
            ("classical", algorithm, "decrypt" if decrypt else "encrypt", elapsed_ms),
        )
        db.commit()
    return {"success": True, "result": result, "execution_time_ms": round(elapsed_ms, 4)}
