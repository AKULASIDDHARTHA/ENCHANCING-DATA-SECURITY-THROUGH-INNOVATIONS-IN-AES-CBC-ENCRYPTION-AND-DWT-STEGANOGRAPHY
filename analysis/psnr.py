import cv2, math
import numpy as np

def calculate_psnr(orig, stego):
    o = cv2.imread(orig, 0)
    s = cv2.imread(stego, 0)
    mse = np.mean((o - s) ** 2)
    if mse == 0:
        return 100
    return 10 * math.log10((255 ** 2) / mse)
