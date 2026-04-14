from fastapi import FastAPI, UploadFile, File, HTTPException, Response, Request
from fastapi.responses import FileResponse, JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from uuid import uuid4
import os
import shutil
import imghdr
from datetime import datetime
from pathlib import Path

from .config import IMAGES_DIR, STATIC_DIR, TEMPLATES_DIR, MAX_UPLOAD_MB, ALLOWED_EXT
from .models import ProcessRequest


# ______________________________________________________________________________________________________________________
# APP SETUP ------------------------------------------------------------------------------------------------------------
app = FastAPI(title="Digital Image Processing API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change in prod
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

def secure_ext(filename: str):
    ext = os.path.splitext(filename)[1].lower()
    return ext if ext in ALLOWED_EXT else None

def get_session_dir(session_id: str):
    """Get or create session directory"""
    session_dir = os.path.join(IMAGES_DIR, session_id)
    os.makedirs(session_dir, exist_ok=True)
    return session_dir


def get_original_image_path(session_id: str):
    """Get path to original uploaded image"""
    session_dir = get_session_dir(session_id)
    return os.path.join(session_dir, "original.png")


# ______________________________________________________________________________________________________________________
# PAGE HANDLING --------------------------------------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/docs", response_class=HTMLResponse)
def docs_page(request: Request):
    return templates.TemplateResponse("docs.html", {"request": request})


# UPLOAD ---------------------------------------------------------------------------------------------------------------
@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    filename = file.filename
    ext = secure_ext(filename)
    if ext is None:
        raise HTTPException(400, "Unsupported file type")
    
    contents = await file.read()
    size_mb = len(contents) / (1024 * 1024)

    if size_mb > MAX_UPLOAD_MB:
        raise HTTPException(413, "File too large.")
    
    # Create session ID with timestamp
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    session_dir = get_session_dir(session_id)
    
    # Save as original.png
    original_path = get_original_image_path(session_id)
    
    with open(original_path, "wb") as f:
        f.write(contents)

    # Verify it's a valid image
    detected = imghdr.what(original_path)
    if detected is None:
        os.remove(original_path)
        raise HTTPException(400, "Uploaded file is not a valid image")

    return {"session_id": session_id, "filename": filename}


# GET IMAGES -----------------------------------------------------------------------------------------------------------
@app.get("/image/{session_id}/{step}")
def get_image(session_id: str, step: int):
    session_dir = get_session_dir(session_id)
    if step == 0:
        image_path = get_original_image_path(session_id)
    else:
        image_path = os.path.join(session_dir, f"step_{step}.png")
    
    if not os.path.exists(image_path):
        raise HTTPException(404, "Image not found.")
    
    return FileResponse(image_path, media_type="image/png")


# PROCESS IMAGES -------------------------------------------------------------------------------------------------------
@app.post("/process")
def process_image(req: ProcessRequest):
    original_path = get_original_image_path(req.session_id)
    
    if not os.path.exists(original_path):
        raise HTTPException(404, "Session not found.")
    
    # convert ops to list[dict]
    ops = [op.dict() for op in req.ops] if req.ops else []
    
    session_dir = get_session_dir(req.session_id)
    
    # Generate output filename based on operation count
    step_num = len(ops)
    if step_num == 0:
        return FileResponse(original_path, media_type="image/png")
    else:
        out_path = os.path.join(session_dir, f"step_{step_num}.png")
    
    # Process the image with error handling
    from .image_utils import apply_operations
    try:
        apply_operations(original_path, out_path, ops)
    except ValueError as ve:
        # validation / operation error -> client should be informed with 400
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        # unexpected server error -> 500
        raise HTTPException(status_code=500, detail="Image processing failed")
    
    return FileResponse(out_path, media_type="image/png")


# DOWNLOAD IMAGES ------------------------------------------------------------------------------------------------------
@app.get("/download/{session_id}/{step}")
def download_image(session_id: str, step: int):
    session_dir = get_session_dir(session_id)
    if step == 0:
        image_path = get_original_image_path(session_id)
        filename = "original.png"
    else:
        image_path = os.path.join(session_dir, f"step_{step}.png")
        filename = f"processed_step_{step}.png"
    
    if not os.path.exists(image_path):
        raise HTTPException(404, "Image not found.")
    
    return FileResponse(image_path, media_type="application/octet-stream", filename=filename)