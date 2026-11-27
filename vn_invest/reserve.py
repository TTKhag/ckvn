"""Cổng giải ngân quỹ dự phòng (20% cố định). KHÔNG BAO GIỜ tự động giải ngân. Chỉ đánh giá hồ sơ để bạn xem xét."""

REQUIRED = ["thesis", "catalyst", "invalidation", "entry", "stop", "amount_vnd", "replenish_months"]

def evaluate(cfg, total_equity, reserve_balance, p):
    g = cfg["reserve_gate"]; fails, warns = [], []
    for k in REQUIRED:
        if p.get(k) in (None, "", 0): fails.append(f"Thiếu trường bắt buộc: {k}")
    if fails: return {"eligible_for_review": False, "fails": fails, "warns": warns}
    if len(p["thesis"].strip()) < g["min_thesis_chars"]:
        fails.append(f"Luận điểm quá sơ sài (< {g['min_thesis_chars']} ký tự): nêu rõ vì sao, bằng chứng, kỳ vọng.")
    cap = reserve_balance * g["max_single_pct_of_reserve"]
    if p["amount_vnd"] > cap: fails.append(f"Vượt trần mỗi lần giải ngân {g['max_single_pct_of_reserve']:.0%} quỹ dự phòng ({cap:,.0f} VND).")
    if p["stop"] >= p["entry"]: fails.append("Giá cắt lỗ phải thấp hơn giá vào.")
    else:
        loss = p["amount_vnd"] * (p["entry"] - p["stop"]) / p["entry"]
        if loss > total_equity * g["max_loss_pct_of_total"]:
            fails.append(f"Mức lỗ tại điểm dừng {loss:,.0f} VND vượt {g['max_loss_pct_of_total']:.0%} tổng tài sản.")
        if p.get("target") and (p["target"] - p["entry"]) / (p["entry"] - p["stop"]) < cfg["risk"]["min_reward_risk"]:
            fails.append("R:R thấp hơn mức tối thiểu.")
    after = (reserve_balance - p["amount_vnd"]) / total_equity
    if after < 0.10: fails.append("Quỹ dự phòng sau giải ngân dưới 10% tổng tài sản.")
    warns.append(f"Sau giải ngân quỹ dự phòng còn {after:.1%} (mục tiêu cố định 20%); cần kế hoạch bù trong {p['replenish_months']} tháng.")
    ok = not fails
    return {"eligible_for_review": ok, "fails": fails, "warns": warns,
            "requires_explicit_user_confirmation": True,
            "message": ("Hồ sơ đủ điều kiện để BẠN xem xét; đây không phải khuyến nghị và công cụ không tự thực hiện."
                        if ok else "Hồ sơ chưa đạt: giữ nguyên quỹ dự phòng.")}
