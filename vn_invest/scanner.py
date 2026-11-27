"""Quét khung TUẦN/THÁNG: lọc thanh khoản + xu hướng + động lượng. Kết quả là ứng viên để nghiên cứu, KHÔNG phải khuyến nghị."""
import pandas as pd
from . import data, indicators as ind

def metrics(daily, cfg):
    w = data.to_weekly(daily)
    if len(w) < 40:
        return None
    c = w["close"]
    sma10, sma30 = ind.sma(c, 10), ind.sma(c, 30)
    adv = (daily["close"] * daily["volume"]).tail(20).mean()
    hi26 = w["high"].tail(26).max()
    vol_ratio = w["volume"].iloc[-1] / max(w["volume"].tail(11).iloc[:-1].mean(), 1)
    m = {
        "close": float(c.iloc[-1]),
        "adv_20d_vnd": float(adv),
        "ret_4w": float(c.iloc[-1] / c.iloc[-5] - 1),
        "ret_12w": float(c.iloc[-1] / c.iloc[-13] - 1),
        "ret_26w": float(c.iloc[-1] / c.iloc[-27] - 1),
        "rsi14_w": float(ind.rsi(c).iloc[-1]),
        "atr_pct": float(ind.atr(w).iloc[-1] / c.iloc[-1]),
        "trend_up": bool(c.iloc[-1] > sma10.iloc[-1] > sma30.iloc[-1]),
        "dist_to_26w_high": float(c.iloc[-1] / hi26 - 1),
        "vol_ratio": float(vol_ratio),
        "dd_from_52w_high": float(c.iloc[-1] / w["high"].tail(52).max() - 1),
    }
    return m

def score(m, cfg):
    reasons, s = [], 0
    if m["adv_20d_vnd"] < cfg["scanner"]["min_adv_vnd"]:
        return -1, ["Thanh khoản thấp hơn ngưỡng"]
    if m["trend_up"]: s += 2; reasons.append("Giá > MA10 tuần > MA30 tuần")
    if m["ret_12w"] > 0.05: s += 1; reasons.append(f"Động lượng 12 tuần {m['ret_12w']:.1%}")
    if m["ret_26w"] > 0.10: s += 1; reasons.append(f"Động lượng 26 tuần {m['ret_26w']:.1%}")
    if m["dist_to_26w_high"] > -0.03: s += 1; reasons.append("Gần đỉnh 26 tuần")
    if m["vol_ratio"] > 1.3 and m["dist_to_26w_high"] > -0.05: s += 1; reasons.append("Khối lượng tuần tăng so với trung bình")
    if m["rsi14_w"] > 75: s -= 1; reasons.append("RSI tuần quá cao (rủi ro mua đuổi)")
    if m["atr_pct"] > 0.08: s -= 1; reasons.append("Biến động tuần lớn (ATR% cao)")
    return s, reasons

def scan(symbols, cfg, source="csv", csv_dir=None):
    rows, errors = [], {}
    for sym in symbols:
        try:
            m = metrics(data.get_history(sym, source=source, csv_dir=csv_dir), cfg)
            if m is None:
                errors[sym] = "Không đủ dữ liệu (cần ≥ 40 tuần)"; continue
            s, why = score(m, cfg)
            rows.append({"symbol": sym, "score": s, "reasons": why, **m})
        except Exception as e:  # noqa: BLE001
            errors[sym] = str(e)
    rows.sort(key=lambda r: r["score"], reverse=True)
    return {"rows": rows, "errors": errors, "note": "Ứng viên để nghiên cứu thêm, không phải khuyến nghị mua/bán."}
