"""Lịch tích sản: 20% đóng góp vào quỹ dự phòng; phần còn lại gom dần cho tới khi mua được lô (ETF/cổ phiếu lô 100;
chứng chỉ quỹ mở lô 1). Giá là giá bạn nhập (cố định) - chỉ để ước tính phí & thời điểm đủ tiền."""
from . import costs as cs

def schedule(cfg, instruments, months=12, monthly=None, start_cash=None):
    """instruments: [{symbol, weight (tổng=1 trong phần đầu tư), price, lot(100|1)}]"""
    c = cfg["costs"]; rs = cfg["reserve_pct"]; m_c = monthly or cfg["monthly_contribution"]
    wsum = sum(i["weight"] for i in instruments)
    if abs(wsum - 1) > 1e-6: raise ValueError("Tổng weight các công cụ phải = 1")
    pending = {i["symbol"]: 0.0 for i in instruments}
    reserve = (start_cash if start_cash is not None else cfg["capital_total"]) * rs
    invest0 = (start_cash if start_cash is not None else cfg["capital_total"]) * (1 - rs)
    for i in instruments: pending[i["symbol"]] += invest0 * i["weight"]
    events, fees, spent = [], 0.0, 0.0
    for m in range(1, months + 1):
        reserve += m_c * rs
        for i in instruments: pending[i["symbol"]] += m_c * (1 - rs) * i["weight"]
        for i in instruments:
            s, lot = i["symbol"], i.get("lot", 100)
            qty = cs.floor_lot(pending[s] / (i["price"] * (1 + c["broker_fee_pct"])), lot) if lot > 1 else int(pending[s] // i["price"])
            while qty > 0:
                cost, fee = cs.buy_cost(i["price"], qty, c)
                if cost <= pending[s]: break
                qty -= lot
            if qty > 0:
                cost, fee = cs.buy_cost(i["price"], qty, c)
                pending[s] -= cost; fees += fee; spent += cost
                events.append({"month": m, "symbol": s, "qty": qty, "cost": cost, "fee": fee,
                               "fee_pct": fee / cost, "warn": fee / cost > 0.01})
    return {"events": events, "pending_cash": pending, "reserve_cash": reserve, "total_fees": fees,
            "total_invested": spent, "fee_drag_pct": fees / spent if spent else None,
            "note": "Giá cố định theo đầu vào; thực tế giá thay đổi. Phần tiền chưa đủ lô được giữ chờ, tính vào tiền chờ mua."}
