"""Hanukkah challenge - the entangled dreidels.

Copy this file to  students/studentXX/hanukkah/solution.py  and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.
Texts are Hebrew letters only (22 letters), no spaces; final letters are written as regular letters.
"""
from itertools import product
from math import log
from pathlib import Path

ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"          # shift of each letter = its index (א=0 ... ת=21)
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
DREIDELS = {"ש": "נגהש", "פ": "נגהפ"}          # the diaspora dreidel and the Land-of-Israel dreidel
SPINS = range(4, 9)                            # the number of spins is hidden: 4 to 8
HERE = Path(__file__).resolve().parent
STORIES = HERE.parents[2] / "assignments" / "hw-hanukkah" / "stories.md"   # a Hebrew corpus you may use

INDEX = {letter: i for i, letter in enumerate(ALPHABET)}

# Approximate frequencies of the 22 letters in ordinary Hebrew text
# (final letters counted as regular ones). Used only as a fallback if the
# stories corpus is not available.
LETTER_FREQ = {
    "א": 0.045, "ב": 0.050, "ג": 0.012, "ד": 0.025, "ה": 0.095,
    "ו": 0.100, "ז": 0.008, "ח": 0.025, "ט": 0.015, "י": 0.100,
    "כ": 0.025, "ל": 0.055, "מ": 0.065, "נ": 0.040, "ס": 0.012,
    "ע": 0.030, "פ": 0.028, "צ": 0.015, "ק": 0.015, "ר": 0.050,
    "ש": 0.045, "ת": 0.060,
}


def normalize(text: str) -> str:
    """Keep Hebrew letters only and turn final letters into regular ones. (Ready - do not change.)"""
    return "".join(c for c in text.translate(FINALS) if c in ALPHABET)


def load_letter(path=None) -> str:
    """Read letter.txt and return the ciphertext as one string. (Ready - do not change.)"""
    path = Path(path) if path else HERE / "letter.txt"
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return normalize("".join(l for l in lines if l and not l.startswith("#")))


def encrypt(plaintext: str, primer: str) -> str:
    """Dreidel autokey: the key is the primer (the 6 dreidel letters) followed by the plaintext itself."""
    plaintext = normalize(plaintext)
    primer = normalize(primer)
    key = primer + plaintext
    return "".join(
        ALPHABET[(INDEX[letter] + INDEX[key[i]]) % 22]
        for i, letter in enumerate(plaintext)
    )


def decrypt(ciphertext: str, primer: str) -> str:
    """The inverse of encrypt. Careful: every letter you decrypt becomes part of the key."""
    ciphertext = normalize(ciphertext)
    primer = normalize(primer)
    plain = []
    for i, letter in enumerate(ciphertext):
        key_letter = primer[i] if i < len(primer) else plain[i - len(primer)]
        plain.append(ALPHABET[(INDEX[letter] - INDEX[key_letter]) % 22])
    return "".join(plain)


def candidate_primers(dreidel_letters: str, spins: int) -> list[str]:
    """Every primer that `spins` spins of a dreidel with these 4 letters can produce."""
    letters = normalize(dreidel_letters)
    return ["".join(spin) for spin in product(letters, repeat=spins)]


def _bigram_log_probs() -> dict:
    """Log probabilities of letter pairs, learned from stories.md if available."""
    counts = {}
    total = 0
    try:
        corpus = normalize(STORIES.read_text(encoding="utf-8"))
    except OSError:
        corpus = ""
    if len(corpus) > 200:
        for a, b in zip(corpus, corpus[1:]):
            counts[a + b] = counts.get(a + b, 0) + 1
            total += 1
    else:
        # Fallback: independent letters from the frequency table above.
        for a in ALPHABET:
            for b in ALPHABET:
                counts[a + b] = LETTER_FREQ[a] * LETTER_FREQ[b] * 100000
        total = sum(counts.values())
    # Add-one smoothing so unseen pairs are unlikely but not impossible.
    return {
        a + b: log((counts.get(a + b, 0) + 1) / (total + 22 * 22))
        for a in ALPHABET
        for b in ALPHABET
    }


_BIGRAM_LOG = _bigram_log_probs()
_LETTER_LOG = {letter: log(freq) for letter, freq in LETTER_FREQ.items()}


def hebrew_score(text: str) -> float:
    """Higher = looks more like Hebrew. Your choice how: letters, pairs of letters, words..."""
    text = normalize(text)
    if not text:
        return float("-inf")
    if len(text) == 1:
        return _LETTER_LOG[text]
    score = sum(_BIGRAM_LOG[a + b] for a, b in zip(text, text[1:]))
    return score / (len(text) - 1)


def break_letter(ciphertext: str) -> tuple[str, str, str]:
    """Full attack with no hints.

    You do not know the dreidel, and you do not know how many times it was spun (4 to 8).
    Returns (dreidel, primer, plaintext), where dreidel is "ש" or "פ":
    the 4th letter of the dreidel that the brothers used, and len(primer) is the number of spins.
    """
    ciphertext = normalize(ciphertext)
    # Score only the first 120 letters while searching: plenty to identify
    # the right primer, and much faster than scoring the whole letter
    # 174,592 times. The winning primer is then used on the full letter.
    sample = ciphertext[:120]
    best = None  # (score, dreidel, primer)
    for dreidel, letters in DREIDELS.items():
        for spins in SPINS:
            for primer in candidate_primers(letters, spins):
                score = hebrew_score(decrypt(sample, primer))
                if best is None or score > best[0]:
                    best = (score, dreidel, primer)
    _, dreidel, primer = best
    return dreidel, primer, decrypt(ciphertext, primer)


if __name__ == "__main__":
    dreidel, primer, plaintext = break_letter(load_letter())
    print("dreidel:", dreidel, " spins:", len(primer), primer)
    print(plaintext)
