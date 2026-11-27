"""Phân tích & xoay vòng ETF theo xu hướng tuần. premium/discount so với iNAV cần nhập tay (không có nguồn miễn phí ổn định)."""
from . import data, indicators as ind

def analyze(symbols, cfg, source="csv", csv_dir=None, bench=None, inav=None):
    inav = inav or {}
    bench = bench or cfg.get("benchmark", "VN30")
    try:
        bw = data.to_weekly(data.get_history(bench, source=source, csv_dir=csv_dir))["close"]
    except Exception:  # noqa: BLE001
        bw = None
    rows, errors = [], {}
    for s in symbols:
        try:
            d = data.get_history(s, source=source, csv_dir=csv_dir)
            w = data.to_weekly(d); c = w["close"]
            if len(c) < 40: errors[s] = "Không đủ dữ liệu"; continue
            adv = float((d["close"] * d["volume"]).tail(20).mean())
            row = {"symbol": s, "close": float(c.iloc[-1]), "adv_20d_vnd": adv,
                   "ret_12w": float(c.iloc[-1] / c.iloc[-13] - 1),
                   "ret_26w": float(c.iloc[-1] / c.iloc[-27] - 1),
                   "above_ma30w": bool(c.iloc[-1] > ind.sma(c, 30).iloc[-1]),
                   "vol_ann": float(c.pct_change().tail(52).std() * (52 ** 0.5)),
                   "max_dd_1y": ind.max_drawdown(c.tail(52))}
            if bw is not None and len(bw) > 27:
                row["rel_26w_vs_bench"] = row["ret_26w"] - float(bw.iloc[-1] / bw.iloc[-27] - 1)
            if s in inav and inav[s]:
                row["premium_pct"] = float(row["close"] / inav[s] - 1)
            rows.append(row)
        except Exception as e:  # noqa: BLE001
            errors[s] = str(e)
    rows.sort(key=lambda r: (r["above_ma30w"], r["ret_26w"]), reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
        r["flags"] = [f for f, ok in [("Premium > 1%: cân nhắc chờ", r.get("premium_pct", 0) > 0.01),
                                       ("Dưới MA30 tuần: xu hướng yếu", not r["above_ma30w"])] if ok]
    return {"rows": rows, "errors": errors,
            "note": "Bảng so sánh, không phải khuyến nghị. Hãy tự kiểm tra danh sách mã, phí quỹ, tracking difference."}
