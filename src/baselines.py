import base64
import hashlib
import hmac
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def sha256_hex(nik):
    return hashlib.sha256(nik.encode()).hexdigest()


def hmac_hex(key, nik):
    return hmac.digest(key, nik.encode(), "sha256").hex()


class GcmEncryptor:
    def __init__(self, key):
        self._gcm = AESGCM(key)

    def encrypt(self, nik):
        nonce = os.urandom(12)
        ciphertext = self._gcm.encrypt(nonce, nik.encode(), None)
        return base64.b64encode(nonce + ciphertext).decode()
