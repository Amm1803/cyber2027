"""Unit tests for homework 4 (OTP malleability).

Run from the repository root:
    pytest tests/hw4 --student student05

The tests go from easy to hard. Fix them from the top down.
"""
import hashlib
import random
import re
import secrets

import pytest

PATTERN = re.compile(r"העבר (\d{7}) ₪ לחשבון (\d{4}) אסמכתא (\d)")


# ---------- a tiny bank, with its own random keys ----------

def checksum(data, kind):
    if kind == "xor":
        c = 0
        for b in data:
            c ^= b
        return c
    return sum(data) % 256


def order(amount, account, ref, kind):
    msg = f"העבר {amount} ₪ לחשבון {account} אסמכתא {ref}".encode("utf-8")
    return msg + bytes([checksum(msg, kind)])


def bank_reads(plain, kind):
    msg, chk = plain[:-1], plain[-1]
    if chk != checksum(msg, kind):
        return None
    try:
        m = PATTERN.fullmatch(msg.decode("utf-8"))
    except UnicodeDecodeError:
        return None
    return (m.group(1), m.group(2)) if m else None


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def digit_xor(s):
    x = 0
    for ch in s:
        x ^= ord(ch)
    return x


def new_case(rng, kind, same_sum=False):
    """same_sum: Eve's account has the same digit sum as Bob's but is not a re-ordering of it."""
    while True:
        bob, eve = str(rng.randrange(1000, 10000)), str(rng.randrange(1000, 10000))
        if eve == bob:
            continue
        if not same_sum or (sum(map(int, bob)) == sum(map(int, eve)) and digit_xor(bob) != digit_xor(eve)):
            break
    amount, ref = f"{rng.randrange(500, 100000):07d}", str(rng.randrange(10))
    plain = order(amount, bob, ref, kind)
    key = secrets.token_bytes(len(plain))
    return xor(plain, key), key, amount, bob, eve


# ---------- level 1: where to hit ----------

def test_account_offset(sol):
    assert sol.account_offset() == len("העבר 0000000 ₪ לחשבון ".encode("utf-8")), \
        "count bytes, not characters (UTF-8!)"


def test_key_for(sol):
    c, m = secrets.token_bytes(40), "שלום PAY 900".encode("utf-8").ljust(40, b".")
    k = sol.key_for(c, m)
    assert xor(c, k) == m


# ---------- level 2: stage A, XOR checksum ----------

@pytest.mark.parametrize("seed", range(5))
def test_forge_xor_new_orders(sol, seed):
    c, key, amount, bob, eve = new_case(random.Random(seed), "xor")
    forged = sol.forge_xor(c, bob, eve)
    assert len(forged) == len(c)
    assert bank_reads(xor(forged, key), "xor") == (amount, eve), "the bank rejects it or pays someone else"


# ---------- level 3: stage B, SUM checksum ----------

@pytest.mark.parametrize("seed", range(5))
def test_forge_sum_same_digit_sum(sol, seed):
    c, key, amount, bob, eve = new_case(random.Random(100 + seed), "sum", same_sum=True)
    forged = sol.forge_sum(c, bob, eve)
    assert forged is not None, "this one can be forged for sure"
    assert bank_reads(xor(forged, key), "sum") == (amount, eve), "the bank rejects it or pays someone else"


def test_forge_sum_knows_when_it_cannot(sol):
    rng = random.Random(7)
    for _ in range(20):
        c, key, amount, bob, eve = new_case(rng, "sum")
        if sum(bob.encode()) % 256 != sum(eve.encode()) % 256:
            assert sol.forge_sum(c, bob, eve) is None, f"{bob} -> {eve}: you cannot be sure here"


# ---------- level 4: your personal orders ----------

def test_my_forgeries(sol, student, hw_dir, expected):
    s = sol.load_hw4(hw_dir / "hw4.txt")
    a = sol.forge_xor(s["A"]["ciphertext"], s["A"]["bob_account"], s["A"]["eve_account"])
    assert hashlib.sha256(f"{student}:A:{a.hex()}".encode()).hexdigest() == expected["a"], "stage A forgery is wrong"
    b = sol.forge_sum(s["B"]["ciphertext"], s["B"]["bob_account"], s["B"]["eve_account"])
    assert b is not None and hashlib.sha256(f"{student}:B:{b.hex()}".encode()).hexdigest() == expected["b"], \
        "stage B forgery is wrong"


# ---------- level 5: the written part ----------

def test_predictions_file(hw_dir):
    assert (hw_dir / "predictions.md").exists(), "missing predictions.md (write it BEFORE the experiment)"


def test_answers_file(hw_dir):
    answers = hw_dir / "answers.md"
    assert answers.exists(), "missing answers.md"
    assert len(answers.read_text(encoding="utf-8").split()) >= 250, "answers.md is too short"
