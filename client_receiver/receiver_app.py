import os
import sys
import streamlit as st
import requests

# Add project root
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

from stegano.dwt_image_decode import dwt_extract_image
from stegano.dwt_video_decode import decode_video_dwt

st.set_page_config(page_title="Receiver", layout="wide")
st.title("🔓 Receiver – Decode Steganography")

file_id = st.text_input("Enter File ID")
key = st.text_input("Enter Secret Key", type="password")

DOWNLOAD_URL = "http://127.0.0.1:8000/download/"

if st.button("⬇ Download & Decode"):
    if not file_id or not key:
        st.warning("Please enter File ID and Secret Key")
        st.stop()

    r = requests.get(DOWNLOAD_URL + file_id)

    if r.status_code != 200:
        st.error("File not found on server")
        st.stop()

    # Preserve original filename
    cd = r.headers.get("content-disposition")
    if cd and "filename=" in cd:
        filename = cd.split("filename=")[-1].strip('"')
    else:
        filename = "received_file"

    with open(filename, "wb") as f:
        f.write(r.content)

    # ---------------- DISPLAY DOWNLOADED MEDIA ----------------
    st.subheader("📂 Received Media")

    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        st.image(filename, caption="Received Stego Image", use_column_width=True)
        message = dwt_extract_image(filename, key)

    elif filename.lower().endswith((".mp4", ".avi")):
        st.video(filename)
        message = decode_video_dwt(filename, key)

    else:
        st.error("Unsupported file type")
        os.remove(filename)
        st.stop()

    st.subheader("🔐 Decoded Message")
    st.success(message)

    os.remove(filename)
