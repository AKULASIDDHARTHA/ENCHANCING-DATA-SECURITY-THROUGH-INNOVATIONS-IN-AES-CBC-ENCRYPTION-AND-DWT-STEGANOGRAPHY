import cv2
import pywt
import numpy as np
from crypto.encryption import aes_encrypt


def dwt_embed_image(input_path, message, key, output_path):
    img = cv2.imread(input_path)
    h, w = img.shape[:2]

    b, g, r = cv2.split(img)

    # Encrypt
    encrypted = aes_encrypt(message.encode(), key)

    # HEADER: 4 bytes length + encrypted
    payload = len(encrypted).to_bytes(4, "big") + encrypted
    bits = "".join(f"{byte:08b}" for byte in payload)

    # DWT on BLUE channel
    LL, (LH, HL, HH) = pywt.dwt2(b.astype(np.float32), "haar")
    HH = HH.copy()

    idx = 0
    for i in range(HH.shape[0]):
        for j in range(HH.shape[1]):
            if idx >= len(bits):
                break
            HH[i, j] = (int(HH[i, j]) & ~1) | int(bits[idx])
            idx += 1
        if idx >= len(bits):
            break

    # Inverse DWT
    b_stego = pywt.idwt2((LL, (LH, HL, HH)), "haar")
    b_stego = np.clip(b_stego[:h, :w], 0, 255).astype(np.uint8)

    # Merge (COLOR SAFE)
    stego = cv2.merge([b_stego, g[:h, :w], r[:h, :w]])
    cv2.imwrite(output_path, stego)
