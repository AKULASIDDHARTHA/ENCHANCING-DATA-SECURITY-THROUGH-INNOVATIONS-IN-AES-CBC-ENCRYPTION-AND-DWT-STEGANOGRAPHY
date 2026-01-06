from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
import os, uuid

app = FastAPI()
UPLOAD_DIR = "storage"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/upload/")
async def upload(file: UploadFile = File(...)):
    file_id = str(uuid.uuid4())
    path = os.path.join(UPLOAD_DIR, f"{file_id}_{file.filename}")

    with open(path, "wb") as f:
        f.write(await file.read())

    return {"file_id": file_id}

@app.get("/download/{file_id}")
def download(file_id: str):
    for f in os.listdir(UPLOAD_DIR):
        if f.startswith(file_id):
            return FileResponse(os.path.join(UPLOAD_DIR, f), filename=f)
    return {"error": "File not found"}
