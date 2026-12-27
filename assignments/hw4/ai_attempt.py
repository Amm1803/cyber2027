# "Eve's intern" asked an AI to forge the payment orders, and got this code.
# The AI said: "This works for both stages: it changes the account and fixes the checksum."
# It does not. Find every mistake and explain each one in answers.md.

def forge(cipher_hex: str, bob_account: str, eve_account: str) -> str:
    c = bytearray.fromhex(cipher_hex)
    template = "העבר 0000000 ₪ לחשבון 0000 אסמכתא 0"
    pos = template.index("לחשבון") + len("לחשבון ")      # where the account number starts
    fix = 0
    for i in range(4):
        d = ord(bob_account[i]) ^ ord(eve_account[i])
        c[pos + i] ^= d
        fix ^= d
    c[-1] ^= fix                                          # fix the checksum
    return c.hex(" ")
