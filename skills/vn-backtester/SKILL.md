---
name: vn-backtester
description: Backtest chiến lược xu hướng tuần/xoay vòng top-N có phí, thuế, trượt giá, không margin. Dùng khi cần kiểm chứng ý tưởng trước khi dùng tiền thật.
---

# vn-backtester

Chạy `python -m vn_invest backtest [MÃ ...] --top-n 2`.
Báo cáo: lợi nhuận, CAGR, max drawdown, win rate, profit factor, phí+thuế đã trả, so với giữ đều các mã.
Luôn nêu cảnh báo overfit, survivorship bias, dữ liệu miễn phí có thể thiếu điều chỉnh cổ tức/chia tách. Không kết luận 'chiến lược chắc thắng'.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
