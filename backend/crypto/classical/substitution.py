import math
import secrets
import string
from string import ascii_uppercase


def _letters(text):
    return "".join(c.upper() for c in text if c.isascii() and c.isalpha())


def caesar(text, key, decrypt=False):
    shift = int(key)
    if shift < 0:
        raise ValueError("Shift must be non-negative")
    shift %= 26
    if decrypt:
        shift = -shift
    return "".join(chr((ord(c.upper()) - 65 + shift) % 26 + 65) for c in _letters(text))


def rot13(text, key=None, decrypt=False):
    return caesar(text, 13, decrypt)


def additive(text, key, decrypt=False):
    return caesar(text, key, decrypt)


def multiplicative(text, key, decrypt=False):
    k = int(key)
    if math.gcd(k, 26) != 1:
        raise ValueError("Key must be coprime with 26")
    if not decrypt:
        return "".join(chr((k * (ord(c.upper()) - 65)) % 26 + 65) for c in _letters(text))
    inverse = pow(k, -1, 26)
    return "".join(chr((inverse * (ord(c.upper()) - 65)) % 26 + 65) for c in _letters(text))


def affine(text, key, decrypt=False):
    parts = str(key).replace(",", " ").split()
    if len(parts) != 2:
        raise ValueError("Affine key must contain A and B")
    a, b = map(int, parts)
    if math.gcd(a, 26) != 1:
        raise ValueError("A must be coprime with 26")
    if not decrypt:
        return "".join(chr((a * (ord(c.upper()) - 65) + b) % 26 + 65) for c in _letters(text))
    inverse = pow(a, -1, 26)
    return "".join(chr((inverse * (ord(c.upper()) - 65 - b)) % 26 + 65) for c in _letters(text))


def autokey(text, key, decrypt=False):
    seed = _letters(str(key))
    if not seed:
        raise ValueError("Initial keyword is required")
    plaintext = _letters(text)
    result = []
    key_stream = seed
    if decrypt:
        for i, c in enumerate(plaintext):
            if i >= len(key_stream):
                key_stream += "".join(result)
            p = (ord(c) - 65 - (ord(key_stream[i]) - 65)) % 26
            result.append(chr(p + 65))
    else:
        key_stream += plaintext
        for i, c in enumerate(plaintext):
            ciph = (ord(c) - 65 + ord(key_stream[i]) - 65) % 26
            result.append(chr(ciph + 65))
    return "".join(result)


def playfair(text, key, decrypt=False):
    seed = _letters(str(key)).replace("J", "I")
    seen = set()
    square = []
    for c in seed + ascii_uppercase:
        c = "I" if c == "J" else c
        if c not in seen:
            seen.add(c)
            square.append(c)
    positions = {c: divmod(i, 5) for i, c in enumerate(square)}
    prepared = _letters(text).replace("J", "I")
    pairs = []
    i = 0
    while i < len(prepared):
        a = prepared[i]
        b = prepared[i + 1] if i + 1 < len(prepared) else "X"
        if a == b:
            b = "X"
            i += 1
        else:
            i += 2
        pairs.append((a, b))
    if not pairs:
        raise ValueError("Text is required")
    result = []
    direction = -1 if decrypt else 1
    for a, b in pairs:
        ra, ca = positions[a]
        rb, cb = positions[b]
        if ra == rb:
            result += [square[ra * 5 + (ca + direction) % 5], square[rb * 5 + (cb + direction) % 5]]
        elif ca == cb:
            result += [square[((ra + direction) % 5) * 5 + ca], square[((rb + direction) % 5) * 5 + cb]]
        else:
            result += [square[ra * 5 + cb], square[rb * 5 + ca]]
    return "".join(result)


def _matrix(key):
    values = [int(x) for x in str(key).replace(",", " ").split()]
    size = 2 if len(values) == 4 else 3 if len(values) == 9 else None
    if size is None:
        raise ValueError("Hill key must contain 4 or 9 integers")
    matrix = [values[i:i+size] for i in range(0, len(values), size)]
    det = int(round(_det(matrix))) % 26
    if math.gcd(det, 26) != 1:
        raise ValueError("Hill matrix determinant must be coprime with 26")
    return matrix


def _det(m):
    n = len(m)
    if n == 1:
        return m[0][0]
    if n == 2:
        return m[0][0]*m[1][1] - m[0][1]*m[1][0]
    return (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])
            - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
            + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))


def _inverse_matrix(m):
    n = len(m)
    det = _det(m) % 26
    det_inv = pow(det, -1, 26)
    if n == 2:
        a, b = m[0]
        c, d = m[1]
        return [[d*det_inv % 26, (-b)*det_inv % 26],
                [(-c)*det_inv % 26, a*det_inv % 26]]
    a,b,c = m[0]
    d,e,f = m[1]
    g,h,i = m[2]
    cofactors = [
        [(e*i-f*h), -(d*i-f*g), (d*h-e*g)],
        [-(b*i-c*h), (a*i-c*g), -(a*h-b*g)],
        [(b*f-c*e), -(a*f-c*d), (a*e-b*d)],
    ]
    return [[cofactors[c][r]*det_inv % 26 for c in range(3)] for r in range(3)]


def hill(text, key, decrypt=False):
    matrix = _matrix(key)
    size = len(matrix)
    prepared = _letters(text)
    if not prepared:
        raise ValueError("Text is required")
    prepared += "X" * ((-len(prepared)) % size)
    if decrypt:
        matrix = _inverse_matrix(matrix)
    result = []
    for i in range(0, len(prepared), size):
        vector = [ord(c)-65 for c in prepared[i:i+size]]
        for r in range(size):
            result.append(chr(sum(matrix[r][c]*vector[c] for c in range(size)) % 26 + 65))
    return "".join(result)


def vigenere(text, key, decrypt=False):
    keyword = _letters(str(key))
    if not keyword:
        raise ValueError("Keyword is required")
    result = []
    plaintext = _letters(text)
    for i, c in enumerate(plaintext):
        shift = ord(keyword[i % len(keyword)]) - 65
        if decrypt:
            shift = -shift
        result.append(chr((ord(c)-65+shift)%26+65))
    return "".join(result)


def otp(text, key=None, decrypt=False):
    plaintext = _letters(text)
    if decrypt:
        key_text = str(key or "").upper()
        if len(key_text) != len(plaintext):
            raise ValueError("OTP key length must equal ciphertext length")
        if not key_text.isascii() or not key_text.isalpha():
            raise ValueError("OTP key must contain letters only")
        return "".join(chr((ord(c)-65-(ord(k)-65))%26+65) for c,k in zip(plaintext,key_text))
    if key:
        key_text = str(key).upper()
        if len(key_text) != len(plaintext):
            raise ValueError("OTP key length must equal plaintext length")
    else:
        key_text = "".join(secrets.choice(ascii_uppercase) for _ in plaintext)
    result = "".join(chr((ord(c)-65+ord(k)-65)%26+65) for c,k in zip(plaintext,key_text))
    return {"ciphertext": result, "key": key_text}
