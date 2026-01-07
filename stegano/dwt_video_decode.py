import os
import cv2
from crypto.encryption import aes_decrypt

# ============================================================
#  SIMPLEST DECODING: READ FROM VIDEO FILE END
# ============================================================
def dwt_extract_video(video_path, password):
    """
    Extract hidden message from video file.
    
    The encrypted data is appended at the END of the video file.
    Video players ignore extra data at the end and play normally.
    """
    
    try:
        # -------- STEP 1: VERIFY VIDEO IS VALID --------
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        cap.release()

        print(f"📹 Video: {width}x{height}, {total_frames} frames")

        # -------- STEP 2: READ FILE AND FIND MARKER --------
        with open(video_path, 'rb') as f:
            file_data = f.read()

        marker = b'STEGO_DATA_START'
        marker_pos = file_data.find(marker)

        if marker_pos == -1:
            raise ValueError(
                "❌ No hidden data found in this video.\n"
                "This might not be a valid stego video."
            )

        print(f"🔍 Found marker at position: {marker_pos}")

        # -------- STEP 3: EXTRACT ENCRYPTED DATA --------
        # Skip marker, read everything after it
        encrypted_data = file_data[marker_pos + len(marker):]

        if len(encrypted_data) == 0:
            raise ValueError("No encrypted data found after marker")

        print(f"🔐 Extracted {len(encrypted_data)} bytes of encrypted data")

        # -------- STEP 4: DECRYPT --------
        password = password.strip()

        try:
            plaintext = aes_decrypt(encrypted_data, password)
            message = plaintext.decode("utf-8")

            print("✅ Decryption successful!")
            return message

        except UnicodeDecodeError as e:
            raise ValueError(
                f"Decryption produced invalid UTF-8.\n"
                f"Most likely cause: WRONG PASSWORD."
            )
        except ValueError as e:
            error_msg = str(e).lower()
            if "padding" in error_msg or "incorrect" in error_msg:
                raise ValueError(
                    "❌ Decryption failed – WRONG PASSWORD.\n"
                    f"Error: {str(e)}"
                )
            else:
                raise ValueError(f"❌ Decryption failed: {str(e)}")
        except Exception as e:
            raise ValueError(f"❌ Unexpected error during decryption: {str(e)}")

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"❌ Extraction failed: {str(e)}")