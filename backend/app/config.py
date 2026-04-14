import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Data Directories
DATA_DIR = os.path.join(BASE_DIR, "data")
IMAGES_DIR = os.path.join(DATA_DIR, "images")

#CACHE_DIR = os.path.abspath(os.path.join(DATA_DIR, "cache"))
#DB_PATH = os.path.abspath(os.path.join(BASE_DIR, "db.sqlite"))

# Frontend Directories
STATIC_DIR = os.path.join(BASE_DIR, "frontend", "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "frontend", "templates")

# Config
MAX_UPLOAD_MB = 20
ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}

# Ensure dirs exist
os.makedirs(IMAGES_DIR, exist_ok=True)
#os.makedirs(CACHE_DIR, exist_ok=True)