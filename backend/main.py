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

SUC_CHUA = 30  # số chỗ tối đa mỗi phiên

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
    # Đã đăng ký phiên này rồi -> báo DA_DANG_KY (kể cả khi phiên đã đầy)
    da_co, _ = chay(
        "SELECT 1 FROM dang_ky WHERE ma_sv = ? AND ma_phien = ?",
        (dk.ma_sv, dk.ma_phien),
    )
    if da_co:
        raise HTTPException(status_code=409, detail="DA_DANG_KY")

    # Đếm và ghi trong MỘT câu lệnh: chỉ chèn khi phiên còn dưới SUC_CHUA
    try:
        _, so_dong_moi = chay(
            """
            INSERT INTO dang_ky (ma_sv, ma_phien)
            SELECT ?, ?
            WHERE (SELECT COUNT(*) FROM dang_ky WHERE ma_phien = ?) < ?
            """,
            (dk.ma_sv, dk.ma_phien, dk.ma_phien, SUC_CHUA),
        )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="DA_DANG_KY")
    if so_dong_moi == 0:
        raise HTTPException(status_code=409, detail="HET_CHO")
    return {"ok": True}


@app.get("/api/con-cho")
def con_cho(ma_phien: str):
    """Số chỗ còn trống của một phiên (không âm)."""
    dong, _ = chay(
        "SELECT COUNT(*) FROM dang_ky WHERE ma_phien = ?", (ma_phien,)
    )
    return {"con_cho": max(SUC_CHUA - dong[0][0], 0)}
