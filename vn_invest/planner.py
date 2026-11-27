"""Lập kế hoạch lệnh cho TÚI VỆ TINH: sizing theo rủi ro, vốn tự có (không margin), kiểm tra quy tắc."""
from . import costs as cs

def plan_trade(cfg, equity, satellite_cash, entry, stop=None, target=None, atr=None,
               ref_price=None, exchange="HOSE", satellite_peak=None, satellite_value=None):
    r, c, rk = cfg, cfg["costs"], cfg["risk"]
    problems, notes = [], []
    if stop is None:
        stop = entry - 2 * atr if atr else entry * (1 - rk["stop_pct_default"])
        notes.append("Dừng lỗ tự tính (2×ATR hoặc % mặc định); hãy đối chiếu với cấu trúc giá thực tế.")
    if stop >= entry: problems.append("Giá cắt lỗ phải thấp hơn giá vào lệnh (chỉ mua, không bán khống).")
    if satellite_peak and satellite_value is not None:
        dd = satellite_value / satellite_peak - 1
        if dd <= -rk["satellite_drawdown_pause"]:
            problems.append(f"Túi vệ tinh đã giảm {dd:.1%} từ đỉnh (≥ {rk['satellite_drawdown_pause']:.0%}): tạm dừng mở lệnh mới.")
    if ref_price:
        lo, hi = cs.price_limits(ref_price, exchange)
        if not lo <= entry <= hi: problems.append(f"Giá vào ngoài biên độ ngày ({lo:,.0f}–{hi:,.0f}).")
    if problems:
        return {"ok": False, "problems": problems, "notes": notes}
    risk_amt = equity * rk["risk_per_trade_pct"]
    per_share_risk = (entry - stop) + entry * cs.round_trip_pct(c, slippage=True)
    by_risk = risk_amt / per_share_risk
    max_budget = min(satellite_cash, equity * r["risk"]["satellite_max_pct_of_total"])
    by_cash = max_budget / (entry * (1 + c["broker_fee_pct"] + c["slippage_pct"]))
    lot = r["scanner"]["lot_size"]
    qty = cs.floor_lot(min(by_risk, by_cash), lot)
    if qty < lot:
        return {"ok": False, "notes": notes, "problems": [
            f"Không đủ vốn/rủi ro cho 1 lô {lot} cp: cần ≥ {entry*lot*(1+c['broker_fee_pct']):,.0f} VND và rủi ro 1 lô "
            f"≈ {per_share_risk*lot:,.0f} VND (hạn mức {risk_amt:,.0f}). Cân nhắc bỏ qua, hoặc dùng chứng chỉ quỹ mở/ETF giá thấp hơn."]}
    cost, fee = cs.buy_cost(entry, qty, c)
    out = {"ok": True, "qty": qty, "entry": entry, "stop": stop, "cost_vnd": cost, "fee_vnd": fee,
           "max_loss_vnd": qty * (entry - stop) + qty * entry * cs.round_trip_pct(c),
           "max_loss_pct_equity": (qty * (entry - stop)) / equity,
           "breakeven": cs.breakeven_price(entry, c), "notes": notes, "problems": []}
    if target:
        rr = (target - entry - entry * cs.round_trip_pct(c)) / (entry - stop)
        out["reward_risk"] = rr
        if rr < rk["min_reward_risk"]:
            out["ok"] = False
            out["problems"].append(f"R:R sau chi phí = {rr:.2f} < {rk['min_reward_risk']}: không đạt tiêu chuẩn.")
    return out
