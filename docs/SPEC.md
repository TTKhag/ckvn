# Đặc tả: VN Invest Kit (ngắn hạn tuần/tháng + tích sản dài hạn)

Phiên bản 0.1 · Dữ liệu trong tài liệu là dữ liệu mẫu/giả định.

## 1. Mục tiêu & phạm vi
Bộ công cụ tích hợp Claude (skill + script Python) và web tool (GitHub Pages) giúp một nhà đầu tư cá nhân vốn nhỏ trên thị trường VN (cổ phiếu và ETF) lọc ý tưởng, lập kế hoạch có kỷ luật, mô phỏng mục tiêu dài hạn và kiểm tra rủi ro.
**Ngoài phạm vi:** đặt lệnh, đăng nhập tài khoản chứng khoán, margin/đòn bẩy, bán khống, phái sinh, lời khuyên đầu tư cá nhân hóa.

## 2. Actors
Nhà đầu tư (Khang) · Claude (trợ lý phân tích) · Nguồn dữ liệu miễn phí (vnstock/CSV) · Công ty chứng khoán VPS (chỉ người dùng thao tác).

## 3. Giả định đã chốt (A) và giả định tự đặt (AS)
| ID | Nội dung |
|---|---|
| A-01 | Vốn 10 triệu (có thể 5–10 triệu), góp ~2 triệu/tháng |
| A-02 | Mục tiêu mua xe; khung thời gian tuần/tháng |
| A-03 | Không margin; chỉ vốn tự có (khóa cứng `use_margin=false`) |
| A-04 | Quỹ dự phòng 20% cố định; không tự giải ngân; chỉ đề xuất khi có luận điểm + đánh giá rủi ro |
| A-05 | Kênh VPS cho cả cổ phiếu và ETF; ưu tiên dữ liệu miễn phí; chưa có API. **Đã đánh giá vnstock (xem mục 10): chưa dùng được làm nguồn miễn phí, mặc định dùng CSV** |
| A-06 | Lấy tham số rủi ro theo thông lệ nhà đầu tư |
| AS-01 | Mục tiêu 120 triệu / 4 năm (người dùng chưa nêu số: **cần xác nhận**) |
| AS-02 | Phí môi giới 0,15%/chiều, thuế bán 0,1%, trượt giá 0,2%/chiều, phí tối thiểu 0 (**kiểm tra biểu phí VPS**) |
| AS-03 | Lợi suất rủi ro thấp/cơ sở/cao 5/9/13%; biến động 22%; lãi tiền gửi 4,5%; lạm phát 3,5% (minh họa) |
| AS-04 | Danh sách ETF mặc định cần kiểm tra lại mã và phí quỹ |

## 4. Quy tắc nghiệp vụ (BR)
- BR-01 Biên độ ngày HOSE ±7%, HNX ±10%, UPCoM ±15% (kiểm tra khi lập lệnh có giá tham chiếu).
- BR-02 Hàng về T+2, retail không bán khống, nên chỉ có swing theo tuần/tháng.
- BR-03 Chi phí: phí môi giới + thuế bán 0,1% + trượt giá luôn được trừ trong backtest/sizing.
- BR-04 Thanh khoản tối thiểu: GTGD trung bình 20 phiên ≥ 5 tỷ (cấu hình).
- BR-07 Rủi ro mỗi lệnh 2% tổng vốn (thông lệ 1–2%, chọn mức trên do vốn nhỏ và lô 100); cắt lỗ mặc định 8%; R:R sau chi phí ≥ 2; dừng mở lệnh khi túi vệ tinh giảm 15% từ đỉnh.
- BR-08 Quỹ dự phòng ≥ 3–6 tháng chi tiêu trước khi tăng vốn đầu tư rủi ro (người dùng tự đánh giá).
- BR-09 Túi vệ tinh ≤ 20% tổng vốn.
- BR-10 Tiền cần dùng < 3 năm không để vào cổ phiếu/ETF (cảnh báo).
- BR-11 Luôn hiển thị kịch bản thấp/cơ sở/cao và kịch bản sụt giảm; giá trị thực trừ lạm phát.
- BR-13 Quỹ dự phòng: trần giải ngân 25% mỗi lần; lỗ tại điểm dừng ≤ 1% tổng tài sản; quỹ còn ≥ 10% tổng tài sản; phải có kế hoạch bù; cần người dùng xác nhận.
- BR-14 Cân bằng bằng dòng tiền mới trước; ngưỡng lệch 5 điểm % (quỹ dự phòng 3).

