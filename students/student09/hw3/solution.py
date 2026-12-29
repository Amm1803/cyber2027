"""HW3 - Vigenere cipher.

Copy this file to students/studentXX/hw3/solution.py and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
Texts are lowercase English letters only, no spaces.
"""

from collections import Counter


def encrypt(plaintext: str, key: str) -> str:
    """Encrypt plaintext with the Vigenere cipher using key (repeated as needed)."""
    result = ""
    key_index = 0
    for char in plaintext:
        if 'a' <= char <= 'z':
            shift = ord(key[key_index % len(key)]) - ord('a')
            encrypted_char = chr((ord(char) - ord('a') + shift) % 26 + ord('a'))
            result += encrypted_char
            key_index += 1
        else:
            result += char
    return result


def decrypt(ciphertext: str, key: str) -> str:
    """Decrypt ciphertext that was encrypted with key."""
    result = ""
    key_index = 0
    for char in ciphertext:
        if 'a' <= char <= 'z':
            shift = ord(key[key_index % len(key)]) - ord('a')
            decrypted_char = chr((ord(char) - ord('a') - shift) % 26 + ord('a'))
            result += decrypted_char
            key_index += 1
        else:
            result += char
    return result


def find_repeats(ciphertext: str, n: int = 3) -> dict[str, list[int]]:
    """Find all substrings of length n that appear at least twice.

    Return a dict mapping each repeated substring to the list of positions
    where it starts. For example, find_repeats("abcxabcy", 3) == {"abc": [0, 4]}.
    """
    positions = {}
    for i in range(len(ciphertext) - n + 1):
        substring = ciphertext[i:i+n]
        if substring in positions:
            positions[substring].append(i)
        else:
            positions[substring] = [i]
    # Filter to only repeats (at least 2 occurrences)
    return {sub: pos for sub, pos in positions.items() if len(pos) >= 2}


def guess_key_length(ciphertext: str, max_len: int = 16) -> int:
    """Guess the key length using Kasiski examination (distances between repeats).

    Look at the distances between repeated substrings; the key length is
    probably a common divisor of many of those distances.

    Fix: do not just count how many distances are divisible by each length,
    because every distance divisible by 8 is also divisible by 2 and by 4,
    so 2 would always win. Instead compare the count to how many distances
    would be divisible by that length by chance: a random distance is
    divisible by `length` with probability 1/length, so the expected count
    is len(distances) / length. The real key length stands out above chance.
    """
    repeats = find_repeats(ciphertext, 3)
    distances = []
    for positions in repeats.values():
        for i in range(len(positions)):
            for j in range(i+1, len(positions)):
                distances.append(positions[j] - positions[i])
    if not distances:
        return 1
    # Score each candidate length by how far its count is above chance.
    best_length = 1
    best_score = None
    for length in range(2, max_len + 1):
        count = sum(1 for d in distances if d % length == 0)
        expected_by_chance = len(distances) / length
        score = count - expected_by_chance
        if best_score is None or score > best_score:
            best_score = score
            best_length = length
    return best_length


def break_vigenere(ciphertext: str, key_length: int) -> str:
    """Recover the key, given the key length, by frequency analysis.

    For each position in the key, look at the letters encrypted with that
    key letter and find the shift that makes their frequencies look like English.
    """
    # English letter frequencies (a-z)
    english_freq = [0.082, 0.015, 0.028, 0.043, 0.127, 0.022, 0.020, 0.061, 0.070,
                    0.002, 0.008, 0.040, 0.024, 0.067, 0.075, 0.019, 0.001, 0.060,
                    0.063, 0.091, 0.028, 0.010, 0.023, 0.001, 0.020, 0.001]
    key = ""
    for pos in range(key_length):
        # Get letters at positions pos, pos+key_length, pos+2*key_length, ...
        column = ciphertext[pos::key_length]
        best_shift = 0
        best_score = -float('inf')
        for shift in range(26):
            # Decrypt column with this shift and score
            score = 0
            for char in column:
                decrypted = chr((ord(char) - ord('a') - shift) % 26 + ord('a'))
                score += english_freq[ord(decrypted) - ord('a')]
            if score > best_score:
                best_score = score
                best_shift = shift
        key += chr(best_shift + ord('a'))
    return key
