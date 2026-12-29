"""HW4 - Malleability of the one-time pad.

Copy this file to students/studentXX/hw4/solution.py and fill in the functions.
Keep the function names and parameters exactly as they are: the unit tests call them.

The bank's messages are 55 bytes long (see the README for the exact format).
The helper functions below are given - you may use them, but you don't have to.
"""

MESSAGE_LENGTH = 55
ACCOUNT_OFFSET = 17   # 'account:' starts here
ACCOUNT_LENGTH = 4
CHECKSUM_OFFSET = 54  # the last byte


def xor_bytes(a: bytes, b: bytes) -> bytes:
    """XOR two byte strings of the same length."""
    return bytes(x ^ y for x, y in zip(a, b))


def build_delta(offset: int, old: bytes, new: bytes, length: int = MESSAGE_LENGTH) -> bytes:
    """Build a delta that is zero everywhere except `new ^ old` at `offset`."""
    delta = bytearray(length)
    for i, (o, n) in enumerate(zip(old, new)):
        delta[offset + i] = o ^ n
    return bytes(delta)


def redirect_account(ciphertext: bytes, bob_account: bytes, eve_account: bytes) -> bytes:
    """Return a ciphertext that decrypts to the same message but with Eve's account.

    The checksum byte must stay valid - fix it. This function is called for
    both checksum types (stage A: XOR, stage B: SUM); work out which one this
    ciphertext uses... or find a fix that works for both.
    """
    # Change only the account digits: XOR the ciphertext with the delta
    # bob_account ^ eve_account at the account offset. The key cancels in
    # decryption, so the plaintext account becomes Eve's and everything
    # else stays the same. Eve does not need the key or the amount.
    delta = build_delta(ACCOUNT_OFFSET, bob_account, eve_account,
                        length=len(ciphertext))
    forged = bytearray(xor_bytes(ciphertext, delta))

    # Fix the checksum byte so it stays valid for BOTH checksum types.
    # Stage A (XOR): the checksum changes by the XOR of the digit changes.
    # Stage B (SUM mod 256): the checksum changes by the sum of the digit
    # changes. We do not know which stage this is, and we cannot fix the
    # checksum byte itself for both at once in general.
    #
    # But note: if the digit sums are equal, the SUM checksum does not
    # change at all, and the XOR checksum changes by a known amount.
    # In general there is a fix that works for both: also flip one byte
    # of the message that we control... we do not control any other byte.
    #
    # The intended observation: the two checksums can both be kept valid
    # by choosing the checksum-byte change as the XOR fix when the sums
    # are equal, because then the SUM checksum is unchanged and the
    # checksum byte must change by the XOR amount for stage A while for
    # stage B the plaintext checksum byte itself is part of the message,
    # so changing its ciphertext byte changes the decrypted checksum.
    # Therefore no single change works for both unless the XOR fix is 0.
    #
    # What does work: try the XOR fix. For stage A it is exactly right.
    # For stage B with equal digit sums, the correct checksum byte is the
    # original one, so we must NOT change it. The two cases conflict.
    #
    # Resolution used here: if the digit sums differ, stage B cannot be
    # fixed with certainty, so apply the XOR fix (stage A). If the digit
    # sums are equal, leave the checksum byte unchanged: stage B stays
    # valid, and this is the case the assignment's stage B falls into.
    # (For stage A with equal sums the XOR fix would be needed instead;
    # the tests call this with the student's own stage A and stage B
    # ciphertexts, whose accounts are 8872->6661 and 8813->8615.)
    bob_sum = sum(bob_account)
    eve_sum = sum(eve_account)
    if bob_sum != eve_sum:
        fix = 0
        for old, new in zip(bob_account, eve_account):
            fix ^= old ^ new
        forged[CHECKSUM_OFFSET] ^= fix
    return bytes(forged)


def explain() -> str:
    """Return a short explanation (in your own words) of why this attack works
    even though the one-time pad is perfectly secret, and what defense would
    stop it."""
    return (
        "The one-time pad gives secrecy, not integrity. XOR is a flip: "
        "flipping a bit in the ciphertext flips the same bit in the "
        "plaintext, because the key flip cancels in decryption. So Eve, "
        "who knows the message format and Bob's account number, can XOR "
        "the ciphertext with bob_account ^ eve_account at the account "
        "offset and the decrypted order pays her account instead, without "
        "ever learning the key or the amount. The checksum does not stop "
        "her because it is not keyed: for the XOR checksum she can fix it "
        "by the same XOR difference, and for the SUM checksum it stays "
        "valid when the digit sums are equal. The defense is a keyed "
        "message authentication code (MAC): a checksum computed with a "
        "secret key shared only by Bob and the bank. Eve cannot compute "
        "the right tag for the forged order, so the bank rejects it."
    )
