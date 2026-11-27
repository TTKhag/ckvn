---
name: vn-trade-planner
description: Lập kế hoạch lệnh cho túi giao dịch ngắn hạn: khối lượng theo rủi ro, vốn tự có, lô 100, phí/thuế, R:R. Dùng khi người dùng có ý tưởng giao dịch cần kiểm tra kỷ luật.
---

# vn-trade-planner

Chạy `python -m vn_invest plan --equity 10000000 --satellite-cash 2000000 --entry GIÁ --stop GIÁ --target GIÁ`.
Quy tắc: rủi ro/lệnh 2% tổng vốn (vốn nhỏ), trần túi vệ tinh 20%, dừng giao dịch khi túi giảm 15% từ đỉnh, R:R sau chi phí ≥ 2, kiểm tra biên độ ngày.
Nếu không đủ 1 lô thì nói thẳng và gợi ý bỏ qua hoặc dùng công cụ có lô nhỏ (quỹ mở). Không điều chỉnh tham số để 'cho qua'.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
