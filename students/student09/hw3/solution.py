from collections import Counter

ENGLISH_FREQ = [
    0.08167, 0.01492, 0.02782, 0.04253, 0.12702, 0.02228, 0.02015,
    0.06094, 0.06966, 0.00153, 0.00772, 0.04025, 0.02406, 0.06749,
    0.07507, 0.01929, 0.00095, 0.05987, 0.06327, 0.09056, 0.02758,
    0.00978, 0.02360, 0.00150, 0.01974, 0.00074
]


def encrypt(plaintext: str, key: str) -> str:
    result = []
    for i, char in enumerate(plaintext):
        p = ord(char) - ord('A')
        k = ord(key[i % len(key)]) - ord('A')
        c = (p + k) % 26
        result.append(chr(c + ord('A')))
    return "".join(result)


def decrypt(ciphertext: str, key: str) -> str:
    result = []
    for i, char in enumerate(ciphertext):
        c = ord(char) - ord('A')
        k = ord(key[i % len(key)]) - ord('A')
        p = (c - k) % 26
        result.append(chr(p + ord('A')))
    return "".join(result)


def find_repeats(ciphertext: str, length: int = 3) -> dict[str, list[int]]:
    positions = {}
    for i in range(len(ciphertext) - length + 1):
        seq = ciphertext[i:i + length]
        positions.setdefault(seq, []).append(i)
    return {seq: pos for seq, pos in positions.items() if len(pos) >= 2}


def guess_key_length(ciphertext: str) -> int:
    repeats = find_repeats(ciphertext, 3)
    distances = []
    for pos_list in repeats.values():
        for i in range(len(pos_list) - 1):
            distances.append(pos_list[i + 1] - pos_list[i])

    if not distances:
        return 1

    best_len = 1
    best_score = -1.0
    max_possible_len = min(20, len(ciphertext) // 2)

    for k_len in range(2, max_possible_len + 1):
        divisible_count = sum(1 for d in distances if d % k_len == 0)
        ratio = divisible_count / len(distances)
        if ratio > 0.5 and ratio > best_score + 0.15:
            best_score = ratio
            best_len = k_len

    if best_len == 1:
        factors = Counter()
        for d in distances:
            for k_len in range(2, max_possible_len + 1):
                if d % k_len == 0:
                    factors[k_len] += 1
        if factors:
            best_len = factors.most_common(1)[0][0]

    return best_len


def _english_score(text: str) -> float:
    if not text:
        return 0.0
    counts = Counter(text)
    total = len(text)
    score = 0.0
    for i in range(26):
        letter = chr(ord('A') + i)
        observed = counts[letter] / total
        score += observed * ENGLISH_FREQ[i]
    return score


def recover_key(ciphertext: str, key_length: int) -> str:
    key = []
    for col in range(key_length):
        column_text = ciphertext[col::key_length]
        best_shift = 0
        best_score = -1.0

        for shift in range(26):
            decrypted_col = "".join(
                chr(((ord(c) - ord('A') - shift) % 26) + ord('A'))
                for c in column_text
            )
            score = _english_score(decrypted_col)
            if score > best_score:
                best_score = score
                best_shift = shift

        key.append(chr(ord('A') + best_shift))
    return "".join(key)


def break_cipher(ciphertext: str) -> tuple[str, str]:
    key_length = guess_key_length(ciphertext)
    key = recover_key(ciphertext, key_length)
    plaintext = decrypt(ciphertext, key)
    return key, plaintext
