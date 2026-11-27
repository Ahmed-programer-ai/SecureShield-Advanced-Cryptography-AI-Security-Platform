import pytest

from backend.crypto.classical import substitution as s
from backend.crypto.classical import transposition as t


@pytest.mark.parametrize("algorithm,key", [
    (s.caesar, 3),
    (s.rot13, None),
    (s.additive, 7),
    (s.multiplicative, 5),
    (s.affine, "5 8"),
    (s.autokey, "QUEENLY"),
    (s.playfair, "MONARCHY"),
    (s.vigenere, "KEY"),
])
def test_substitution_round_trip(algorithm, key):
    cipher = algorithm("HELLOWORLD", key)
    plain = algorithm(cipher if isinstance(cipher, str) else cipher["ciphertext"], key, decrypt=True)
    if algorithm is s.playfair:
        assert plain.startswith("HELXLOWORLD")
    elif algorithm is s.autokey:
        assert plain == "HELLOWORLD"
    elif algorithm is s.otp:
        pass
    else:
        assert plain == "HELLOWORLD"


def test_hill_round_trip_2x2():
    cipher = s.hill("HELP", "3 3 2 5")
    assert s.hill(cipher, "3 3 2 5", decrypt=True) == "HELP"


def test_hill_round_trip_3x3():
    cipher = s.hill("HELLOWORLD", "6 24 1 13 16 10 20 17 15")
    assert s.hill(cipher, "6 24 1 13 16 10 20 17 15", decrypt=True).rstrip("X") == "HELLOWORLD"


def test_multiplicative_invalid_key():
    with pytest.raises(ValueError):
        s.multiplicative("ABC", 13)


def test_affine_invalid_key():
    with pytest.raises(ValueError):
        s.affine("ABC", "6 7")


def test_hill_invalid_matrix():
    with pytest.raises(ValueError):
        s.hill("ABC", "2 4 4 2")


def test_otp_round_trip():
    encrypted = s.otp("SECRET")
    assert len(encrypted["key"]) == len("SECRET")
    assert s.otp(encrypted["ciphertext"], encrypted["key"], decrypt=True) == "SECRET"


def test_rail_fence_round_trip():
    cipher = t.rail_fence("WEAREDISCOVEREDFLEE", 3)
    assert t.rail_fence(cipher, 3, decrypt=True) == "WEAREDISCOVEREDFLEE"


def test_block_transposition_round_trip():
    cipher = t.block_transposition("HELLOWORLD", "2 0 1", block_size=3)
    assert t.block_transposition(cipher, "2 0 1", decrypt=True, block_size=3) == "HELLOWORLD"


def test_keyed_columnar_round_trip():
    cipher = t.keyed_columnar("HELLOWORLD", "KEY")
    assert t.keyed_columnar(cipher, "KEY", decrypt=True).rstrip("X") == "HELLOWORLD"


def test_combined_round_trip():
    encrypted = t.combined("HELLOWORLD", 3, "KEY", "rail")
    decrypted = t.combined(encrypted["result"], 3, "KEY", "rail", decrypt=True)
    assert decrypted["result"].rstrip("X") == "HELLOWORLD"


def test_double_transposition_round_trip():
    encrypted = t.double_transposition("HELLOWORLD", "KEY", "CAT")
    decrypted = t.double_transposition(encrypted["result"], "KEY", "CAT", decrypt=True)
    assert decrypted["result"].rstrip("X") == "HELLOWORLD"
