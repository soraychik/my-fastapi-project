import os
import secrets
import sqlite3
import string

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

# База лежит в папке data рядом с main.py (в контейнере это /app/data)
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")

app = FastAPI(title="Short URL Service")

ALPHABET = string.ascii_letters + string.digits


class UrlIn(BaseModel):
    url: str


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS links (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL
        )"""
    )
    conn.commit()
    conn.close()


init_db()  # таблица создаётся при запуске, если её нет


def generate_short_id(conn):
    # генерируем случайный id из 6 символов, пока не найдём свободный
    while True:
        short_id = "".join(secrets.choice(ALPHABET) for _ in range(6))
        exists = conn.execute(
            "SELECT 1 FROM links WHERE short_id = ?", (short_id,)
        ).fetchone()
        if not exists:
            return short_id


@app.post("/shorten", status_code=201)
def shorten(data: UrlIn, request: Request):
    if not data.url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL must start with http:// or https://")
    conn = get_conn()
    short_id = generate_short_id(conn)
    conn.execute(
        "INSERT INTO links (short_id, full_url) VALUES (?, ?)",
        (short_id, data.url),
    )
    conn.commit()
    conn.close()
    return {
        "short_id": short_id,
        "short_url": f"{request.base_url}{short_id}",
    }


@app.get("/stats/{short_id}")
def stats(short_id: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM links WHERE short_id = ?", (short_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return {"short_id": row["short_id"], "full_url": row["full_url"]}


@app.get("/{short_id}")
def redirect(short_id: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT full_url FROM links WHERE short_id = ?", (short_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return RedirectResponse(url=row["full_url"])