"""Bản tin TUẦN dạng markdown."""
from . import scanner, etf, DISCLAIMER

def build(cfg, source="csv", csv_dir=None, holdings=None):
    sc = scanner.scan(cfg["watchlist"], cfg, source, csv_dir)
    ef = etf.analyze(cfg["etf_universe"], cfg, source, csv_dir)
    L = ["# Bản tin tuần đầu tư VN", ""]
    L.append(f"**Quỹ dự phòng cố định:** {cfg['reserve_pct']:.0%} tổng vốn. Không dùng margin. Không tự giải ngân quỹ dự phòng.")
    L += ["", "## Ứng viên cổ phiếu (nghiên cứu thêm)"]
    for r in sc["rows"][:5]:
        L.append(f"- **{r['symbol']}** điểm {r['score']}: " + "; ".join(r["reasons"]))
    L += ["", "## Xếp hạng ETF theo xu hướng"]
    for r in ef["rows"][:5]:
        L.append(f"- #{r['rank']} **{r['symbol']}** 26 tuần {r['ret_26w']:.1%}; trên MA30 tuần: {'có' if r['above_ma30w'] else 'không'}" +
                 (f" ({'; '.join(r['flags'])})" if r["flags"] else ""))
    errs = {**sc["errors"], **ef["errors"]}
    if errs: L += ["", "## Mã lỗi dữ liệu"] + [f"- {k}: {v}" for k, v in errs.items()]
    L += ["", f"_{DISCLAIMER}_"]
    return "\n".join(L)
