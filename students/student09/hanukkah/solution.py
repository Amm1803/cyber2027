from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path
import math

ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"
SOFIT_TO_REGULAR = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}
IDX_TO_CHAR = {i: ch for i, ch in enumerate(ALPHABET)}

DREIDELS = {
    "local": "נגהפ",
    "alexandria": "נגהש",
}
SPINS = range(4, 9)


def normalize(text: str) -> str:
    """מנקה תווים שאינם אותיות עבריות וממירה סופיות לרגילות."""
    out: list[str] = []
    for ch in text:
        ch = SOFIT_TO_REGULAR.get(ch, ch)
        if ch in CHAR_TO_IDX:
            out.append(ch)
    return "".join(out)


def encrypt(plaintext: str, primer: str) -> str:
    """מצפין ב-Autokey: מפתח התחלתי (primer) ואחריו הטקסט הגלוי המנורמל."""
    plain = normalize(plaintext)
    key_stream = normalize(primer) + plain
    return "".join(
        IDX_TO_CHAR[(CHAR_TO_IDX[p] + CHAR_TO_IDX[k]) % 22]
        for p, k in zip(plain, key_stream)
    )


def decrypt(ciphertext: str, primer: str) -> str:
    """מפענח Autokey ומחזיר את הטקסט הגלוי המנורמל."""
    cipher = normalize(ciphertext)
    primer_idx = [CHAR_TO_IDX[c] for c in normalize(primer)]
    m = len(primer_idx)
    plain_idx: list[int] = []

    for i, ch in enumerate(cipher):
        c_val = CHAR_TO_IDX[ch]
        k_val = primer_idx[i] if i < m else plain_idx[i - m]
        plain_idx.append((c_val - k_val) % 22)

    return "".join(IDX_TO_CHAR[v] for v in plain_idx)


def candidate_primers(dreidel_letters: str, spins: int) -> list[str]:
    """מחזיר את כל רצפי הסיבובים האפשריים באורך spins מתוך אותיות הסביבון."""
    letters = normalize(dreidel_letters)
    return ["".join(seq) for seq in product(letters, repeat=spins)]


def build_bigram_scorer(corpus_text: str, alpha: float = 0.5):
    """בונה פונקציית ניקוד לוגריתמית לפי ביגרמות עבריות מתוך קורפוס."""
    clean = normalize(corpus_text)
    counts = Counter(clean[i : i + 2] for i in range(len(clean) - 1))
    total = sum(counts.values())
    vocab = 22 * 22

    def score(text: str) -> float:
        norm = normalize(text)
        if len(norm) < 2:
            return float("-inf")
        total_lp = 0.0
        for i in range(len(norm) - 1):
            bg = norm[i : i + 2]
            prob = (counts[bg] + alpha) / (total + alpha * vocab)
            total_lp += math.log(prob)
        return total_lp / (len(norm) - 1)

    return score


def break_letter(ciphertext: str, corpus_text: str = ""):
    """מחפש את הסביבון, מספר הסיבובים, הרצף והפענוח בעלי ציון הביגרמות הגבוה ביותר."""
    scorer = build_bigram_scorer(corpus_text)
    best = None

    for dreidel_name, letters in DREIDELS.items():
        for spins in SPINS:
            for primer in candidate_primers(letters, spins):
                plain = decrypt(ciphertext, primer)
                sc = scorer(plain)
                if best is None or sc > best["score"]:
                    best = {
                        "dreidel": dreidel_name,
                        "spins": spins,
                        "primer": primer,
                        "score": sc,
                        "plaintext": plain,
                    }
    return best


def load_letter(path: str = "letter.txt") -> str:
    return Path(path).read_text(encoding="utf-8")
