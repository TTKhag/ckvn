---
name: vn-journal
description: Ghi và tổng kết nhật ký giao dịch, tách theo túi core/satellite/reserve, tìm lỗi kỷ luật. Dùng khi người dùng ghi lệnh hoặc xin báo cáo tuần/tháng.
---

# vn-journal

Thêm: `python -m vn_invest journal add --file journal.csv --row '{"date":"2026-01-05","symbol":"XXX","bucket":"satellite","side":"BUY","qty":100,"price":15000,"fee":2250,"stop":13800,"thesis":"..."}'`.
Tổng kết: `journal summary --file journal.csv` (lãi/lỗ đã chốt và phí theo túi, giá vốn bình quân).
Đối chiếu kế hoạch và thực tế: có cắt lỗ đúng không, có vượt trần túi không. Nhắc người dùng không đưa số tài khoản/mật khẩu vào nhật ký.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
