import os
os.environ["DB_PATH"] = ":memory:"   # CSDL tạm, không đụng dữ liệu thật

import pytest
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def so_trong():
    main.db.execute("DELETE FROM dang_ky"); main.db.commit()


def lap_day(ma_phien, n):
    for i in range(n):
        client.post("/api/dang-ky",
                    json={"ma_sv": f"SV{i:03}", "ma_phien": ma_phien})


def dang_ky(ma_sv, ma_phien):
    return client.post("/api/dang-ky", json={"ma_sv": ma_sv, "ma_phien": ma_phien})


# Dòng 1: P01 trống, SV001 đăng ký P01 -> 201
def test_phien_trong_dang_ky_duoc():
    r = dang_ky("SV001", "P01")
    assert r.status_code == 201


# Dòng 2: P01 có 29, SV mới đăng ký P01 -> 201
def test_nguoi_thu_30_van_duoc():
    lap_day("P01", 29)
    r = dang_ky("SV_MOI", "P01")
    assert r.status_code == 201


# Dòng 3: P01 có 30, SV mới đăng ký P01 -> 409 HET_CHO
def test_nguoi_thu_31_bi_tu_choi():
    lap_day("P01", 30)
    r = dang_ky("SV_MOI", "P01")
    assert r.status_code == 409
    assert r.json()["detail"] == "HET_CHO"


# Dòng 4: P01 có 30 gồm SV000, SV000 đăng ký lại -> 409 DA_DANG_KY
def test_dang_ky_lai_khi_day_bao_da_dang_ky():
    lap_day("P01", 30)
    r = dang_ky("SV000", "P01")
    assert r.status_code == 409
    assert r.json()["detail"] == "DA_DANG_KY"


# Dòng 5: P01 có 30, SV001 đăng ký P02 -> 201 (đếm riêng từng phiên)
def test_phien_khac_khong_bi_anh_huong():
    lap_day("P01", 30)
    r = dang_ky("SV001", "P02")
    assert r.status_code == 201
