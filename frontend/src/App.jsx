import { useState } from "react";
import "./App.css";

const API_URL = "http://localhost:8000/api/dang-ky";

const PHIEN = [
  { ma: "P01", ten: "P01 · Phỏng vấn thử với doanh nghiệp (8:00)" },
  { ma: "P02", ten: "P02 · Hội thảo viết CV (9:30)" },
  { ma: "P03", ten: "P03 · Gặp gỡ nhà tuyển dụng CNTT (13:30)" },
];

// 3 trạng thái kết quả: thanh_cong (201), da_dang_ky (409), loi (422 / không gọi được máy chủ)
const THONG_BAO = {
  thanh_cong: { cls: "ok", tieu_de: "Đăng ký thành công", mo_ta: "Hẹn gặp bạn tại Ngày hội việc làm." },
  da_dang_ky: { cls: "warn", tieu_de: "Bạn đã đăng ký phiên này", mo_ta: "Mỗi sinh viên chỉ đăng ký một phiên một lần." },
  loi: { cls: "err", tieu_de: "Có lỗi xảy ra", mo_ta: "" },
};

export default function App() {
  const [maSv, setMaSv] = useState("");
  const [maPhien, setMaPhien] = useState("P01");
  const [dangGui, setDangGui] = useState(false);
  const [ketQua, setKetQua] = useState(null); // { loai, chiTiet }

  async function handleSubmit(e) {
    e.preventDefault();
    setDangGui(true);
    setKetQua(null);
    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ma_sv: maSv.trim(), ma_phien: maPhien }),
      });
      if (res.status === 201) setKetQua({ loai: "thanh_cong" });
      else if (res.status === 409) setKetQua({ loai: "da_dang_ky" });
      else if (res.status === 422) setKetQua({ loai: "loi", chiTiet: "Dữ liệu chưa hợp lệ, kiểm tra mã sinh viên và phiên." });
      else setKetQua({ loai: "loi", chiTiet: `Máy chủ trả mã ${res.status}.` });
    } catch {
      setKetQua({ loai: "loi", chiTiet: "Không kết nối được máy chủ (kiểm tra uvicorn và CORS)." });
    } finally {
      setDangGui(false);
    }
  }

  const tb = ketQua && THONG_BAO[ketQua.loai];

  return (
    <main className="wrap">
      <header>
        <p className="tag">VJU · BCSE</p>
        <h1>Đăng ký Ngày hội việc làm</h1>
        <p className="sub">Chọn một phiên và nhập mã sinh viên của bạn.</p>
      </header>

      <form onSubmit={handleSubmit} className="card">
        <label>
          Mã sinh viên
          <input
            value={maSv}
            onChange={(e) => setMaSv(e.target.value)}
            placeholder="VD: 22020001"
            required
          />
        </label>

        <label>
          Phiên tham gia
          <select value={maPhien} onChange={(e) => setMaPhien(e.target.value)}>
            {PHIEN.map((p) => (
              <option key={p.ma} value={p.ma}>{p.ten}</option>
            ))}
          </select>
        </label>

        <button type="submit" disabled={dangGui || !maSv.trim()}>
          {dangGui ? "Đang gửi…" : "Đăng ký"}
        </button>

        {tb && (
          <div className={`alert ${tb.cls}`} role="status">
            <strong>{tb.tieu_de}</strong>
            <span>{ketQua.chiTiet || tb.mo_ta}</span>
          </div>
        )}
      </form>
    </main>
  );
}
