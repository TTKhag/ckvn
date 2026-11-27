"""Lấy dữ liệu giá. Nguồn miễn phí: vnstock (tùy chọn) hoặc CSV. Cache cục bộ.
CSV cột: date,open,high,low,close,volume. Đơn vị giá: VND (nếu < 1000 thì hiểu là nghìn đồng và nhân 1000)."""
import os, pandas as pd
from . import sample

CACHE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "cache")

def _normalize(df):
    df = df.rename(columns={"time": "date", "Date": "date"}).copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").dropna(subset=["close"]).reset_index(drop=True)
    for col in ("open", "high", "low", "close"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    if df["close"].median() < 1000:      # vnstock trả giá theo nghìn đồng
        for col in ("open", "high", "low", "close"):
            df[col] = df[col] * 1000
    return df[["date", "open", "high", "low", "close", "volume"]]

def _from_vnstock(symbol, start, end):
    try:
        from vnstock import Vnstock
    except ImportError as e:
        raise RuntimeError("Chưa cài vnstock. Lưu ý: các bản trước thế hệ 6 đã ngừng hoạt động từ 10/11/2026 và thế hệ 6 "
                           "cần khóa API của nguồn dữ liệu + giấy phép riêng. Khuyến nghị dùng --source csv.") from e
    last = None
    for src in ("VCI", "TCBS"):
        try:
            df = Vnstock().stock(symbol=symbol, source=src).quote.history(start=start, end=end, interval="1D")
            if df is not None and len(df):
                return _normalize(df)
        except Exception as e:  # noqa: BLE001 - thử nguồn tiếp theo
            last = e
    raise RuntimeError(f"Không lấy được dữ liệu {symbol} từ vnstock ({last}). Cách gọi cũ Vnstock().stock(...) có thể không còn "
                       "dùng được ở thế hệ 6 (Market(<nguồn>).equity(MÃ).ohlcv(...)); hãy dùng CSV hoặc tự viết adapter theo tài liệu.")

def get_history(symbol, source="csv", start="2021-01-01", end=None, csv_dir=None, use_cache=True):
    end = end or pd.Timestamp.today().strftime("%Y-%m-%d")
    if source == "sample":
        return sample.make(symbol)
    if source == "csv":
        path = os.path.join(csv_dir or "data", f"{symbol}.csv")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Không thấy {path}. Đặt file CSV (date,open,high,low,close,volume) cho mã {symbol}; xem data/README.md")
        return _normalize(pd.read_csv(path))
    os.makedirs(CACHE, exist_ok=True)
    cp = os.path.join(CACHE, f"{symbol}.csv")
    if use_cache and os.path.exists(cp):
        df = _normalize(pd.read_csv(cp))
        if (pd.Timestamp.today() - df["date"].iloc[-1]).days <= 1:
            return df
    df = _from_vnstock(symbol, start, end)
    df.to_csv(cp, index=False)
    return df

def to_weekly(df):
    w = df.set_index("date").resample("W-FRI").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    return w.reset_index()
