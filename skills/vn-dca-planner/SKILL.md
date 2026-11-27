---
name: vn-dca-planner
description: Lập lịch góp tích sản hằng tháng: gom tiền tới khi đủ lô, ước tính phí và tổng phí lũy kế. Dùng khi người dùng muốn mua đều đặn.
---

# vn-dca-planner

Chạy `python -m vn_invest dca --months 12 --item MÃ:0.6:GIÁ:100 --item MÃ2:0.4:GIÁ`. Lô 100 cho ETF/cổ phiếu, lô 1 cho chứng chỉ quỹ mở.
20% mỗi lần góp vào quỹ dự phòng; phần còn lại gom theo tỷ trọng. Cảnh báo khi phí > 1% giá trị lệnh (nhập `min_fee_vnd` thực tế của VPS vào config).

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
