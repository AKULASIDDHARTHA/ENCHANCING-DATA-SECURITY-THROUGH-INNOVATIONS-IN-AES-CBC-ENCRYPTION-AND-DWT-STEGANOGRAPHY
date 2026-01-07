from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
import os
import uuid

app = FastAPI(title="Steganography Server")

UPLOAD_DIR = "storage"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload/")
async def upload(file: UploadFile = File(...)):
    """Upload a stego file and get a unique file ID"""
    
    # Generate unique file ID
    file_id = str(uuid.uuid4())
    
    # Preserve original filename for extension
    original_filename = file.filename
    extension = os.path.splitext(original_filename)[1]
    
    # Save with pattern: {file_id}_{original_filename}
    filename = f"{file_id}_{original_filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Save file
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    
    print(f"✓ Uploaded: {filename} ({len(content)} bytes)")
    
    return {
        "file_id": file_id,
        "filename": original_filename,
        "size": len(content)
    }

@app.get("/download/{file_id}")
def download(file_id: str):
    """Download a file by its ID"""
    
    # Find file that starts with this file_id
    matching_files = [f for f in os.listdir(UPLOAD_DIR) if f.startswith(file_id)]
    
    if not matching_files:
        raise HTTPException(status_code=404, detail="File not found")
    
    # Get the first matching file
    filename = matching_files[0]
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    # Extract original filename (after the UUID and underscore)
    original_filename = filename.split('_', 1)[1] if '_' in filename else filename
    
    print(f"✓ Downloading: {filename} as {original_filename}")
    
    # Return file with correct filename
    return FileResponse(
        file_path,
        filename=original_filename,
        media_type="application/octet-stream"
    )

@app.get("/")
def root():
    """API health check"""
    return {
        "status": "running",
        "message": "Steganography Server API",
        "endpoints": {
            "upload": "POST /upload/",
            "download": "GET /download/{file_id}"
        }
    }

@app.get("/files/")
def list_files():
    """List all uploaded files (for debugging)"""
    files = os.listdir(UPLOAD_DIR)
    return {
        "total": len(files),
        "files": files
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)