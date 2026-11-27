"""CLI: python -m vn_invest <lệnh> [tuỳ chọn]. Mọi lệnh in JSON (hoặc markdown với brief). Không đặt lệnh, không margin."""
import argparse, json, sys
from . import config, scanner, etf, planner, backtest, projector, allocation, dca, rebalance, reserve, journal, brief, DISCLAIMER

def _out(o):
    if isinstance(o, dict): o = {**o, "disclaimer": DISCLAIMER}
    print(o if isinstance(o, str) else json.dumps(o, ensure_ascii=False, indent=2, default=float))

def main(argv=None):
    ap = argparse.ArgumentParser(prog="vn_invest")
    ap.add_argument("--config"); ap.add_argument("--source", default="csv", choices=["csv", "sample", "vnstock"], help="csv (mặc định, file của bạn) | sample (dữ liệu giả lập) | vnstock (cần thế hệ 6 + khóa nguồn, chưa kiểm thử)")
    ap.add_argument("--csv-dir"); ap.add_argument("--out", help="ghi JSON ra file (cho web tool)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("scan"); p.add_argument("symbols", nargs="*")
    p = sp.add_parser("etf"); p.add_argument("symbols", nargs="*")
    p = sp.add_parser("plan")
    for a in ("equity", "satellite-cash", "entry"): p.add_argument(f"--{a}", type=float, required=True)
    for a in ("stop", "target", "atr", "ref-price"): p.add_argument(f"--{a}", type=float)
    p.add_argument("--exchange", default="HOSE")
    p = sp.add_parser("backtest"); p.add_argument("symbols", nargs="*"); p.add_argument("--top-n", type=int, default=2)
    p = sp.add_parser("project"); p.add_argument("--capital", type=float); p.add_argument("--monthly", type=float)
    p.add_argument("--target", type=float); p.add_argument("--years", type=float)
    p = sp.add_parser("allocate"); p.add_argument("--include-funds", action="store_true"); p.add_argument("--price", action="append", default=[], help="SYM=GIA")
    p = sp.add_parser("dca"); p.add_argument("--months", type=int, default=12)
    p.add_argument("--item", action="append", required=True, help="SYM:weight:price[:lot]")
    p = sp.add_parser("rebalance"); p.add_argument("--holdings", required=True, help="JSON"); p.add_argument("--targets", help="JSON"); p.add_argument("--new-cash", type=float, default=0)
    p = sp.add_parser("reserve"); p.add_argument("--equity", type=float, required=True); p.add_argument("--reserve", type=float, required=True); p.add_argument("--proposal", required=True, help="JSON")
    p = sp.add_parser("journal"); p.add_argument("action", choices=["add", "summary"]); p.add_argument("--file", default="journal.csv"); p.add_argument("--row", help="JSON")
    sp.add_parser("brief")
    a = ap.parse_args(argv)

    ov = {}
    if a.cmd == "project":
        if a.capital: ov["capital_total"] = a.capital
        if a.monthly: ov["monthly_contribution"] = a.monthly
        ov["goal"] = {k: v for k, v in {"target_vnd": a.target, "years": a.years}.items() if v}
    cfg = config.load(a.config, ov)
    S, CD = a.source, a.csv_dir
    try:
        if a.cmd == "scan": res = scanner.scan(a.symbols or cfg["watchlist"], cfg, S, CD)
        elif a.cmd == "etf": res = etf.analyze(a.symbols or cfg["etf_universe"], cfg, S, CD)
        elif a.cmd == "plan":
            res = planner.plan_trade(cfg, a.equity, a.satellite_cash, a.entry, a.stop, a.target, a.atr, a.ref_price, a.exchange)
        elif a.cmd == "backtest": res = backtest.run(a.symbols or cfg["watchlist"][:5], cfg, S, CD, top_n=a.top_n)
        elif a.cmd == "project": res = projector.project(cfg)
        elif a.cmd == "allocate":
            res = {"scenarios": allocation.scenarios(cfg, a.include_funds, {k: float(v) for k, v in (x.split("=") for x in a.price)})}
        elif a.cmd == "dca":
            ins = []
            for it in a.item:
                f = it.split(":"); ins.append({"symbol": f[0], "weight": float(f[1]), "price": float(f[2]), "lot": int(f[3]) if len(f) > 3 else 100})
            res = dca.schedule(cfg, ins, a.months)
        elif a.cmd == "rebalance":
            tg = json.loads(a.targets) if a.targets else {"reserve_cash": .2, "core_etf": .4, "core_stock": .25, "satellite": .15}
            res = rebalance.check(json.loads(a.holdings), tg, a.new_cash)
        elif a.cmd == "reserve": res = reserve.evaluate(cfg, a.equity, a.reserve, json.loads(a.proposal))
        elif a.cmd == "journal":
            if a.action == "add": journal.add(a.file, **json.loads(a.row)); res = {"ok": True}
            else: res = journal.summary(a.file)
        elif a.cmd == "brief": res = brief.build(cfg, S, CD)
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"error": str(e)}, ensure_ascii=False), file=sys.stderr); return 1
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f: json.dump(res, f, ensure_ascii=False, indent=2, default=float)
    _out(res); return 0

if __name__ == "__main__":
    sys.exit(main())
