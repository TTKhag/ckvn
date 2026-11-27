import json, os, copy

DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "default.json")

def load(path=None, overrides=None):
    with open(path or DEFAULT_PATH, encoding="utf-8") as f:
        cfg = json.load(f)
    if overrides:
        cfg = _merge(cfg, overrides)
    # Hard locks required by the user's rules
    cfg["use_margin"] = False
    if abs(cfg["reserve_pct"] - 0.20) > 1e-9:
        raise ValueError("reserve_pct phải cố định 20% theo quy định đã chốt")
    return cfg

def _merge(a, b):
    a = copy.deepcopy(a)
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict):
            a[k] = _merge(a[k], v)
        else:
            a[k] = v
    return a
