"""Dữ liệu MẪU (giả lập) để demo/kiểm thử khi chưa có nguồn dữ liệu thật. Không phải dữ liệu thị trường."""
import numpy as np, pandas as pd

def make(symbol, days=900, seed=None, start_price=25000.0, drift=0.0004, vol=0.017):
    rng = np.random.default_rng(seed if seed is not None else abs(hash(symbol)) % (2**32))
    idx = pd.bdate_range(end=pd.Timestamp.today().normalize(), periods=days)
    r = rng.normal(drift, vol, days)
    close = start_price * np.exp(np.cumsum(r))
    open_ = np.concatenate([[start_price], close[:-1]]) * (1 + rng.normal(0, 0.003, days))
    high = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, 0.006, days)))
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, 0.006, days)))
    vol_ = rng.integers(300_000, 3_000_000, days)
    return pd.DataFrame({"date": idx, "open": open_, "high": high, "low": low, "close": close, "volume": vol_})
