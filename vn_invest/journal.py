"""Nhật ký giao dịch CSV, gắn với túi: reserve | core | satellite."""
import csv, os, collections
FIELDS = ["date", "symbol", "bucket", "side", "qty", "price", "fee", "stop", "thesis", "note"]

def add(path, **row):
    if row.get("bucket") not in ("core", "satellite", "reserve"): raise ValueError("bucket phải là core|satellite|reserve")
    if row.get("side") not in ("BUY", "SELL"): raise ValueError("side phải là BUY|SELL")
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS); 
        if new: w.writeheader()
        w.writerow({k: row.get(k, "") for k in FIELDS})

def summary(path, sell_tax=0.001):
    pos = collections.defaultdict(lambda: [0, 0.0]); res = collections.defaultdict(lambda: {"realized": 0.0, "fees": 0.0, "trades": 0})
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            q, p, fee = int(r["qty"]), float(r["price"]), float(r["fee"] or 0); key = (r["bucket"], r["symbol"]); b = r["bucket"]
            res[b]["fees"] += fee; res[b]["trades"] += 1
            if r["side"] == "BUY":
                pos[key][0] += q; pos[key][1] += q * p + fee
            else:
                avg = pos[key][1] / pos[key][0] if pos[key][0] else 0
                res[b]["realized"] += q * p - fee - q * p * sell_tax - q * avg
                pos[key][0] -= q; pos[key][1] -= q * avg
    return dict(res)
