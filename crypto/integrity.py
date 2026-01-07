import hashlib

# ------------------------------------------------------------
# CORRECT VERSION – ONLY ONE FUNCTION IS REQUIRED
# ------------------------------------------------------------

def compute_checksum(data: bytes) -> str:
    """
    Compute SHA-256 checksum and return hex string.
    This is used by:
      - dwt_video_encode.py
      - dwt_video_decode.py
    """
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("Checksum input must be bytes.")

    return hashlib.sha256(data).hexdigest()
