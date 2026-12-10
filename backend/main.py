"""Cổng đăng ký Ngày hội việc làm — máy chủ FastAPI (CSE3051 · Buổi 3).

Chạy:  uvicorn main:app --reload
Thử:   http://localhost:8000/docs
"""
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = Path(__file__).with_name("ngayhoi.db")

app = FastAPI(title="Cổng đăng ký Ngày hội việc làm")

# Chỉ cho phép đúng một địa chỉ giao diện (không dùng "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)


def get_conn() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS dang_ky (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                ma_sv    TEXT NOT NULL,
                ma_phien TEXT NOT NULL,
                UNIQUE (ma_sv, ma_phien)
            )
            """
        )


init_db()


class DangKy(BaseModel):
    ma_sv: str = Field(..., min_length=1, examples=["22020001"])
    ma_phien: str = Field(..., min_length=1, examples=["P01"])


@app.post("/api/dang-ky", status_code=201)
def dang_ky(dk: DangKy):
    try:
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO dang_ky (ma_sv, ma_phien) VALUES (?, ?)",
                (dk.ma_sv, dk.ma_phien),
            )
    except sqlite3.IntegrityError:
        # Ràng buộc UNIQUE (ma_sv, ma_phien) bị vi phạm
        raise HTTPException(status_code=409, detail="DA_DANG_KY")
    return {"ok": True}
