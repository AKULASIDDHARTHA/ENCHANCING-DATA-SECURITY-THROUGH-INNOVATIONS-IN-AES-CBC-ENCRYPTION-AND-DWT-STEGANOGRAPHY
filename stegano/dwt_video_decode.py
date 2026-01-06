import cv2, pywt, numpy as np
from crypto.encryption import aes_decrypt

def dwt_extract_video(video_path, key):
    cap = cv2.VideoCapture(video_path)
    bits = ""

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        b = frame[:, :, 0].astype(np.float32)
        LL, _ = pywt.dwt2(b, "haar")
        flat = LL.flatten()

        for v in flat:
            bits += str(int(v) & 1)

    cap.release()

    data = bytearray()
    for i in range(0, len(bits), 8):
        byte = bits[i:i+8]
        if len(byte) < 8:
            break
        data.append(int(byte, 2))

    msg_len = int.from_bytes(data[:4], "big")
    encrypted = bytes(data[4:4 + msg_len])

    return aes_decrypt(encrypted, key).decode()
