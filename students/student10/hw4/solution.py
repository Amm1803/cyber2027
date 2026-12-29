"""Homework 4 - Eve can't read, but she can write.

Copy this file to  students/studentXX/hw4/solution.py  and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_hw4(path=None) -> dict:
    """Read hw4.txt. Returns {"A": {...}, "B": {...}}; each has ciphertext (bytes),
    bob_account and eve_account (str). (Ready - do not change.)"""
    path = Path(path) if path else HERE / "hw4.txt"
    stages, cur = {}, None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("[stage A"):
            cur = stages.setdefault("A", {})
        elif line.startswith("[stage B"):
            cur = stages.setdefault("B", {})
        elif cur is not None and ":" in line and not line.startswith("#"):
            k, v = line.split(":", 1)
            cur[k.strip()] = v.strip()
    for s in stages.values():
        s["ciphertext"] = bytes.fromhex(s["ciphertext"])
    return stages


def account_offset() -> int:
    """The position of the first digit of the account number in the encrypted message."""
    prefix = "העבר 0000000 ₪ לחשבון "
    return len(prefix.encode("utf-8"))  # bytes, not characters


def forge_xor(ciphertext: bytes, bob_account: str, eve_account: str) -> bytes:
    """Stage A: return a ciphertext that the bank decrypts to the same order, paid to eve_account,
    with a valid XOR checksum. You do not know the key, and you do not know the amount."""
    forged = bytearray(ciphertext)
    pos = account_offset()
    for i, (b, e) in enumerate(zip(bob_account.encode(), eve_account.encode())):
        diff = b ^ e
        forged[pos + i] ^= diff  # changes the digit
        forged[-1] ^= diff       # keeps the XOR checksum correct
    return bytes(forged)


def forge_sum(ciphertext: bytes, bob_account: str, eve_account: str):
    """Stage B: the same, but the checksum is the SUM of the bytes mod 256.
    Return the forged ciphertext, or None if you cannot be sure the bank will accept it."""
    delta = (sum(eve_account.encode()) - sum(bob_account.encode())) % 256
    if delta not in (0, 128):
        return None  # the new checksum byte depends on the unknown old one
    forged = bytearray(ciphertext)
    pos = account_offset()
    for i, (b, e) in enumerate(zip(bob_account.encode(), eve_account.encode())):
        forged[pos + i] ^= b ^ e
    if delta == 128:  # adding 128 only flips the top bit
        forged[-1] ^= 0x80
    return bytes(forged)


def key_for(ciphertext: bytes, message: bytes) -> bytes:
    """The key that makes `ciphertext` decrypt to `message` (same length)."""
    if len(ciphertext) != len(message):
        raise ValueError("ciphertext and message must have the same length")
    return bytes(c ^ m for c, m in zip(ciphertext, message))


if __name__ == "__main__":
    s = load_hw4()
    print("A:", forge_xor(s["A"]["ciphertext"], s["A"]["bob_account"], s["A"]["eve_account"]).hex(" "))
    b = forge_sum(s["B"]["ciphertext"], s["B"]["bob_account"], s["B"]["eve_account"])
    print("B:", b.hex(" ") if b else None)
