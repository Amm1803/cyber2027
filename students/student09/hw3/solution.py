"""Homework 3 - Vigenere and Kasiski. All texts are uppercase A-Z only, with no spaces."""
from collections import Counter
from pathlib import Path


def load_ciphertext(path=None):
    """Read hw3.txt and return the ciphertext as one string of letters. (Ready - do not change.)"""
    path = Path(path) if path else Path(__file__).with_name("hw3.txt")
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return "".join(l for l in lines if l and not l.startswith("#"))

_ENGLISH_FREQ = [0.082,0.015,0.028,0.043,0.127,0.022,0.020,0.061,0.070,0.002,
                 0.008,0.040,0.024,0.067,0.075,0.019,0.001,0.060,0.063,0.091,
                 0.028,0.010,0.023,0.001,0.020,0.001]

def _shift_text(text, key, sign):
    key = [ord(c.upper()) - ord('A') for c in key if c.isalpha()]
    if not key:
        raise ValueError("key must contain a letter")
    text = "".join(c for c in text.upper() if 'A' <= c <= 'Z')
    return "".join(
        chr((ord(c) - ord('A') + sign * key[i % len(key)]) % 26 + ord('A'))
        for i, c in enumerate(text))

def encrypt(plaintext: str, key: str) -> str:
    return _shift_text(plaintext, key, +1)

def decrypt(ciphertext: str, key: str) -> str:
    return _shift_text(ciphertext, key, -1)

def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    positions = {}
    for i in range(len(ciphertext) - length + 1):
        positions.setdefault(ciphertext[i:i+length], []).append(i)
    return {s: p for s, p in positions.items() if len(p) >= 2}

def guess_key_length(ciphertext: str, max_length: int = 12) -> int:
    distances = []
    for pos in find_repeats(ciphertext.upper(), 3).values():
        for i in range(len(pos)):
            for j in range(i + 1, len(pos)):
                distances.append(pos[j] - pos[i])
    if not distances:
        return 1
    # Score above chance: every distance divisible by 8 is also divisible
    # by 2 and 4, so raw counts would always favour small lengths.
    return max(range(2, max_length + 1),
               key=lambda length: sum(d % length == 0 for d in distances)
               - len(distances) / length)

def recover_key(ciphertext: str, key_length: int) -> str:
    """Recover the (uppercase) key by frequency analysis, one column at a time."""
    text = "".join(c for c in ciphertext.upper() if 'A' <= c <= 'Z')
    key = ""
    for pos in range(key_length):
        column = text[pos::key_length]
        best_shift = max(
            range(26),
            key=lambda shift: sum(
                _ENGLISH_FREQ[(ord(c) - ord('A') - shift) % 26] for c in column))
        key += chr(best_shift + ord('A'))
    return key

def break_cipher(ciphertext: str) -> tuple[str, str]:
    """Guess the key length, recover the key, and return (key, plaintext)."""
    key = recover_key(ciphertext, guess_key_length(ciphertext))
    return key, decrypt(ciphertext, key)


if __name__ == "__main__":
    key, plaintext = break_cipher(load_ciphertext())
    print("key:", key)
    print(plaintext[:200])
