"""Kịch bản phân bổ MINH HỌA theo 3 túi. Chỉ trả loại tài sản + khoảng tỷ trọng, không chọn mã."""
from . import costs as cs

PROFILES = {
    "conservative": {"label": "Thận trọng",  "core_etf": 0.40, "core_stock": 0.10, "core_fund": 0.20, "satellite": 0.10},
    "balanced":     {"label": "Cân bằng",    "core_etf": 0.35, "core_stock": 0.20, "core_fund": 0.10, "satellite": 0.15},
    "growth":       {"label": "Tăng trưởng", "core_etf": 0.30, "core_stock": 0.30, "core_fund": 0.00, "satellite": 0.20},
}
# reserve 20% cố định + core + satellite = 100%

def scenarios(cfg, include_funds=False, prices=None, capital=None):
    total = capital or cfg["capital_total"]; prices = prices or {}
    lot = cfg["scanner"]["lot_size"]; c = cfg["costs"]; out = []
    for key, p in PROFILES.items():
        w = {"reserve_cash": cfg["reserve_pct"], "core_etf": p["core_etf"], "core_stock": p["core_stock"],
             "core_fund": p["core_fund"], "satellite": p["satellite"]}
        if not include_funds:                      # kênh chỉ VPS: dồn phần quỹ mở sang ETF
            w["core_etf"] += w["core_fund"]; w["core_fund"] = 0.0
        assert abs(sum(w.values()) - 1) < 1e-9
        assert w["satellite"] <= cfg["risk"]["satellite_max_pct_of_total"] + 1e-9
        w = {k: round(v, 4) for k, v in w.items()}
        amounts = {k: round(total * v) for k, v in w.items()}
        feas = {}
        for sym, px in prices.items():
            one = px * lot * (1 + c["broker_fee_pct"])
            feas[sym] = {"one_lot_cost": one, "affordable_in_core_etf": amounts["core_etf"] >= one,
                         "affordable_in_core_stock": amounts["core_stock"] >= one}
        out.append({"profile": key, "label": p["label"], "weights": w, "amounts_vnd": amounts,
                    "drawdown_tolerance_ref": cfg["risk"]["profile_drawdown_tolerance"][key],
                    "lot_feasibility": feas,
                    "ranges_note": "Mỗi tỷ trọng có thể lệch ±5 điểm % trước khi cân bằng lại; quỹ dự phòng cố định 20%."})
    return out
