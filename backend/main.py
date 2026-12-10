"""Cổng đăng ký Ngày hội việc làm — máy chủ FastAPI (CSE3051).

Chạy:  uvicorn main:app --reload
Thử:   http://localhost:8000/docs
"""
import os
import sqlite3
import threading

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Cổng đăng ký Ngày hội việc làm")

# Chỉ cho phép đúng một địa chỉ giao diện (không dùng "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

# DB_PATH cho phép test dùng CSDL tạm (":memory:")
db = sqlite3.connect(
    os.getenv("DB_PATH", "ngayhoi.db"),
    check_same_thread=False,
    isolation_level=None,  # tự commit sau mỗi câu lệnh
)
khoa = threading.Lock()  # mỗi lúc chỉ một luồng dùng kết nối db


def chay(sql, params=()):
    """Chạy MỘT câu lệnh SQL an toàn giữa nhiều luồng; trả (các dòng, rowcount)."""
    with khoa:
        cur = db.execute(sql, params)
        return cur.fetchall(), cur.rowcount


chay(
    """
    CREATE TABLE IF NOT EXISTS dang_ky (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        ma_sv    TEXT NOT NULL,
        ma_phien TEXT NOT NULL,
        UNIQUE (ma_sv, ma_phien)
    )
    """
)


class DangKy(BaseModel):
    ma_sv: str = Field(..., min_length=1, examples=["22020001"])
    ma_phien: str = Field(..., min_length=1, examples=["P01"])


@app.post("/api/dang-ky", status_code=201)
def dang_ky(dk: DangKy):
    try:
        chay(
            "INSERT INTO dang_ky (ma_sv, ma_phien) VALUES (?, ?)",
            (dk.ma_sv, dk.ma_phien),
        )
    except sqlite3.IntegrityError:
        # Ràng buộc UNIQUE (ma_sv, ma_phien) bị vi phạm
        raise HTTPException(status_code=409, detail="DA_DANG_KY")
    return {"ok": True}
