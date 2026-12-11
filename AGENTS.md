# AGENTS.md — quy tắc cho trợ lý AI trong kho ngayhoi

## Dự án
- Máy chủ FastAPI + SQLite trong `backend/` (`main.py`).
- Giao diện React (Vite) trong `frontend/`.
- Đặc tả nghiệp vụ: `spec.md` (30 chỗ / phiên).

## Lệnh
```
cd backend
python -m pytest -q
```

## Được sửa
- `backend/main.py`
- Tệp test **mới** trong `backend/tests/`

## Không được sửa
- `backend/tests/test_gioi_han.py` (test của người, là hợp đồng)
- `.github/` (CI)
- `frontend/`

## Cách làm
1. Viết test trước, chạy thấy đỏ đúng lý do.
2. Sửa mã cho đến khi **tất cả** test xanh rồi dừng — không làm thêm việc ngoài yêu cầu.
3. Mỗi PR một việc, dưới 200 dòng thay đổi.
4. Không đổi `SUC_CHUA`, không đổi tên trường `ma_sv`, `ma_phien`, không đổi mã lỗi `DA_DANG_KY`, `HET_CHO`.
5. Mọi câu SQL đi qua hàm `chay()`; không nối chuỗi vào SQL.
