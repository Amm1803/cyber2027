"""Ready-made tools for homework 5. You may use them, or your own code from homework 1-3.

    english_score(text)       how much the text looks like English (higher is better). Works without spaces.
    break_vigenere(text)      -> (key, plaintext)
    break_substitution(text)  -> plaintext   (takes a few seconds; rare letters may come out wrong)

They always return SOMETHING, also when the text is not that cipher. Knowing which tool to use is your job.

Three weak generators, ready to measure:  middle_square_prg, lcg_prg, python_random_prg.
Each one gets a seed (bytes) and a length n, and returns n bytes.
"""
import random

AZ = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FREQUENCY = {  # English letters, in percent
    "A": 8.2, "B": 1.5, "C": 2.8, "D": 4.3, "E": 12.7, "F": 2.2, "G": 2.0, "H": 6.1, "I": 7.0, "J": 0.15, "K": 0.8,
    "L": 4.0, "M": 2.4, "N": 6.7, "O": 7.5, "P": 1.9, "Q": 0.1, "R": 6.0, "S": 6.3, "T": 9.1, "U": 2.8, "V": 1.0,
    "W": 2.4, "X": 0.15, "Y": 2.0, "Z": 0.07}

# How common each pair of letters is (10 * natural log of its probability). Row = first letter, column = second.
_PAIRS = [[int(v) for v in row.split()] for row in """
-70 -62 -56 -58 -83 -69 -64 -75 -58 -88 -66 -48 -59 -41 -76 -64 -99 -47 -49 -44 -68 -61 -69 -90 -59 -87
-64 -91 -99 -99 -53 -99 -99 -99 -70 -96 -99 -65 -99 -99 -63 -99 -99 -70 -81 -90 -63 -99 -99 -99 -67 -99
-54 -98 -75 -99 -55 -99 -99 -55 -64 -99 -64 -67 -99 -99 -52 -99 -99 -68 -84 -59 -69 -99 -97 -99 -83 -99
-55 -69 -69 -70 -52 -70 -74 -70 -54 -86 -89 -72 -69 -75 -58 -72 -99 -67 -61 -58 -68 -82 -66 -99 -71 -99
-45 -60 -53 -47 -54 -58 -64 -62 -54 -79 -76 -53 -54 -45 -56 -59 -81 -41 -44 -46 -73 -60 -56 -66 -61 -99
-61 -79 -79 -84 -62 -65 -87 -80 -59 -97 -99 -74 -80 -86 -53 -81 -99 -62 -75 -63 -69 -99 -77 -99 -85 -99
-61 -78 -79 -83 -57 -80 -79 -60 -63 -97 -99 -74 -79 -74 -61 -81 -99 -65 -69 -66 -71 -99 -76 -99 -81 -99
-47 -81 -82 -85 -38 -83 -90 -83 -50 -99 -99 -83 -81 -81 -53 -84 -99 -72 -76 -61 -76 -99 -79 -99 -76 -99
-61 -73 -54 -60 -59 -63 -61 -87 -80 -99 -71 -56 -60 -39 -54 -72 -97 -60 -47 -47 -91 -62 -85 -88 -96 -80
-82 -99 -99 -99 -81 -99 -99 -99 -99 -99 -99 -99 -99 -99 -75 -99 -99 -99 -99 -99 -69 -99 -99 -99 -99 -99
-76 -88 -89 -93 -59 -89 -94 -88 -65 -99 -99 -87 -89 -74 -83 -90 -99 -92 -72 -77 -97 -99 -85 -99 -89 -99
-54 -78 -78 -60 -50 -73 -85 -80 -52 -97 -81 -52 -76 -85 -56 -76 -99 -81 -64 -63 -70 -83 -74 -99 -57 -99
-54 -71 -85 -91 -50 -86 -94 -87 -59 -99 -99 -91 -71 -88 -58 -64 -99 -84 -71 -75 -70 -99 -84 -99 -67 -99
-54 -70 -57 -45 -51 -67 -46 -70 -56 -83 -69 -69 -69 -67 -53 -72 -99 -75 -55 -46 -72 -77 -67 -99 -66 -99
-63 -67 -65 -63 -75 -49 -71 -73 -64 -87 -70 -58 -53 -44 -58 -60 -99 -46 -59 -52 -46 -64 -55 -91 -75 -99
-60 -92 -91 -93 -56 -93 -98 -74 -68 -99 -99 -60 -86 -98 -60 -68 -99 -58 -75 -70 -71 -99 -90 -99 -88 -99
-99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -71 -99 -99 -99 -99 -99
-51 -71 -66 -63 -43 -71 -69 -73 -51 -91 -70 -68 -65 -65 -51 -72 -99 -67 -55 -53 -68 -75 -70 -99 -61 -99
-53 -67 -61 -71 -49 -67 -74 -56 -52 -85 -76 -68 -65 -73 -52 -61 -92 -72 -54 -44 -61 -87 -63 -99 -71 -99
-50 -68 -65 -73 -47 -69 -76 -36 -46 -86 -88 -66 -68 -74 -45 -70 -99 -57 -55 -53 -63 -85 -62 -99 -63 -99
-68 -73 -65 -72 -69 -84 -68 -90 -70 -99 -94 -60 -69 -58 -85 -65 -99 -54 -55 -54 -99 -99 -88 -99 -83 -99
-72 -99 -99 -99 -49 -99 -99 -99 -62 -99 -99 -99 -99 -99 -77 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99
-55 -89 -89 -92 -57 -90 -98 -57 -56 -99 -99 -88 -91 -72 -61 -92 -99 -80 -76 -77 -99 -99 -87 -99 -95 -99
-85 -99 -87 -99 -89 -99 -99 -99 -85 -99 -99 -99 -99 -99 -99 -78 -99 -99 -99 -79 -99 -99 -99 -99 -99 -99
-64 -72 -73 -77 -66 -74 -81 -74 -66 -91 -94 -76 -72 -79 -54 -74 -99 -78 -63 -61 -87 -93 -70 -99 -83 -99
-91 -99 -99 -99 -82 -99 -99 -99 -91 -99 -99 -99 -99 -99 -97 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99 -99
""".strip().splitlines()]


