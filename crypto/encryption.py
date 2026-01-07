import hashlib, os
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend


def _key(key):
    return hashlib.sha256(key.encode()).digest()


def aes_encrypt(data, key):
    key = _key(key)
    iv = os.urandom(16)

    padder = padding.PKCS7(128).padder()
    padded = padder.update(data) + padder.finalize()

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    enc = cipher.encryptor()

    return iv + enc.update(padded) + enc.finalize()


def aes_decrypt(data, key):
    key = _key(key)
    iv, ciphertext = data[:16], data[16:]

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    dec = cipher.decryptor()

    padded = dec.update(ciphertext) + dec.finalize()

    unpadder = padding.PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()
# ---- NEW WRAPPER FOR VIDEO COMPATIBILITY ----
def encrypt_message(text, key):
    return aes_encrypt(text, key)
