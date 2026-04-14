import sqlite3
from datetime import datetime
from typing import Optional
from .config import DB_PATH

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS Images (
        id TEXT PRIMARY KEY,
        filename TEXT,
        original_path TEXT,
        uploaded_at TEXT    
    )
    """)

    conn.commit()
    conn.close()


def add_image(id: str, filename: str, path: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("INSERT INTO images (id, filename, original_path, uploaded_at) VALUES (?, ?, ?, ?)",
                (id, filename, path, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()


def get_image_path(id: str) -> Optional[str]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, filename, uploaded_at FROM Images ORDER BY uploaded_at DESC")
    rows = cur.fetchall
    conn.close()
    return [{"id": r[0], "filename": r[1], "uploaded_at": r[2]} for r in rows]


def list_images():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id, filename, uploaded_at FROM images ORDER BY uploaded_at DESC")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "filename": r[1], "uploaded_at": r[2]} for r in rows]