import os
import sys
import streamlit as st
import cv2
import requests
import time

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, PROJECT_ROOT)

# IMAGE PART – SAME – NOT CHANGED
from stegano.dwt_image_decode import dwt_extract_image

# VIDEO PART – UPDATED (LSB, no DWT)
from stegano.dwt_video_decode import dwt_extract_video

SERVER_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Receiver", layout="wide")
st.title("🔓 Receiver – Decode Steganography (LSB Video)")

st.markdown("### Enter credentials to download and decode")

file_id = st.text_input("📋 Enter File ID", placeholder="e.g., 1e49ba71-6e51-46e2-8161-a3c87a76626d")
key = st.text_input("🔑 Enter Secret Key", type="password", placeholder="Enter the secret key")

if st.button("📥 Download & Decode", type="primary"):
    if not file_id or not key:
        st.warning("⚠️ Please enter both File ID and Secret Key")
        st.stop()

    downloaded_file = None
    
    try:
        with st.spinner("Downloading file from server..."):
            r = requests.get(f"{SERVER_URL}/download/{file_id}", timeout=60)

        if r.status_code == 200:
            content_disposition = r.headers.get('content-disposition', '')
            
            if 'filename=' in content_disposition:
                filename = content_disposition.split('filename=')[-1].strip('"')
            else:
                content_type = r.headers.get('content-type', '')
                
                if 'image' in content_type:
                    filename = f"{file_id}.png"
                elif 'video' in content_type or 'mp4' in content_type:
                    filename = f"{file_id}.mp4"
                elif 'avi' in content_type:
                    filename = f"{file_id}.avi"
                else:
                    first_bytes = r.content[:12]
                    if first_bytes.startswith(b'\x89PNG'):
                        filename = f"{file_id}.png"
                    elif first_bytes[4:8] == b'ftyp':
                        filename = f"{file_id}.mp4"
                    elif first_bytes.startswith(b'RIFF'):
                        filename = f"{file_id}.avi"
                    else:
                        filename = f"{file_id}.mp4"
            
            timestamp = int(time.time())
            downloaded_file = f"downloaded_{timestamp}_{filename}"
            
            with open(downloaded_file, "wb") as f:
                f.write(r.content)
            
            file_size = os.path.getsize(downloaded_file)
            st.success(f"✅ File downloaded successfully ({file_size / 1024:.2f} KB)")
            st.info(f"📄 Filename: {filename}")

            st.subheader("📥 Received Media")

            file_ext = downloaded_file.lower().split('.')[-1]
            
            if file_ext in ['png', 'jpg', 'jpeg']:
                # ========== IMAGE DECODING ==========
                st.image(downloaded_file, caption="Received Stego Image", use_container_width=True)
                
                with st.spinner("Decoding message from image..."):
                    try:
                        import io
                        import contextlib
                        
                        debug_output = io.StringIO()
                        with contextlib.redirect_stdout(debug_output):
                            clean_key = key.strip()
                            message = dwt_extract_image(downloaded_file, clean_key)
                        
                        st.success("✅ Message decoded successfully!")
                        
                        st.subheader("📝 Decoded Message")
                        st.text_area(
                            "Message Content", 
                            value=message, 
                            height=150,
                            key="decoded_message_img"
                        )
                        
                        with st.expander("🔍 Decoding Details"):
                            st.code(debug_output.getvalue())
                        
                        st.download_button(
                            label="⬇️ Download Message as Text",
                            data=message,
                            file_name="decoded_message.txt",
                            mime="text/plain"
                        )
                            
                    except ValueError as e:
                        st.error(f"❌ Decoding failed: {str(e)}")
                        if "Invalid padding" in str(e) or "Encrypted data too short" in str(e):
                            st.warning("⚠️ Possible reasons:")
                            st.write("- Wrong secret key")
                            st.write("- Image was compressed/modified")
                            st.write("- File corruption during transfer")
                        elif "Checksum mismatch" in str(e):
                            st.warning("⚠️ The image has been modified or corrupted")
                        st.info("💡 Make sure you're using the EXACT same key used for encoding")
                        
                    except Exception as e:
                        st.error(f"❌ Decoding failed: {str(e)}")
                        with st.expander("Show error details"):
                            import traceback
                            st.code(traceback.format_exc())

            else:
                # ========== VIDEO DECODING (LSB) ==========
                cap = cv2.VideoCapture(downloaded_file)
                if cap.isOpened():
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    
                    st.info(f"📊 Video: {frame_count} frames @ {fps:.1f} FPS ({width}x{height})")
                    cap.release()
                    
                    st.video(downloaded_file)
                else:
                    cap.release()
                    st.error("⚠️ Cannot read video file. It may be corrupted.")
                    st.stop()
                
                with st.spinner("Decoding message from video with LSB... This may take a moment."):
                    try:
                        import io
                        import contextlib
                        
                        debug_output = io.StringIO()
                        with contextlib.redirect_stdout(debug_output):
                            clean_key = key.strip()
                            message = dwt_extract_video(downloaded_file, clean_key)
                        
                        st.success("✅ Message decoded successfully!")
                        
                        st.subheader("📝 Decoded Message")
                        st.text_area(
                            "Message Content", 
                            value=message, 
                            height=150,
                            key="decoded_message_vid"
                        )
                        
                        with st.expander("🔍 Decoding Details"):
                            st.code(debug_output.getvalue())
                        
                        st.download_button(
                            label="⬇️ Download Message as Text",
                            data=message,
                            file_name="decoded_message.txt",
                            mime="text/plain"
                        )
                            
                    except ValueError as e:
                        st.error(f"❌ Decoding failed: {str(e)}")
                        error_str = str(e)
                        
                        if "wrong password" in error_str.lower():
                            st.warning("⚠️ Most likely: Wrong secret key")
                        elif "not enough bits" in error_str.lower():
                            st.warning("⚠️ Video has been modified or corrupted")
                        elif "Invalid header" in error_str:
                            st.warning("⚠️ This might not be a stego video or it's corrupted")
                        else:
                            st.warning("⚠️ Possible reasons:")
                            st.write("- Wrong secret key")
                            st.write("- Video was re-encoded/compressed")
                            st.write("- File corruption during transfer")
                        
                        st.info("💡 Make sure you're using the EXACT same key used for encoding")
                        
                        with st.expander("Show full error"):
                            st.code(error_str)
                        
                    except Exception as e:
                        st.error(f"❌ Decoding failed: {str(e)}")
                        with st.expander("Show error details"):
                            import traceback
                            st.code(traceback.format_exc())

        elif r.status_code == 404:
            st.error("❌ File not found")
            st.info("💡 Please check the File ID and try again")
            st.write("The file might have been deleted or the ID is incorrect")
            
        else:
            st.error(f"❌ Download failed (Status: {r.status_code})")
            try:
                st.write(r.json())
            except:
                st.write(r.text)

    except requests.exceptions.ConnectionError:
        st.error("❌ Cannot connect to server")
        st.info("Make sure the server is running at http://127.0.0.1:8000")
        st.code("uvicorn main:app --reload", language="bash")
        
    except requests.exceptions.Timeout:
        st.error("❌ Download timed out. The server might be slow or the file is very large.")
        
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        with st.expander("Show error details"):
            import traceback
            st.code(traceback.format_exc())
    
    finally:
        if downloaded_file and os.path.exists(downloaded_file):
            try:
                time.sleep(0.1)
                os.remove(downloaded_file)
            except:
                pass