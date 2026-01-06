import cv2
from skimage.metrics import structural_similarity as ssim

def calculate_ssim(orig, stego):
    o = cv2.imread(orig, 0)
    s = cv2.imread(stego, 0)
    score, _ = ssim(o, s, full=True)
    return score
