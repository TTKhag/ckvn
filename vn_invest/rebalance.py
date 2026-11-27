"""Cân bằng bằng DÒNG TIỀN MỚI trước (không bán lỗ/nộp thuế không cần thiết)."""

def check(holdings, targets, new_cash=0.0, band=0.05, reserve_band=0.03):
    """holdings/targets: {bucket: value | weight}; bucket 'reserve_cash' là quỹ dự phòng."""
    total = sum(holdings.values()) + new_cash
    cur = {k: holdings.get(k, 0) / (sum(holdings.values()) or 1) for k in targets}
    drift = {k: cur[k] - targets[k] for k in targets}
    flags = [k for k, d in drift.items() if abs(d) > (reserve_band if k == "reserve_cash" else band)]
    deficits = {k: max(targets[k] * total - holdings.get(k, 0), 0) for k in targets}
    sd = sum(deficits.values()); alloc = {}
    if new_cash > 0 and sd > 0:
        scale = min(1, new_cash / sd)
        alloc = {k: round(v * scale) for k, v in deficits.items() if v > 0}
    return {"current_weights": cur, "drift": drift, "needs_attention": flags,
            "suggested_new_cash_split": alloc,
            "note": "Ưu tiên dồn tiền mới vào túi thiếu tỷ trọng; chỉ bán khi lệch kéo dài và đã tính thuế/phí."}
