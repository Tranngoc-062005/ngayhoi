# B3 — Cổng đăng ký Ngày hội việc làm

```
B3_MaSV/
├── backend/main.py          # FastAPI + SQLite, UNIQUE(ma_sv, ma_phien), CORS 1 địa chỉ
├── backend/requirements.txt
├── frontend/                # Vite + React, giao diện 3 trạng thái (src/App.jsx)
├── anh/                     # Ảnh /docs (lần 1 = 201, lần 2 = 409) + 3 trạng thái giao diện
├── sodo.md                  # Sơ đồ kiến trúc + luồng, khớp mã
└── .clinerules              # Giới hạn vùng agent được sửa
```

## Chạy máy chủ (cửa sổ dòng lệnh 1)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Mở http://localhost:8000/docs → POST /api/dang-ky → Try it out → Execute hai lần cùng dữ liệu:
lần 1 trả **201**, lần 2 trả **409**.

## Chạy giao diện (cửa sổ dòng lệnh 2)

```bash
cd frontend
npm install
npm run dev
```

Mở http://localhost:5173.

| Trạng thái | Khi nào |
|---|---|
| Đăng ký thành công (xanh) | máy chủ trả 201 |
| Bạn đã đăng ký phiên này (vàng) | máy chủ trả 409 |
| Có lỗi xảy ra (đỏ) | 422, mã khác, hoặc không gọi được máy chủ |

Nếu lần 2 vẫn trả 201: xóa `backend/ngayhoi.db` rồi chạy lại.
