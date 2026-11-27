---
name: vn-reserve-gate
description: Đánh giá hồ sơ xin giải ngân quỹ dự phòng 20%: bắt buộc luận điểm, rủi ro, kế hoạch bù. Không bao giờ tự giải ngân.
---

# vn-reserve-gate

Chạy `python -m vn_invest reserve --equity T --reserve R --proposal '{...}'` với các trường: thesis (≥ 60 ký tự), catalyst, invalidation, entry, stop, amount_vnd, replenish_months, target (tùy chọn).
Trần 25% quỹ dự phòng mỗi lần, lỗ tại điểm dừng ≤ 1% tổng tài sản, quỹ sau giải ngân ≥ 10% tổng tài sản.
Kết quả 'đủ điều kiện' chỉ nghĩa là hồ sơ đạt kiểm tra; người dùng phải tự xác nhận rõ ràng. Nếu không có luận điểm rõ, trả lời giữ nguyên quỹ.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
