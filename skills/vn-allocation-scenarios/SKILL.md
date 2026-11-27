---
name: vn-allocation-scenarios
description: Tạo 3 kịch bản phân bổ minh họa (thận trọng/cân bằng/tăng trưởng) theo vốn, với dự phòng 20% cố định. Dùng khi người dùng hỏi nên chia vốn thế nào.
---

# vn-allocation-scenarios

Chạy `python -m vn_invest allocate --price MÃ=GIÁ`. Mặc định kênh chỉ VPS (ETF + cổ phiếu); thêm `--include-funds` nếu dùng quỹ mở.
Chỉ trả loại tài sản và tỷ trọng, KHÔNG chọn mã cụ thể. Nêu ràng buộc lô 100: với vốn nhỏ, 1 lô ETF có thể chiếm phần lớn một túi.
Đây là mô hình minh họa, không phải tư vấn cá nhân hóa; vốn lớn hoặc mục tiêu quan trọng nên hỏi tư vấn viên có chứng chỉ.

## Quy tắc bắt buộc (mọi skill)
- Không đặt lệnh, không đăng nhập tài khoản chứng khoán, không nhận mật khẩu/API key. Người dùng tự đặt lệnh trên VPS.
- Không dùng margin/đòn bẩy: chỉ vốn tự có (`use_margin` luôn là false).
- Quỹ dự phòng 20% tổng vốn cố định; không tự động giải ngân (xem skill `vn-reserve-gate`).
- Không nói "nên mua mã X"; chỉ trình bày ứng viên/kịch bản kèm lý do và rủi ro. Nhắc: Claude không phải tư vấn viên được cấp phép.
- Luôn kèm dòng: "Mô phỏng/thông tin tham khảo dựa trên giả định, không phải khuyến nghị đầu tư cá nhân hay cam kết lợi nhuận."
- Trả lời người dùng bằng tiếng Việt. Dữ liệu mẫu phải ghi rõ là dữ liệu mẫu.
- Chạy lệnh trong thư mục dự án: `python -m vn_invest ...` (thêm `--source sample` để thử khi chưa có dữ liệu thật).
