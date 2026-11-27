# VN Invest Kit

Bộ công cụ hỗ trợ **tích sản dài hạn** và **giao dịch tuần/tháng** có kỷ luật cho cổ phiếu và ETF Việt Nam. Gồm lõi Python, 11 skill cho Claude và web tool GitHub Pages.
**Không đặt lệnh · không margin · quỹ dự phòng 20% cố định · không phải tư vấn đầu tư.**

## Cấu trúc
- `vn_invest/` lõi Python · `config/default.json` tham số (mục `ASSUMPTION` cần bạn kiểm tra)
- `skills/*/SKILL.md` 11 skill cho Claude · `web/` giao diện (HTML/JS thuần) · `docs/SPEC.md` đặc tả
- `tests/` kiểm thử · `data/` dữ liệu CSV/cache

## Cài đặt
```bash
pip install pandas numpy            # bắt buộc
python -m unittest tests.test_core  # kiểm thử
```
Thử nhanh với dữ liệu MẪU (giả lập, không phải thị trường thật):
```bash
python -m vn_invest --source sample project
python -m vn_invest --source sample --out scan.json scan AAA BBB CCC
python -m vn_invest allocate --price MÃ=30000
python -m vn_invest dca --months 12 --item MÃ:0.6:30000:100 --item MÃ2:0.4:25000
```
Dữ liệu thật: đặt `data/<MÃ>.csv` (cột date,open,high,low,close,volume; xem `data/README.md`) rồi chạy `python -m vn_invest scan FPT VCB` (nguồn mặc định là CSV).
> Về `vnstock`: các bản trước thế hệ 6 đã ngừng hoạt động từ 10/11/2026; thế hệ 6 cần khóa API của nguồn dữ liệu (ví dụ tài khoản công ty chứng khoán) và thư viện chuẩn hóa cần gói sử dụng. Vì vậy `--source vnstock` chỉ là adapter cũ, chưa kiểm thử và có thể không chạy; không khuyến nghị dùng.

## Dùng với Claude
Chép từng thư mục trong `skills/` vào nơi lưu skill của bạn (hoặc dán nội dung SKILL.md). Đặt thư mục dự án làm thư mục làm việc để Claude chạy `python -m vn_invest ...`.

## Web tool
```bash
python -m http.server 8000 --directory web   # mở http://localhost:8000
```
Triển khai: repo đã có workflow `.github/workflows/pages.yml` tự đăng thư mục `web/` lên GitHub Pages mỗi lần push `main` (Settings → Pages → Source = **GitHub Actions**). Đổi `?v=` trong `web/index.html` khi cập nhật để bust cache.
Tab "Kết quả quét": bấm "Chạy demo" để xem thử bằng dữ liệu mẫu, hoặc chọn nhiều file CSV của bạn (tên file = mã). Quét, xếp hạng ETF và backtest chạy hoàn toàn trong trình duyệt.

## Giới hạn cần biết
Lợi suất/biến động là giả định minh họa. Backtest quá khứ không đảm bảo tương lai. Biểu phí, mã ETF và nguồn dữ liệu phải do bạn tự kiểm tra.
