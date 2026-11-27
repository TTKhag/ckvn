"""Mô phỏng mục tiêu dài hạn (mua xe...). Lợi suất danh mục = 20% tiền dự phòng (lãi tiền gửi) + 80% tài sản rủi ro.
Tất cả là GIẢ ĐỊNH minh họa, không phải dự báo."""
import numpy as np

def _blend(cfg, risky_annual):
    rs = cfg["reserve_pct"]
    return rs * cfg["returns"]["cash_rate"] + (1 - rs) * risky_annual

def _monthly(r_annual): return (1 + r_annual) ** (1 / 12) - 1

def deterministic(cfg, risky_annual, months, stress=False, capital=None, monthly=None):
    P = cfg["capital_total"] if capital is None else capital
    C = cfg["monthly_contribution"] if monthly is None else monthly
    rm = _monthly(_blend(cfg, risky_annual)); rt = cfg["returns"]
    v, path = P, [P]
    for m in range(1, months + 1):
        v = v * (1 + rm)
        if stress and m == rt["stress_year"] * 12:
            v -= v * (1 - cfg["reserve_pct"]) * rt["stress_drawdown"]
        v += C
        path.append(v)
    return path

def required_monthly(cfg, risky_annual, months, target):
    rm = _monthly(_blend(cfg, risky_annual)); P = cfg["capital_total"]
    G = (1 + rm) ** months
    return max((target - P * G) * rm / (G - 1), 0.0)

def monte_carlo(cfg, months, n=5000, seed=7, target=None, risky_annual=None):
    rt = cfg["returns"]; rs = cfg["reserve_pct"]
    risky_annual = rt["base"] if risky_annual is None else risky_annual
    rng = np.random.default_rng(seed)
    sig_m = rt["equity_vol"] / np.sqrt(12)
    mu = np.log(1 + risky_annual) / 12 - 0.5 * sig_m ** 2
    z = np.exp(rng.normal(mu, sig_m, (n, months)))
    g = rs * (1 + _monthly(rt["cash_rate"])) + (1 - rs) * z       # tái cân bằng hằng tháng (đơn giản hóa)
    v = np.full(n, float(cfg["capital_total"])); worst = np.zeros(n); peak = v.copy()
    for m in range(months):
        v = v * g[:, m] + cfg["monthly_contribution"]
        peak = np.maximum(peak, v); worst = np.minimum(worst, v / peak - 1)
    out = {"p10": float(np.percentile(v, 10)), "p50": float(np.percentile(v, 50)), "p90": float(np.percentile(v, 90)),
           "median_max_drawdown": float(np.median(worst)), "p10_max_drawdown": float(np.percentile(worst, 10))}
    if target: out["prob_reach_target"] = float((v >= target).mean())
    return out

def project(cfg):
    g = cfg["goal"]; months = int(g["years"] * 12); rt = cfg["returns"]
    contributed = cfg["capital_total"] + cfg["monthly_contribution"] * months
    deflate = (1 + rt["inflation"]) ** g["years"]
    res = {"goal": g, "months": months, "total_contributed": contributed, "scenarios": {}, "warnings": []}
    for k in ("low", "base", "high"):
        fv = deterministic(cfg, rt[k], months)[-1]
        res["scenarios"][k] = {"annual_risky_return": rt[k], "final_nominal": fv, "final_real": fv / deflate,
                               "reaches_target": fv >= g["target_vnd"],
                               "required_monthly_for_target": required_monthly(cfg, rt[k], months, g["target_vnd"])}
    st = deterministic(cfg, rt["base"], months, stress=True)[-1]
    res["stress"] = {"description": f"Kịch bản cơ sở nhưng tài sản rủi ro giảm {rt['stress_drawdown']:.0%} ở năm {rt['stress_year']}",
                     "final_nominal": st, "final_real": st / deflate, "reaches_target": st >= g["target_vnd"]}
    res["monte_carlo"] = monte_carlo(cfg, months, target=g["target_vnd"])
    if g["years"] < 3:
        res["warnings"].append("Mục tiêu dưới 3 năm: tiền cần dùng sớm không nên để chịu rủi ro cổ phiếu/ETF. Cân nhắc tiền gửi/quỹ trái phiếu.")
    res["warnings"].append("Giả định lợi suất và biến động chỉ là minh họa; thực tế có thể thấp hơn, kể cả âm.")
    return res
