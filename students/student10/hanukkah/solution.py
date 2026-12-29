import math, itertools
from pathlib import Path
from collections import Counter

ALPHABET = "אבגדהוזחטיכלמנסעפצקרשת"
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
DREIDELS = {"ש": "נגהש", "פ": "נגהפ"}
SPINS = range(4, 9)
HERE = Path(__file__).resolve().parent
_CANDIDATES = [
    HERE.parents[2] / "assignments" / "hw-hanukkah" / "stories.md",
    HERE / "stories.md",
]
CORPUS = next((p for p in _CANDIDATES if p.exists()), _CANDIDATES[0])
IDX = {c: i for i, c in enumerate(ALPHABET)}

def normalize(text):
    return "".join(c for c in text.translate(FINALS) if c in ALPHABET)

def load_letter(path=None):
    path = Path(path) if path else HERE / "letter.txt"
    lines = [l.strip() for l in path.read_text(encoding="utf-8").splitlines()]
    return normalize("".join(l for l in lines if l and not l.startswith("#")))

def encrypt(plaintext, primer):
    key = primer + plaintext
    return "".join(ALPHABET[(IDX[p] + IDX[key[i]]) % 22] for i, p in enumerate(plaintext))

def decrypt(ciphertext, primer):
    key = list(primer)
    out = []
    for i, c in enumerate(ciphertext):
        p = ALPHABET[(IDX[c] - IDX[key[i]]) % 22]
        out.append(p)
        key.append(p)
    return "".join(out)

def candidate_primers(dreidel_letters, spins):
    return ["".join(t) for t in itertools.product(dreidel_letters, repeat=spins)]

_bi = None
def _model():
    global _bi
    if _bi is None:
        txt = normalize(CORPUS.read_text(encoding="utf-8")) if CORPUS.exists() else ""
        pairs = Counter(zip(txt, txt[1:]))
        tot = sum(pairs.values()) or 1
        _bi = {(a, b): math.log((pairs.get((a, b), 0) + 0.5) / (tot + 0.5 * 484))
               for a in ALPHABET for b in ALPHABET}
    return _bi

def hebrew_score(text):
    m = _model()
    if len(text) < 2:
        return 0.0
    return sum(m[(a, b)] for a, b in zip(text, text[1:])) / (len(text) - 1)

def break_letter(ciphertext):
    best = None
    seen = {}
    for d, letters in DREIDELS.items():
        for n in SPINS:
            for p in candidate_primers(letters, n):
                if p in seen:
                    continue
                pt = decrypt(ciphertext, p)
                s = hebrew_score(pt)
                seen[p] = s
                if best is None or s > best[0]:
                    best = (s, d, p, pt)
    _, d, p, pt = best
    # if primer is shared, pick dreidel by the letter that appears
    if "ש" in p: d = "ש"
    elif "פ" in p: d = "פ"
    return d, p, pt

if __name__ == "__main__":
    import time; t=time.time()
    d, p, pt = break_letter(load_letter("/mnt/user-data/uploads/letter.txt"))
    print("dreidel:", d, " spins:", len(p), p)
    print(pt); print(time.time()-t)
