#!/usr/bin/env python3
"""
Decrypt a Spring Security Encryptors.text() ciphertext.

Spring's Encryptors.text(password, salt) uses:
  - PBKDF2WithHmacSHA1, 1024 iterations, 32-byte key
  - AES/CBC/PKCS5Padding
  - The ciphertext is hex-encoded: first 16 bytes = IV, rest = ciphertext
"""
import binascii
import hashlib
import sys

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend


def decrypt_spring(password: str, salt_hex: str, ciphertext_hex: str) -> str:
    # Derive key using PBKDF2-HMAC-SHA1, 1024 iterations, 32-byte key
    salt_bytes = binascii.unhexlify(salt_hex)
    key = hashlib.pbkdf2_hmac("sha1", password.encode("utf-8"), salt_bytes, 1024, dklen=32)

    # The hex-encoded blob: first 32 hex chars (16 bytes) = IV, rest = ciphertext
    raw = binascii.unhexlify(ciphertext_hex)
    iv = raw[:16]
    ciphertext = raw[16:]

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(ciphertext) + decryptor.finalize()

    # Remove PKCS7 padding
    unpadder = padding.PKCS7(128).unpadder()
    plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()

    return plaintext.decode("utf-8")


if __name__ == "__main__":
    MASTER_KEY = "coleemchangkhocchutnaocoleemchangquantamanhrasao"
    SALT       = "944440b12311f820b2cf6acd2290b497"
    CIPHERTEXT = "31ec553ba0db1f70d5af3e97506169c01fb16f1846e698a2c770bb507c246a0ecfc0deb6c791a8a36bcdec30e75b00ca8b2ee1315e751be1999cce898eaa7024"

    try:
        raw_secret = decrypt_spring(MASTER_KEY, SALT, CIPHERTEXT)
        print(f"Raw bot secret: {raw_secret}")
    except Exception as e:
        print(f"Decryption failed: {e}", file=sys.stderr)
        sys.exit(1)
