import os
import cv2
import shutil
from crypto.encryption import aes_encrypt as encrypt_message

# ============================================================
#  SIMPLEST APPROACH: APPEND TO VIDEO FILE
# ============================================================
def dwt_embed_video(video_path, secret_message, output_path, key):
    """
    SIMPLEST VIDEO STEGANOGRAPHY:
    1. Read original video file
    2. Encrypt message
    3. Append encrypted data to video file
    4. Video still plays perfectly!
    
    No pixel manipulation, no compression loss, 100% reliable.
    """
    
    try:
        # -------- STEP 1: COPY VIDEO FILE --------
        # Select output format based on input
        if video_path.lower().endswith(('.avi', '.mkv', '.mov')):
            output_path = os.path.splitext(output_path)[0] + '.avi'
        else:
            output_path = os.path.splitext(output_path)[0] + '.mp4'

        print(f"📹 Copying video: {video_path}")
        shutil.copy2(video_path, output_path)
        print(f"✅ Video copied to: {output_path}")

        # -------- STEP 2: VERIFY VIDEO IS VALID --------
        cap = cv2.VideoCapture(output_path)
        if not cap.isOpened():
            raise RuntimeError("❌ Video file is invalid or corrupted")
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        cap.release()

        print(f"📊 Video: {width}x{height}, {total_frames} frames @ {fps} FPS")

        # -------- STEP 3: ENCRYPT MESSAGE --------
        message_bytes = secret_message.strip().encode("utf-8")
        encrypted_data = encrypt_message(message_bytes, key)
        
        print(f"🔐 Message encrypted: {len(encrypted_data)} bytes")

        # -------- STEP 4: CREATE WRAPPER --------
        # Format: MARKER + encrypted_data
        # MARKER = "STEGO_DATA_START" (16 bytes) so decoder knows where data starts
        marker = b'STEGO_DATA_START'
        wrapper = marker + encrypted_data

        print(f"📦 Total wrapper: {len(wrapper)} bytes (16 byte marker + {len(encrypted_data)} bytes encrypted)")

        # -------- STEP 5: APPEND TO VIDEO FILE --------
        with open(output_path, 'ab') as f:
            f.write(wrapper)

        final_size = os.path.getsize(output_path)
        print(f"✅ Appended encrypted data to video file")
        print(f"📊 Final file size: {final_size / (1024*1024):.2f} MB")

        return output_path

    except Exception as e:
        raise RuntimeError(str(e))