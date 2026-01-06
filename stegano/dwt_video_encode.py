import cv2, pywt, numpy as np
from crypto.encryption import aes_encrypt

def dwt_embed_video(input_video, message, key, output_video):
    cap = cv2.VideoCapture(input_video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    out = cv2.VideoWriter(output_video, fourcc, fps, (w, h))

    encrypted = aes_encrypt(message.encode(), key)
    payload = len(encrypted).to_bytes(4, "big") + encrypted
    bits = "".join(f"{b:08b}" for b in payload)
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        b, g, r = cv2.split(frame)
        b = b.astype(np.float32)

        LL, (LH, HL, HH) = pywt.dwt2(b, "haar")
        flat = LL.flatten()

        for i in range(len(flat)):
            if idx < len(bits):
                flat[i] = int(flat[i]) & ~1 | int(bits[idx])
                idx += 1

        LL = flat.reshape(LL.shape)
        b_stego = pywt.idwt2((LL, (LH, HL, HH)), "haar")
        b_stego = np.clip(b_stego, 0, 255).astype(np.uint8)

        out.write(cv2.merge([b_stego, g, r]))

    cap.release()
    out.release()
