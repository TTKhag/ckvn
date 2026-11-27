"""Backtest tuần: giữ top-N mã đạt điều kiện xu hướng, vốn tự có, trừ phí/thuế/trượt giá, lô 100.
Tín hiệu cuối tuần t, khớp tại giá mở cửa tuần t+1. Cảnh báo: backtest quá khứ không đảm bảo tương lai (survivorship, overfit)."""
import numpy as np, pandas as pd
from . import data, indicators as ind, costs as cs

def run(symbols, cfg, source="csv", csv_dir=None, capital=None, top_n=2, stop_pct=None, lot=None):
    c, rk = cfg["costs"], cfg["risk"]
    capital = capital or cfg["capital_total"] * (1 - cfg["reserve_pct"])
    stop_pct = stop_pct or rk["stop_pct_default"]
    lot = lot or cfg["scanner"]["lot_size"]
    W = {s: data.to_weekly(data.get_history(s, source=source, csv_dir=csv_dir)).set_index("date") for s in symbols}
    idx = sorted(set.intersection(*[set(w.index) for w in W.values()]))
    if len(idx) < 60: raise ValueError("Không đủ dữ liệu chung (cần ≥ 60 tuần)")
    feat = {}
    for s, w in W.items():
        w = w.loc[idx]
        feat[s] = pd.DataFrame({"trend": (w.close > ind.sma(w.close, 10)) & (ind.sma(w.close, 10) > ind.sma(w.close, 30)),
                                "mom": w.close / w.close.shift(12) - 1}, index=idx)
    cash, pos, equity, trades, fees_paid = capital, {}, [], [], 0.0
    for i in range(30, len(idx) - 1):
        t, nxt = idx[i], idx[i + 1]
        # stop-loss intraweek on current holdings (week t)
        for s in list(pos):
            w = W[s].loc[t]; p = pos[s]
            if w.low <= p["stop"] and t > p["entry_week"]:
                px = min(w.open, p["stop"]) * (1 - c["slippage_pct"])
                net, f = cs.sell_proceeds(px, p["qty"], c); cash += net; fees_paid += f
                trades.append({"symbol": s, "pnl": net - p["cost"], "exit": "stop"}); del pos[s]
        cand = sorted([s for s in symbols if feat[s].trend.iloc[i] and feat[s].mom.iloc[i] > 0],
                      key=lambda s: feat[s].mom.iloc[i], reverse=True)[:top_n]
        for s in list(pos):                                  # exit when signal gone
            if s not in cand:
                px = W[s].loc[nxt].open * (1 - c["slippage_pct"])
                net, f = cs.sell_proceeds(px, pos[s]["qty"], c); cash += net; fees_paid += f
                trades.append({"symbol": s, "pnl": net - pos[s]["cost"], "exit": "signal"}); del pos[s]
        slots = top_n - len(pos)
        for s in [x for x in cand if x not in pos][:max(slots, 0)]:
            px = W[s].loc[nxt].open * (1 + c["slippage_pct"])
            budget = cash / max(slots, 1)
            qty = cs.floor_lot(budget / (px * (1 + c["broker_fee_pct"])), lot)
            if qty >= lot:
                cost, f = cs.buy_cost(px, qty, c)
                if cost <= cash:                              # không margin
                    cash -= cost; fees_paid += f
                    pos[s] = {"qty": qty, "cost": cost, "stop": px * (1 - stop_pct), "entry_week": nxt}
                    slots -= 1
        equity.append(cash + sum(p["qty"] * W[s].loc[nxt].close for s, p in pos.items()))
    eq = pd.Series(equity)
    yrs = len(eq) / 52
    bh = pd.Series([capital * np.mean([W[s].loc[idx[i]].close / W[s].loc[idx[30]].close for s in symbols]) for i in range(31, len(idx))])
    pnl = [t["pnl"] for t in trades]
    wins = [x for x in pnl if x > 0]; loss = [-x for x in pnl if x <= 0]
    res = {"weeks": len(eq), "final_equity": float(eq.iloc[-1]), "total_return": float(eq.iloc[-1] / capital - 1),
           "cagr": float((eq.iloc[-1] / capital) ** (1 / yrs) - 1) if yrs > 0 else None,
           "max_drawdown": ind.max_drawdown(eq), "trades": len(trades),
           "win_rate": len(wins) / len(trades) if trades else None,
           "profit_factor": (sum(wins) / sum(loss)) if loss else None, "fees_taxes_paid": float(fees_paid),
           "benchmark_equal_weight_total_return": float(bh.iloc[-1] / capital - 1) if len(bh) else None,
           "equity_curve": [float(x) for x in eq.iloc[::4]],
           "warning": "Kết quả quá khứ không đảm bảo tương lai. Có thể bị overfit/survivorship. Đã trừ phí, thuế, trượt giá; không dùng margin."}
    return res
