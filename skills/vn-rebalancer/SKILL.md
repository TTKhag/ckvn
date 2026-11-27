---
name: vn-rebalancer
description: Kiểm tra lệch tỷ trọng so với mục tiêu và đề xuất dùng dòng tiền mới để cân bằng. Dùng khi rà soát danh mục định kỳ (quý/năm).
---

# vn-rebalancer

Chạy `python -m vn_invest rebalance --holdings '{"reserve_cash":..., "core_etf":...}' --new-cash 2000000`.
Ngưỡng: lệch > 5 điểm % (quỹ dự phòng > 3 điểm %). Ưu tiên dòng tiền mới; chỉ cân nhắc bán khi lệch kéo dài và đã tính thuế 0,1% + phí.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
