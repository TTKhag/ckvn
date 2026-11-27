---
name: vn-scanner
description: Quét cổ phiếu VN khung tuần/tháng theo thanh khoản, xu hướng, động lượng; trả ứng viên để nghiên cứu. Dùng khi người dùng muốn lọc/tìm cổ phiếu để xem xét.
---

# vn-scanner

Chạy `python -m vn_invest scan [MÃ ...]` (mặc định dùng watchlist trong `config/default.json`).
Đọc kết quả: score, reasons, adv_20d_vnd, trend_up, ret_12w/26w, rsi14_w, atr_pct.
Trình bày top ứng viên + lý do + rủi ro (RSI cao, ATR cao, thanh khoản). Lưu JSON bằng `--out scan.json` để xem trên web tool.
Dữ liệu: mặc định đọc CSV trong `data/<MÃ>.csv` (xem `data/README.md`); nếu thiếu file, báo người dùng thay vì đoán số liệu. Không dùng `--source vnstock` (đã ngừng/cần khóa API).

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
