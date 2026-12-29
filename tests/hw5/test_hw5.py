"""Unit tests for homework 5 (Eve's case file).

Run from the repository root:
    pytest tests/hw5 --student student05

The tests follow the steps of the homework. Fix them from the top down.
"""
import hashlib
import random
import time
from collections import Counter
from pathlib import Path

import pytest

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
M = 1_000_000_000
TYPES = ("transposition", "substitution", "vigenere", "lcg", "otp")
TEXT = "".join(c for c in (Path(__file__).parent / "sample_text.txt").read_text(encoding="utf-8").upper() if c in AZ)


# ---------- new messages, made by the tests ----------

def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def lcg_stream(seed, multiply, add, n):
    x, out = seed, bytearray()
    while len(out) < n:
        x = (multiply * x + add) % M
        out += x.to_bytes(4, "big")
    return bytes(out[:n])


def machine(rng):
    return 20 * rng.randrange(60, 500) + 1, 10 * rng.randrange(101, 999) + rng.choice([1, 3, 7, 9])


def new_message(kind, rng, length=700):
    start = rng.randrange(len(TEXT) - length)
    text = TEXT[start:start + length]
    if kind == "transposition":
        k = rng.randrange(6, 20)
        return "".join(text[i::k] for i in range(k))
    if kind == "substitution":
        return text.translate(str.maketrans(AZ, "".join(rng.sample(AZ, 26))))
    if kind == "vigenere":
        key = rng.sample(range(26), rng.randrange(6, 9))
        return "".join(AZ[(AZ.index(c) + key[i % len(key)]) % 26] for i, c in enumerate(text))
    if kind == "lcg":
        return xor(text.encode(), lcg_stream(rng.randrange(M), *machine(rng), length))
    return xor(text.encode(), rng.randbytes(length))


# ---------- step 1: diagnosis ----------

@pytest.mark.parametrize("kind", TYPES)
def test_diagnose_new_messages(sol, kind):
    rng = random.Random(TYPES.index(kind) + 50)
    answers = Counter(sol.diagnose(new_message(kind, rng)) for _ in range(20))
    assert answers[kind] >= 18, f"20 {kind} messages, and diagnose said: {dict(answers)}"


def test_findings_agree_with_diagnose(sol, hw_dir):
    messages = sol.load_hw5(hw_dir / "hw5.txt")
    for letter, message in messages.items():
        said = sol.diagnose(message)
        assert sol.FINDINGS["types"].get(letter) == said, f"message {letter}: FINDINGS and diagnose do not agree ({said})"


# ---------- step 3: the attack ----------

@pytest.mark.parametrize("where", [0, 1, 2, 3, 150, 151, 233, "end"])
def test_crack_lcg_new_message(sol, where):
    rng, crib = random.Random(str(where)), b"SECRETGARDENGATE"
    text = TEXT[200:500].encode()
    where = len(text) if where == "end" else where
    text = text[:where] + crib + text[where:]
    multiply, add = machine(rng)
    cipher = xor(text, lcg_stream(rng.randrange(M), multiply, add, len(text)))
    start = time.time()
    got = sol.crack_lcg(cipher, crib, multiply, add)
    seconds = time.time() - start
    assert got == text, f"the crib is at position {where}"
    assert seconds < 5, f"too slow ({seconds:.0f} seconds). There are a billion seeds: do not try them one by one"


def test_crack_lcg_knows_when_the_crib_is_not_there(sol):
    rng = random.Random(9)
    multiply, add = machine(rng)
    cipher = xor(TEXT[:300].encode(), lcg_stream(rng.randrange(M), multiply, add, 300))
    assert sol.crack_lcg(cipher, b"SECRETGARDENGATE", multiply, add) is None


# ---------- your case ----------

def test_my_secret_message(sol, student, hw_dir, expected):
    f = sol.FINDINGS
    mine = [m for letter, m in sol.load_hw5(hw_dir / "hw5.txt").items() if f["types"].get(letter) == "lcg"]
    assert len(mine) == 1, "FINDINGS should name one lcg message"
    text = sol.crack_lcg(mine[0], f["crib"].encode(), f["multiply"], f["add"])
    assert text is not None, "crack_lcg found nothing: check multiply, add and crib in FINDINGS"
    text = text.decode("latin-1")
    assert hashlib.sha256(f"{student}|{text}".encode()).hexdigest() == expected["message"], "not Alice's message"
    order = ",".join(f["types"][letter] for letter in "ABCDE")
    assert hashlib.sha256(f"{student}|{order}|{text}".encode()).hexdigest() == expected["types"], \
        "the message is right, but one of the other types in FINDINGS is wrong"


