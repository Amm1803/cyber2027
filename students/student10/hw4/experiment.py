"""Part C: histogram of byte values before and after OTP encryption.
Usage: python experiment.py some_long_text_file"""
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plain = open(sys.argv[1], "rb").read()
key = os.urandom(len(plain))
cipher = bytes(p ^ k for p, k in zip(plain, key))

fig, axes = plt.subplots(2, 1, figsize=(10, 7))
for ax, data, title in ((axes[0], plain, "Plaintext"), (axes[1], cipher, "After OTP")):
    ax.hist(list(data), bins=range(257))
    ax.set_title(f"{title} ({len(data)} bytes)")
    ax.set_xlabel("byte value")
    ax.set_ylabel("count")
plt.tight_layout()
plt.savefig("histogram.png", dpi=120)