## 5. Yêu cầu chức năng (FR)
| ID | Mô tả | Mã nguồn |
|---|---|---|
| FR-01 | Quét cổ phiếu khung tuần, chấm điểm kèm lý do | `scanner.py` |
| FR-02 | Phân tích ETF, xếp hạng xu hướng, cờ premium/dưới MA30 | `etf.py` |
| FR-03 | Lập kế hoạch lệnh: khối lượng theo rủi ro + vốn tự có + lô 100; từ chối khi vi phạm | `planner.py` |
| FR-04 | Backtest top-N tuần có chi phí, không margin, so với giữ đều | `backtest.py` |
| FR-05 | Mô phỏng mục tiêu: 3 kịch bản, sụt giảm, Monte Carlo, mức góp cần thiết | `projector.py` |
| FR-06 | Kịch bản phân bổ minh họa theo vốn, dự phòng 20% cố định | `allocation.py` |
| FR-07 | Lịch tích sản gom lô, ước tính phí | `dca.py` |
| FR-08 | Kiểm tra lệch tỷ trọng và chia dòng tiền mới | `rebalance.py` |
| FR-09 | Cổng giải ngân quỹ dự phòng | `reserve.py` |
| FR-10 | Nhật ký theo túi, tổng kết lãi/lỗ và phí | `journal.py` |
| FR-11 | Bản tin tuần | `brief.py` |
| FR-12 | Web tool: nhập thông số, xem kịch bản, kiểm tra lệnh/hồ sơ, tải JSON kết quả quét | `web/` |

## 6. Yêu cầu phi chức năng
- NFR-01 Không lưu/nhập mật khẩu, API key, số tài khoản. Web tool xử lý hoàn toàn trong trình duyệt.
- NFR-02 Mọi đầu ra có dòng miễn trừ trách nhiệm.
- NFR-03 Dữ liệu tính toán Python và JS phải khớp (đã kiểm tra trên các kịch bản xác định).
- NFR-04 Nguồn dữ liệu có thể đổi/ngừng: lõi chỉ phụ thuộc định dạng CSV chuẩn; công cụ báo lỗi rõ ràng khi thiếu file.

## 7. Luồng tổng quát
```mermaid
flowchart LR
  D[vnstock/CSV] --> S[scanner/etf]
  S --> P[planner] --> U[Người dùng tự đặt lệnh trên VPS]
  U --> J[journal]
  C[Thông số] --> G[projector/allocation/dca] --> W[Web tool]
  R[reserve-gate] -. không tự động .-> U
```

## 8. Phát hiện quan trọng với vốn 10 triệu
1. **Lô 100 cổ phiếu/ETF** khiến một lệnh 15.000đ đã tốn ~1,5 triệu; túi vệ tinh 20% (2 triệu) chỉ đủ khoảng 1 vị thế. Rủi ro 1% (100 nghìn) không đủ cho 1 lô với cắt lỗ 8%, nên mặc định dùng 2%.
2. **Mục tiêu 120 triệu/4 năm** chỉ đạt ~53% xác suất theo Monte Carlo giả định, kịch bản sụt giảm 35% ở năm 2 làm hụt mục tiêu. Mức góp cần thiết ở kịch bản cơ sở ≈ 1,9 triệu/tháng; kịch bản thấp ≈ 2,04 triệu/tháng (dùng 2 triệu/tháng là sát ngưỡng).
3. Phí cố định/lệnh (nếu VPS có phí tối thiểu) có thể làm phí tích sản vượt 1% giá trị lệnh; hãy nhập phí tối thiểu thật vào cấu hình.
4. Phần chia nhỏ theo tháng của ETF giá ~30.000đ cần gom nhiều tháng mới đủ 1 lô; chứng chỉ quỹ mở (lô 1) phù hợp hơn cho phần tích sản đều.

## 9. Câu hỏi mở
1. Số tiền mục tiêu mua xe và thời hạn thực tế?
2. Biểu phí VPS thực tế (phí %, phí tối thiểu)?
3. Có muốn thêm kênh quỹ mở ngoài VPS cho phần tích sản không?
4. Mức sụt giảm thực tế bạn chịu được (hiện dùng tham chiếu 15/25/35% theo hồ sơ)?
5. Bạn lấy dữ liệu giá (CSV) từ đâu? Khi có tài khoản/API ở công ty chứng khoán, có thể thêm adapter.

## 10. Đánh giá gói vnstock đã nhận (27/11/2026)
- Nội dung gói: chỉ README, giấy phép và hình ảnh; **không có mã nguồn** thư viện (kho lưu trữ lịch sử).
- Các bản trước thế hệ 6 ngừng hoạt động từ 10/11/2026. Thế hệ 6 dùng nhân Rust + khóa API do chính nguồn dữ liệu cấp cho người dùng; riêng lớp kết nối `vnstock-oapi` miễn phí cho cá nhân/nghiên cứu, còn thư viện chuẩn hóa `vnstock` và các gói mở rộng cần gói sử dụng.
- Kết luận: **không tích hợp**, vì (1) bạn chưa có tài khoản nguồn để lấy khóa, (2) phần chuẩn hóa cần gói trả phí, (3) tài liệu công khai tôi đọc được không nêu cú pháp/điều khoản chi tiết nên không thể viết adapter đúng. Adapter vnstock cũ trong `data.py` đã hạ xuống tùy chọn, chưa kiểm thử.
- Điều có giá trị rút ra: chuẩn hóa một lược đồ cột + đơn vị + múi giờ, ghi nguồn gốc dữ liệu cùng kết quả, báo lỗi rõ thay vì trả bảng rỗng. Lõi hiện đã làm phần đầu; chưa ghi nguồn gốc dữ liệu vào đầu ra.
- Khi nào nên xem lại: khi bạn có tài khoản/API ở VPS hoặc công ty chứng khoán, hoặc quyết định mua gói; lúc đó thêm adapter dựa trên tài liệu `vnstocks.com/docs/vnstock/v6`.
