# Dữ liệu giá (CSV)

Mỗi mã một file `data/<MÃ>.csv`, ví dụ `data/FPT.csv`, có cột:

```
date,open,high,low,close,volume
2026-11-20,98000,99500,97500,99000,1250000
```
(dữ liệu trên là ví dụ minh họa)

- Đơn vị giá: VND. Nếu giá trung vị < 1000, công cụ hiểu là nghìn đồng và tự nhân 1000.
- Nên dùng giá đã điều chỉnh cổ tức/chia tách nếu nguồn có; nếu không, backtest có thể lệch.
- Cần ≥ 40 tuần dữ liệu (≈ 200 phiên) cho quét; ≥ 60 tuần chung cho backtest.
- Chỉ dùng dữ liệu từ nguồn bạn có quyền sử dụng (kiểm tra điều khoản của nguồn: app công ty chứng khoán, sở giao dịch, hoặc nhà cung cấp dữ liệu).
- Sau này nếu bạn có tài khoản/API ở công ty chứng khoán hoặc nhà cung cấp, có thể thêm adapter mới trong `vn_invest/data.py` (hàm trả DataFrame cùng cột trên).
