---
name: vn-daily-brief
description: Bản tin tuần/ngày về ứng viên cổ phiếu, xếp hạng ETF, trạng thái quỹ dự phòng. Dùng khi người dùng xin bản tin hoặc đặt lịch chạy định kỳ.
---

# vn-daily-brief

Chạy `python -m vn_invest brief` (markdown). Có thể đặt thành tác vụ định kỳ (cuối tuần).
Bản tin có: ứng viên (kèm lý do), top ETF, mã lỗi dữ liệu, nhắc quy tắc (dự phòng 20%, không margin). Không thêm nhận định 'mua/bán ngay'.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
