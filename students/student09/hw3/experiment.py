"""Experiment for HW3 question 2: how does the breaker do as the key grows?

For each key length, encrypt the (decrypted) letter text with 20 random keys
of that length, then check how often guess_key_length finds the right length
and how often recover_key recovers the exact key when given the length.
"""
import random
import string

from solution import encrypt, decrypt, guess_key_length, recover_key

random.seed(9)

# The plaintext of my letter (key "daylight"), reused as test text.
ciphertext = "".join(open("ciphertext.txt").read().split()).lower()
plaintext = decrypt(ciphertext, "daylight")

for length in [4, 6, 8, 10, 12, 16, 20, 30, 40]:
    trials = 20
    guessed = 0
    broken = 0
    for _ in range(trials):
        key = "".join(random.choice(string.ascii_lowercase) for _ in range(length))
        encrypted = encrypt(plaintext, key)
        if guess_key_length(encrypted, max_length=50) == length:
            guessed += 1
        if recover_key(encrypted, length) == key:
            broken += 1
    print(length, "guess_key_length:", guessed, "/", trials,
          " recover_key:", broken, "/", trials)
