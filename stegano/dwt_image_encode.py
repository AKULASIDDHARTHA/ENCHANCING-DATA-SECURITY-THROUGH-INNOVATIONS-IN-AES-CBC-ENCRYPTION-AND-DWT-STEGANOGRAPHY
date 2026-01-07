import cv2
import pywt                     # ✓ FIX: proper import
import numpy as np
import hashlib
from crypto.encryption import aes_encrypt


def dwt_embed_image(input_path, message, password, output_path):
    """
    Hybrid DWT analysis + pixel-domain LSB embedding.
    Deterministic for PNG + AES-CBC (IV prefixed).
    """

    img = cv2.imread(input_path)
    if img is None:
        raise ValueError(f"Cannot read image: {input_path}")

    h, w = img.shape[:2]
    print(f"Input size: {w}x{h}")

    # ----- ENCRYPT MESSAGE -----
    encrypted = aes_encrypt(message.encode("utf-8"), password)

    # checksum on encrypted
    checksum = hashlib.sha256(encrypted).digest()

    # payload format
    payload = len(encrypted).to_bytes(4, "big") + encrypted + checksum
    print(f"Encrypted: {len(encrypted)} bytes, checksum {len(checksum)} bytes")

    # dump for proof
    with open("payload.bin", "wb") as f:
        f.write(payload)

    # ----- BIT STREAM -----
    bit_stream = "".join(f"{b:08b}" for b in payload)
    total_bits = len(bit_stream)

    if total_bits > w * h:
        raise ValueError("Message too large for this PNG")

    # ----- DWT ANALYSIS (blue channel) -----
    b, g, r = cv2.split(img)

    LL, (LH, HL, HH) = pywt.dwt2(b.astype(np.float32), "haar")  # ✓ now valid
    print("DWT analysis performed on blue channel")

    # ----- EMBED IN BLUE PIXELS -----
    b_flat = b.flatten()

    for i in range(total_bits):
        b_flat[i] = (b_flat[i] & 0xFE) | int(bit_stream[i])

    b_mod = b_flat.reshape(b.shape).astype(np.uint8)

    stego = cv2.merge([b_mod, g, r])

    # Save PNG lossless
    if cv2.imwrite(output_path, stego, [cv2.IMWRITE_PNG_COMPRESSION, 0]):
        print(f"✓ Saved stego image: {output_path}")
        return output_path
    else:
        raise Exception("Cannot save stego PNG")
