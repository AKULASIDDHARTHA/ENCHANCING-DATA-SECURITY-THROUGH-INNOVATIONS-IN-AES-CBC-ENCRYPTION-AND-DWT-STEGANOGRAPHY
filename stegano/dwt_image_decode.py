import cv2
import pywt
from crypto.encryption import aes_decrypt


def dwt_extract_image(stego_path, key):
    img = cv2.imread(stego_path)
    b, _, _ = cv2.split(img)

    LL, (LH, HL, HH) = pywt.dwt2(b.astype(float), "haar")

    bits = []
    for row in HH:
        for v in row:
            bits.append(str(int(v) & 1))

    # Convert bits → bytes
    data = bytes(
        int("".join(bits[i:i + 8]), 2)
        for i in range(0, len(bits) - 7, 8)
    )

    # READ HEADER (CRITICAL)
    msg_len = int.from_bytes(data[:4], "big")

    # EXTRACT EXACT CIPHERTEXT
    encrypted = data[4:4 + msg_len]

    # ✅ NOW SAFE TO DECRYPT
    return aes_decrypt(encrypted, key).decode()
