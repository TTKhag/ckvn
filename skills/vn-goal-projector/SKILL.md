---
name: vn-goal-projector
description: Mô phỏng đạt mục tiêu dài hạn (mua xe...) với góp hằng tháng: 3 kịch bản, kịch bản sụt giảm, Monte Carlo, mức góp cần thiết. Dùng khi lập kế hoạch tích sản.
---

# vn-goal-projector

Chạy `python -m vn_invest project --capital 10000000 --monthly 2000000 --target 120000000 --years 4`.
Mục tiêu mặc định (120 triệu/4 năm) là GIẢ ĐỊNH; hỏi lại người dùng số thật.
Lợi suất danh mục = 20% lãi tiền gửi + 80% tài sản rủi ro; trừ lạm phát (giá trị thực). Luôn trình bày kịch bản sụt giảm 35% và xác suất Monte Carlo; mục tiêu < 3 năm phải cảnh báo không để vào cổ phiếu/ETF.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
