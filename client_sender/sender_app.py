import os
import sys
import streamlit as st
import requests

# Add project root
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from stegano.dwt_image_encode import dwt_embed_image
from stegano.dwt_video_encode import encode_video_dwt

st.set_page_config(page_title="Sender", layout="wide")
st.title("🔐 Sender – Secure Steganography")

uploaded_file = st.file_uploader(
    "Upload Image or Video",
    type=["png", "jpg", "jpeg", "mp4", "avi"]
)

message = st.text_area("Enter Secret Message")
key = st.text_input("Enter Secret Key", type="password")

SERVER_URL = "http://127.0.0.1:8000/upload/"

# ---------------- DISPLAY ORIGINAL ----------------
if uploaded_file:
    st.subheader("📂 Original Media Preview")

    if uploaded_file.type.startswith("image"):
        st.image(uploaded_file, caption="Original Image", use_column_width=True)
    else:
        st.video(uploaded_file)

# ---------------- ENCODE & UPLOAD ----------------
if st.button("🔐 Encode & Upload"):
    if not uploaded_file or not message or not key:
        st.warning("Please upload file, enter message and secret key")
        st.stop()

    input_path = uploaded_file.name
    with open(input_path, "wb") as f:
        f.write(uploaded_file.read())

    # IMAGE
    if input_path.lower().endswith((".png", ".jpg", ".jpeg")):
        output_path = "stego_image.png"
        dwt_embed_image(input_path, message, key, output_path)

        st.subheader("🖼 Stego Image Preview")
        st.image(output_path, caption="Stego Image", use_column_width=True)

    # VIDEO
    else:
        output_path = "stego_video.avi"
        encode_video_dwt(input_path, message, key, output_path)

        st.subheader("🎥 Stego Video Preview")
        st.video(output_path)

    # Upload to server
    with open(output_path, "rb") as f:
        r = requests.post(SERVER_URL, files={"file": f})

    if r.status_code == 200:
        st.success("✅ Uploaded Successfully")
        st.write("📎 File ID:", r.json()["file_id"])
    else:
        st.error("Upload failed")

    os.remove(input_path)
    os.remove(output_path)
