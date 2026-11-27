---
name: vn-etf-analyzer
description: So sánh và xếp hạng ETF VN theo xu hướng tuần, thanh khoản, biến động, sức mạnh tương đối. Dùng khi chọn/so sánh ETF.
---

# vn-etf-analyzer

Chạy `python -m vn_invest etf [MÃ ...]`. Danh sách mặc định nằm trong config và PHẢI được người dùng kiểm tra lại.
Premium/discount so với iNAV: người dùng nhập tay (không có nguồn miễn phí ổn định); cảnh báo khi premium > 1%.
Trình bày bảng so sánh (không xếp hạng 'nên mua'): xu hướng, vol_ann, max_dd_1y, thanh khoản, phí quỹ/tracking cần người dùng tự tra.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
