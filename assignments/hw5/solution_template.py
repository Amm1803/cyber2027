"""Homework 5 - Eve's case file.

Copy this file to  students/studentXX/hw5/solution.py  and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for folder in HERE.parents:                                   # makes  "import tools"  work from your folder
    if (folder / "assignments" / "hw5" / "tools.py").exists():
        sys.path.insert(0, str(folder / "assignments" / "hw5"))
        break
import tools  # noqa: E402  (english_score, break_vigenere, break_substitution, FREQUENCY, weak generators)

M = 1_000_000_000            # Alice's machine works with numbers of 9 digits
TYPES = ("transposition", "substitution", "vigenere", "lcg", "otp")

# What you found in YOUR five messages. Fill it in as the investigation goes on.
FINDINGS = {
    "types": {"A": "", "B": "", "C": "", "D": "", "E": ""},   # one of TYPES for each message
    "multiply": 0,                                            # Alice's machine: the number it multiplies by
    "add": 0,                                                 # Alice's machine: the number it adds
    "crib": "",                                               # words that appear in the lcg message: CAPITALS, no spaces
}


# ---------- ready - do not change ----------

def load_hw5(path=None) -> dict:
    """Read hw5.txt. Returns {"A": ..., "B": ...}: a str if the message is letters, bytes if it is hex."""
    path = Path(path) if path else HERE / "hw5.txt"
    messages, name = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1]
            messages[name] = ""
        elif name and line and not line.startswith("#"):
            messages[name] += line + (" " if " " in line else "")
    return {k: bytes.fromhex(v) if " " in v else v for k, v in messages.items()}


def next_number(x: int, multiply: int, add: int) -> int:
    """One step of Alice's machine."""
    return (multiply * x + add) % M


def previous_number(x: int, multiply: int, add: int) -> int:
    """One step backwards. (The mathematics is inside pow. Use it as a black box.)"""
    return (x - add) * pow(multiply, -1, M) % M


# ---------- step 1: diagnosis ----------

def diagnose(message) -> str:
    """Which cipher is it? message is a str of letters or bytes. Returns one of TYPES.
    Decide by numbers you compute, not by trying to break it."""
    raise NotImplementedError


# ---------- step 3: the attack ----------

def crack_lcg(ciphertext: bytes, crib: bytes, multiply: int, add: int):
    """The message was XORed with the stream of Alice's machine. The seed is secret.
    crib is somewhere in the message, nobody knows where. Return the whole message (bytes),
    or None if the crib is not in the message."""
    raise NotImplementedError


# ---------- step 4: the message nobody can read ----------

def two_keys(ciphertext: bytes):
    """Return two keys of 40 bytes. One turns the first 40 bytes of the ciphertext into a sensible message
    (40 capital letters, no spaces), and the other turns them into a message that says the opposite."""
    raise NotImplementedError


# ---------- step 5: your own generator ----------

def characterize(prg) -> dict:
    """Measure a generator. prg(seed: bytes, n: int) returns n bytes. The exact definitions are in the README.
    Returns {"ones": ..., "histogram": ..., "repeats": ..., "avalanche": ...}"""
    raise NotImplementedError


def prg_v1(seed: bytes, n: int) -> bytes:
    """Version 1: a shift register, LFSR or GFSR. Only shifts and XOR (see the README)."""
    raise NotImplementedError


def predict_v1(seen: bytes, n: int) -> bytes:
    """Break version 1. Eve saw these bytes of the stream. Return the next n bytes, without the seed."""
    raise NotImplementedError


def prg_v2(seed: bytes, n: int) -> bytes:
    """Version 2: a good generator. hashlib.sha256 is allowed as a black box."""
    raise NotImplementedError


if __name__ == "__main__":
    for letter, message in load_hw5().items():
        print(letter, "letters" if isinstance(message, str) else "bytes  ", len(message))