# ---------- step 4: the message nobody can read ----------

def test_two_keys(sol, hw_dir):
    otp = [m for letter, m in sol.load_hw5(hw_dir / "hw5.txt").items() if sol.FINDINGS["types"].get(letter) == "otp"]
    assert len(otp) == 1, "FINDINGS should name one otp message"
    keys = sol.two_keys(otp[0])
    assert len(keys) == 2 and all(len(k) == 40 for k in keys), "two keys of 40 bytes each"
    texts = [xor(otp[0][:40], k).decode("latin-1") for k in keys]
    for t in texts:
        assert all(c in AZ for c in t), f"use capital letters only, no spaces: {t!r}"
        assert sol.tools.english_score(t) > -6.2, f"this does not look like English: {t}"
    assert sum(a != b for a, b in zip(*texts)) >= 15, "the two messages are almost the same"


# ---------- step 5: your own generator ----------

SEED = bytes(range(16))


def test_characterize_known_generators(sol):
    known = {
        "middle_square_prg": {"ones": 34.38, "histogram": 2026180, "repeats": 8179, "avalanche": 42.04},
        "lcg_prg": {"ones": 46.32, "histogram": 13723, "repeats": 0, "avalanche": 33.18},
        "python_random_prg": {"ones": 49.99, "histogram": 252, "repeats": 0, "avalanche": 49.95},
    }
    for name, right in known.items():
        got = sol.characterize(getattr(sol.tools, name))
        for measure, value in right.items():
            assert got[measure] == pytest.approx(value, rel=0.005, abs=0.02), f"{name}: {measure}"


@pytest.mark.parametrize("version", ["prg_v1", "prg_v2"])
def test_prg_basics(sol, version):
    prg = getattr(sol, version)
    a = prg(SEED, 1000)
    assert isinstance(a, (bytes, bytearray)) and len(a) == 1000
    assert prg(SEED, 1000) == a, "the same seed must always give the same stream, or Bob cannot decrypt"
    assert prg(SEED, 77) == a[:77], "a shorter stream must be the beginning of the longer one"
    assert prg(bytes(16), 1000) != a, "another seed must give another stream"
    names = set(prg.__code__.co_names)
    banned = names & {"random", "Random", "randbytes", "secrets", "urandom", "token_bytes", "ChaCha20", "AES", "Cipher"}
    assert not banned, f"build it yourself, without {', '.join(banned)}"


def test_prg_v1_repairs_the_leak(sol):
    assert not {"sha256", "hashlib", "hmac"} & set(sol.prg_v1.__code__.co_names), "version 1 is only shifts and XOR"
    c = sol.characterize(sol.prg_v1)
    assert 49 <= c["ones"] <= 51 and c["repeats"] == 0, c
    assert 160 <= c["histogram"] <= 360, f"the histogram is not flat yet: {c['histogram']:.0f} (random bytes give about 255)"


@pytest.mark.parametrize("version", ["prg_v1", "prg_v2"])
def test_prg_survives_a_seed_of_zeros(sol, version):
    assert len(set(getattr(sol, version)(bytes(16), 2000))) > 50, "with a seed of zeros the generator is stuck"


@pytest.mark.parametrize("seed", [b"alice & bob 2027", bytes(range(100, 116)), b"\xff" * 16])
def test_predict_v1(sol, seed):
    stream = bytes(sol.prg_v1(seed, 10_300))
    assert bytes(sol.predict_v1(stream[:10_000], 300)) == stream[10_000:], "Eve did not predict the next 300 bytes"


def test_prg_v2_passes_every_measure(sol):
    c = sol.characterize(sol.prg_v2)
    assert 49.5 <= c["ones"] <= 50.5 and c["repeats"] == 0, c
    assert 160 <= c["histogram"] <= 360, c
    assert 48 <= c["avalanche"] <= 52, f"one changed bit of the seed should change half of the output: {c}"


# ---------- the written part ----------

def test_predictions_file(hw_dir):
    assert (hw_dir / "predictions.md").exists(), "missing predictions.md (write it BEFORE the code)"


def test_report_file(hw_dir):
    report = hw_dir / "report.md"
    assert report.exists(), "missing report.md"
    assert len(report.read_text(encoding="utf-8").split()) >= 400, "report.md is too short"


def test_graph(hw_dir):
    assert list(hw_dir.glob("*.png")), "missing the histogram (.png)"
