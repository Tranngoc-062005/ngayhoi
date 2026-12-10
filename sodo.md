# Sơ đồ hệ thống — Cổng đăng ký Ngày hội việc làm

## 1. Kiến trúc

```mermaid
flowchart LR
    U[Sinh viên<br/>trình duyệt] --> FE["Giao diện React (Vite)<br/>http://localhost:5173<br/>frontend/src/App.jsx"]
    FE -- "fetch POST /api/dang-ky<br/>JSON {ma_sv, ma_phien}" --> BE["Máy chủ FastAPI<br/>http://localhost:8000<br/>backend/main.py"]
    BE -- "CORS: allow_origins = ['http://localhost:5173']" --> FE
    BE -- "INSERT INTO dang_ky" --> DB[("SQLite ngayhoi.db<br/>bảng dang_ky<br/>UNIQUE(ma_sv, ma_phien)")]
```

## 2. Luồng xử lý một lần đăng ký

```mermaid
sequenceDiagram
    participant SV as Sinh viên
    participant FE as App.jsx (5173)
    participant BE as main.py (8000)
    participant DB as ngayhoi.db

    SV->>FE: Nhập mã SV, chọn phiên, bấm "Đăng ký"
    FE->>BE: POST /api/dang-ky {ma_sv, ma_phien}
    alt Thiếu trường / sai kiểu (Pydantic, lớp DangKy)
        BE-->>FE: 422 Unprocessable Entity
        FE-->>SV: Trạng thái "Có lỗi xảy ra" (đỏ)
    else Dữ liệu hợp lệ
        BE->>DB: INSERT (ma_sv, ma_phien)
        alt Chưa có cặp (ma_sv, ma_phien)
            DB-->>BE: OK
            BE-->>FE: 201 Created {"ok": true}
            FE-->>SV: Trạng thái "Đăng ký thành công" (xanh)
        else Trùng — vi phạm UNIQUE
            DB-->>BE: IntegrityError
            BE-->>FE: 409 Conflict {"detail": "DA_DANG_KY"}
            FE-->>SV: Trạng thái "Bạn đã đăng ký phiên này" (vàng)
        end
    end
    Note over FE: Không gọi được máy chủ (tắt uvicorn / lỗi CORS)<br/>→ cũng hiện trạng thái "Có lỗi xảy ra"
```

## 3. Đối chiếu sơ đồ với mã

| Thành phần trong sơ đồ | Vị trí trong mã |
|---|---|
| Bảng `dang_ky`, `UNIQUE(ma_sv, ma_phien)` | `backend/main.py` → `init_db()` |
| Kiểm tra dữ liệu → 422 | `backend/main.py` → lớp `DangKy(BaseModel)` |
| 201 / 409 | `backend/main.py` → hàm `dang_ky()` (bắt `sqlite3.IntegrityError`) |
| CORS chỉ một địa chỉ | `backend/main.py` → `allow_origins=["http://localhost:5173"]` |
| Gọi API, 3 trạng thái | `frontend/src/App.jsx` → `handleSubmit()`, hằng `THONG_BAO` |
