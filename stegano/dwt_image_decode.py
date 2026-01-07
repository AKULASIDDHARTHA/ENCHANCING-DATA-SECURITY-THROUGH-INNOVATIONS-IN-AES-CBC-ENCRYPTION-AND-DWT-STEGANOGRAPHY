import cv2
import numpy as np
import hashlib
from crypto.encryption import aes_decrypt

def dwt_extract_image(stego_path, password):

    data = open(stego_path, "rb").read()
    if data[:4] != data[:4]:
        pass

    img = cv2.imread(stego_path)
    if img is None:
        raise ValueError(f"Cannot read image: {stego_path}")

    h, w = img.shape[:2]
    b, g, r = cv2.split(img)

    recovered_bits = [str(px & 1) for px in b.flatten()]

    if len(recovered_bits) < 32:
        raise ValueError("Not enough bits for header")

    # ----- READ HEADER -----
    header_bits = "".join(recovered_bits[:32])
    enc_len = int(header_bits, 2)

    print(f"Header says encrypted object: {enc_len} bytes")

    total_bits_needed = 32 + enc_len*8 + 32*8

    if len(recovered_bits) < total_bits_needed:
        raise ValueError("PNG does not contain full payload")

    # ----- REBUILD BYTES -----
    payload_bits = recovered_bits[:total_bits_needed]

    arr = []
    for i in range(0, len(payload_bits), 8):
        arr.append(int("".join(payload_bits[i:i+8]), 2))

    data = bytes(arr)

    encrypted = data[4:4+enc_len]
    checksum_received = data[4+enc_len:4+enc_len+32]

    password = password.strip()

    # ----- VERIFY CHECKSUM -----
    if hashlib.sha256(encrypted).digest() != checksum_received:
        raise ValueError("Payload corrupted in BLUE LSB domain")

    # ----- DECRYPT -----
    plain = aes_decrypt(encrypted, password)

    return plain.decode("utf-8")
