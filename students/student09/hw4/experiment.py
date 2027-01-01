"""HW4 experiment: byte histogram before/after one-time-pad encryption.
Writes histogram.png and prints how many distinct byte values appear."""
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from solution import byte_histogram, key_for

# A long Hebrew text stands in for many bank instructions.
TEXT = ("העבירו לחשבון 8872 סכום של 500 שקלים תודה רבה " * 200).encode("utf-8")
KEY = os.urandom(len(TEXT))
CIPHER = key_for(TEXT, KEY)  # XOR is symmetric

if __name__ == "__main__":
    for name, data in (("before OTP", TEXT), ("after OTP", CIPHER)):
        hist = byte_histogram(data)
        print(name, "distinct byte values:", len(hist),
              "most common:", hist.most_common(3))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for ax, (name, data) in zip(axes, (("before OTP", TEXT), ("after OTP", CIPHER))):
        counts = Counter(data)
        ax.bar(range(256), [counts.get(i, 0) for i in range(256)], width=1)
        ax.set_title(name)
        ax.set_xlabel("byte value")
    axes[0].set_ylabel("count")
    fig.tight_layout()
    fig.savefig("histogram.png", dpi=150)
    print("wrote histogram.png")
