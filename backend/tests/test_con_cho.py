import os
os.environ["DB_PATH"] = ":memory:"   # CSDL tạm, không đụng dữ liệu thật

import pytest
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def so_trong():
    main.db.execute("DELETE FROM dang_ky"); main.db.commit()


def dang_ky(ma_sv, ma_phien):
    return client.post("/api/dang-ky", json={"ma_sv": ma_sv, "ma_phien": ma_phien})


def con_cho(ma_phien):
    return client.get("/api/con-cho", params={"ma_phien": ma_phien})


def test_phien_trong_con_30_cho():
    r = con_cho("P01")
    assert r.status_code == 200
    assert r.json() == {"con_cho": 30}


def test_moi_luot_dang_ky_tru_mot_cho():
    dang_ky("SV001", "P01")
    dang_ky("SV002", "P01")
    assert con_cho("P01").json() == {"con_cho": 28}


def test_phien_day_con_0_cho():
    for i in range(30):
        dang_ky(f"SV{i:03}", "P01")
    assert con_cho("P01").json() == {"con_cho": 0}


def test_dem_rieng_tung_phien():
    dang_ky("SV001", "P01")
    assert con_cho("P02").json() == {"con_cho": 30}


def test_thieu_ma_phien_tra_422():
    r = client.get("/api/con-cho")
    assert r.status_code == 422
