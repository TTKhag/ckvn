"""Chi phí giao dịch. Giá tính bằng VND."""

def buy_cost(price, qty, c):
    gross = price * qty
    fee = max(gross * c["broker_fee_pct"], c.get("min_fee_vnd", 0)) if qty else 0
    return gross + fee, fee

def sell_proceeds(price, qty, c):
    gross = price * qty
    fee = max(gross * c["broker_fee_pct"], c.get("min_fee_vnd", 0)) if qty else 0
    tax = gross * c["sell_tax_pct"]
    return gross - fee - tax, fee + tax

def breakeven_price(entry, c):
    """Giá hòa vốn sau phí mua + phí bán + thuế bán (bỏ qua min fee)."""
    return entry * (1 + c["broker_fee_pct"]) / (1 - c["broker_fee_pct"] - c["sell_tax_pct"])

def round_trip_pct(c, slippage=True):
    s = 2 * c.get("slippage_pct", 0) if slippage else 0
    return 2 * c["broker_fee_pct"] + c["sell_tax_pct"] + s

def floor_lot(qty, lot=100):
    return int(qty // lot) * lot

def price_limits(ref, exchange="HOSE"):
    pct = {"HOSE": 0.07, "HNX": 0.10, "UPCOM": 0.15}[exchange.upper()]
    return ref * (1 - pct), ref * (1 + pct)
