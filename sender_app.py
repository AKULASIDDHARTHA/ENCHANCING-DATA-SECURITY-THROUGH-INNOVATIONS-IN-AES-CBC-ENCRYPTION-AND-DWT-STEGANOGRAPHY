import os
import sys
import streamlit as st
import requests
import cv2
import time
import shutil

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from stegano.dwt_image_encode import dwt_embed_image
from stegano.dwt_video_encode import dwt_embed_video

SERVER_URL = "http://127.0.0.1:8000/upload/"

st.set_page_config(page_title="Sender", layout="wide")
st.title("🔒 Sender – Secure Steganography")

uploaded_file = st.file_uploader(
    "Upload Image or Video",
    type=["png", "jpg", "jpeg", "mp4", "avi", "mkv", "mov"]
)

message = st.text_area("Enter Secret Message", placeholder="Type your secret message here...")
key = st.text_input("Enter Secret Key", type="password", placeholder="Choose a strong password")

# -------- ORIGINAL PREVIEW --------
if uploaded_file:
    st.subheader("📂 Original Media Preview")

    temp_path = "temp_original_" + uploaded_file.name

    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getvalue())

    if uploaded_file.type.startswith("image"):
        st.image(temp_path, caption="Original Image", use_container_width=True)
    else:
        try:
            st.video(uploaded_file)
        except:
            st.error("⚠️ Cannot preview uploaded video.")
        
    if os.path.exists(temp_path):
        try:
            os.remove(temp_path)
        except:
            pass

# -------- ENCODE & UPLOAD --------
if st.button("🔐 Encode & Upload", type="primary"):
    if not uploaded_file or not message or not key:
        st.warning("⚠️ Please provide all required fields:")
        if not uploaded_file:
            st.write("- Upload a file")
        if not message:
            st.write("- Enter a secret message")
        if not key:
            st.write("- Enter a secret key")
        st.stop()

    input_path = "input_file_" + str(int(time.time())) + "_" + uploaded_file.name
    output_path = None
    
    with open(input_path, "wb") as f:
        f.write(uploaded_file.getvalue())

    try:
        # ----- IMAGE PART -----
        if uploaded_file.type.startswith("image"):
            output_path = "stego_image_output.png"

            with st.spinner("🔄 Encoding image..."):
                import io
                import contextlib
                
                debug_output = io.StringIO()
                with contextlib.redirect_stdout(debug_output):
                    dwt_embed_image(input_path, message, key, output_path)

            st.subheader("🖼 Stego Image Preview")
            st.image(output_path, caption="Encoded Stego Image", use_container_width=True)
            
            with st.expander("🔍 Encoding Details"):
                st.code(debug_output.getvalue())

        # ----- VIDEO PART (LSB EMBEDDING) -----
        else:
            output_path = f"stego_video_output_{int(time.time())}"

            with st.spinner("🔄 Encoding video... This may take a moment."):
                import io
                import contextlib
                
                debug_output = io.StringIO()
                with contextlib.redirect_stdout(debug_output):
                    actual_output_path = dwt_embed_video(input_path, message, output_path, key)

                output_path = actual_output_path

            st.subheader("🎥 Stego Video Encoded")
            
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                st.info(f"📊 Encoded video size: {file_size / (1024*1024):.2f} MB")
                
                # Verify video can be opened
                cap = cv2.VideoCapture(output_path)
                if cap.isOpened():
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    
                    st.success(f"✅ Video encoded: {frame_count} frames @ {fps:.1f} FPS ({width}x{height})")
                    cap.release()
                    
                    with st.expander("🔍 Encoding Details"):
                        st.code(debug_output.getvalue())
                else:
                    cap.release()
                    st.error("❌ Video encoding failed - file cannot be opened")
                    with st.expander("Show encoding output"):
                        st.code(debug_output.getvalue())
                    st.stop()
            else:
                st.error("❌ Video encoding failed - output file not created")
                st.stop()

        # ----- UPLOAD TO SERVER -----
        st.divider()
        with st.spinner("☁️ Uploading to server..."):
            with open(output_path, "rb") as f:
                files = {"file": (os.path.basename(output_path), f)}
                r = requests.post(SERVER_URL, files=files, timeout=60)

        if r.status_code == 200:
            file_id = r.json()["file_id"]
            
            st.success("✅ Successfully uploaded to server!")
            
            st.subheader("📋 Share These Credentials")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.text_input("File ID", value=file_id, disabled=True, key="file_id_display")
            
            with col2:
                st.text_input("Secret Key", value=key, type="password", disabled=True, key="key_display")
            
            st.info("💡 Share both the File ID and Secret Key with the receiver securely")
            
            st.code(f"File ID: {file_id}\nSecret Key: {key}", language="text")
            
            with open(output_path, "rb") as f:
                st.download_button(
                    label="⬇️ Download Stego File",
                    data=f,
                    file_name=os.path.basename(output_path),
                    mime="application/octet-stream"
                )
            
        else:
            st.error(f"❌ Upload failed with status code: {r.status_code}")

    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to server. Make sure the server is running!")
        st.code("uvicorn main:app --reload", language="bash")
        
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        with st.expander("Show error details"):
            import traceback
            st.code(traceback.format_exc())

    finally:
        # Clean up input file
        if os.path.exists(input_path):
            try:
                os.remove(input_path)
            except:
                pass
        
        # Clean codec test files
        try:
            for file in os.listdir('.'):
                if file.startswith('codec_test_') or file.startswith('codec_test'):
                    os.remove(file)
        except:
            pass