def english_score(text: str) -> float:
    n = [AZ.index(c) for c in text.upper() if c in AZ]
    return sum(_PAIRS[a][b] for a, b in zip(n, n[1:])) / max(1, len(n) - 1) / 10


# ---------- lesson 3 ----------

def break_vigenere(text: str, longest_key: int = 12):
    n = [AZ.index(c) for c in text]
    freq = [FREQUENCY[c] / 100 for c in AZ]

    def coincidence(column):
        return sum(column.count(v) * (column.count(v) - 1) for v in range(26)) / max(1, len(column) * (len(column) - 1))

    average = {k: sum(coincidence(n[i::k]) for i in range(k)) / k for k in range(1, longest_key + 1)}
    best = max(average.values())
    length = min(k for k, v in average.items() if v > 0.88 * best)
    key = []
    for i in range(length):
        column = n[i::length]
        fits = [sum(freq[(v - s) % 26] for v in column) for s in range(26)]
        key.append(fits.index(max(fits)))
    return ("".join(AZ[k] for k in key),
            "".join(AZ[(v - key[i % length]) % 26] for i, v in enumerate(n)))


# ---------- lesson 2 ----------

def break_substitution(text: str, restarts: int = 12, seed: int = 1) -> str:
    rng = random.Random(seed)
    n = [AZ.index(c) for c in text]
    pairs = [[0] * 26 for _ in range(26)]
    for a, b in zip(n, n[1:]):
        pairs[a][b] += 1
    by_count = sorted(range(26), key=lambda v: -n.count(v))
    by_freq = sorted(range(26), key=lambda v: -FREQUENCY[AZ[v]])

    def part(key, letters):           # the part of the score that depends on these letters
        total = 0
        for a in letters:
            for b in range(26):
                total += pairs[a][b] * _PAIRS[key[a]][key[b]]
                if b not in letters:
                    total += pairs[b][a] * _PAIRS[key[b]][key[a]]
        return total

    best_key, best_total = None, float("-inf")
    for attempt in range(restarts):
        key = [0] * 26
        for c, p in zip(by_count, by_freq):
            key[c] = p
        for _ in range(attempt * 3):  # later attempts start further away
            a, b = rng.sample(range(26), 2)
            key[a], key[b] = key[b], key[a]
        improved = True
        while improved:
            improved = False
            for a in range(26):
                for b in range(a + 1, 26):
                    before = part(key, (a, b))
                    key[a], key[b] = key[b], key[a]
                    if part(key, (a, b)) > before:
                        improved = True
                    else:
                        key[a], key[b] = key[b], key[a]
        total = sum(pairs[a][b] * _PAIRS[key[a]][key[b]] for a in range(26) for b in range(26))
        if total > best_total:
            best_key, best_total = key[:], total
    return "".join(AZ[best_key[v]] for v in n)


# ---------- lesson 5: weak generators ----------

def middle_square_prg(seed: bytes, n: int) -> bytes:
    """Von Neumann's generator with 4 digits. Every number gives 2 bytes."""
    x, out = int.from_bytes(seed, "big") % 10_000, bytearray()
    while len(out) < n:
        x = x * x // 100 % 10_000
        out += x.to_bytes(2, "big")
    return bytes(out[:n])


def lcg_prg(seed: bytes, n: int) -> bytes:
    """Alice's machine with multiply = 621, add = 3. Every number has 9 digits and gives 4 bytes."""
    x, out = int.from_bytes(seed, "big") % 1_000_000_000, bytearray()
    while len(out) < n:
        x = (621 * x + 3) % 1_000_000_000
        out += x.to_bytes(4, "big")
    return bytes(out[:n])


def python_random_prg(seed: bytes, n: int) -> bytes:
    """The random module of Python."""
    return random.Random(seed).randbytes(n)
