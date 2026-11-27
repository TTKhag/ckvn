import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from vn_invest import config, costs, projector, allocation, dca, planner, reserve, rebalance, journal, scanner, etf, backtest

CFG = config.load()

class T(unittest.TestCase):
    def test_locks(self):
        self.assertFalse(CFG["use_margin"])
        with self.assertRaises(ValueError): config.load(overrides={"reserve_pct": 0.3})
        self.assertFalse(config.load(overrides={"use_margin": True})["use_margin"])

    def test_costs(self):
        self.assertGreater(costs.breakeven_price(100000, CFG["costs"]), 100000)
        self.assertEqual(costs.floor_lot(257), 200)

    def test_projector_closed_form(self):
        rm = (1 + projector._blend(CFG, 0.09)) ** (1 / 12) - 1
        path = projector.deterministic(CFG, 0.09, 48)
        P, C, n = CFG["capital_total"], CFG["monthly_contribution"], 48
        fv = P * (1 + rm) ** n + C * ((1 + rm) ** n - 1) / rm
        self.assertAlmostEqual(path[-1], fv, delta=1)
        need = projector.required_monthly(CFG, 0.09, 48, 120e6)
        cfg2 = config.load(overrides={"monthly_contribution": need})
        self.assertAlmostEqual(projector.deterministic(cfg2, 0.09, 48)[-1], 120e6, delta=5)
        res = projector.project(CFG)
        self.assertLess(res["stress"]["final_nominal"], res["scenarios"]["base"]["final_nominal"])
        self.assertTrue(0 <= res["monte_carlo"]["prob_reach_target"] <= 1)

    def test_allocation(self):
        for s in allocation.scenarios(CFG):
            self.assertAlmostEqual(sum(s["weights"].values()), 1)
            self.assertEqual(s["weights"]["reserve_cash"], 0.2)
            self.assertLessEqual(s["weights"]["satellite"], 0.2)

    def test_dca_accumulates_lot(self):
        r = dca.schedule(CFG, [{"symbol": "ETF1", "weight": 1, "price": 30000, "lot": 100}], 6)
        self.assertTrue(r["events"]); self.assertGreater(r["total_fees"], 0)
        self.assertAlmostEqual(r["reserve_cash"], (10e6 + 2e6 * 6) * 0.2, delta=1)

    def test_planner(self):
        ok = planner.plan_trade(CFG, 10e6, 2e6, entry=15000, stop=13800, target=18000)
        self.assertTrue(ok["ok"]); self.assertEqual(ok["qty"] % 100, 0); self.assertLessEqual(ok["cost_vnd"], 2e6)
        self.assertFalse(planner.plan_trade(CFG, 10e6, 2e6, entry=15000, stop=16000)["ok"])
        self.assertFalse(planner.plan_trade(CFG, 10e6, 2e6, entry=100000, stop=92000)["ok"])   # không đủ 1 lô
        self.assertFalse(planner.plan_trade(CFG, 10e6, 2e6, entry=15000, stop=13800, target=16000)["ok"])  # R:R thấp
        self.assertFalse(planner.plan_trade(CFG, 10e6, 2e6, entry=15000, stop=13800, satellite_peak=2e6, satellite_value=1.6e6)["ok"])

    def test_reserve_gate(self):
        good = dict(thesis="Doanh thu và biên lợi nhuận cải thiện 3 quý liên tiếp, định giá P/E thấp hơn trung bình 5 năm, có catalyst kết quả quý tới.",
                    catalyst="KQKD quý", invalidation="Thủng 18.400", entry=20000, stop=18400, amount_vnd=400000, replenish_months=3)
        self.assertTrue(reserve.evaluate(CFG, 10e6, 2e6, good)["eligible_for_review"])
        r = reserve.evaluate(CFG, 10e6, 2e6, {**good, "amount_vnd": 1_500_000}); self.assertFalse(r["eligible_for_review"])
        self.assertFalse(reserve.evaluate(CFG, 10e6, 2e6, {**good, "thesis": "ngon"})["eligible_for_review"])
        self.assertTrue(reserve.evaluate(CFG, 10e6, 2e6, good)["requires_explicit_user_confirmation"])

    def test_rebalance_and_journal(self):
        r = rebalance.check({"reserve_cash": 1e6, "core_etf": 5e6, "core_stock": 2e6, "satellite": 2e6},
                            {"reserve_cash": .2, "core_etf": .4, "core_stock": .25, "satellite": .15}, new_cash=1e6)
        self.assertIn("reserve_cash", r["needs_attention"]); self.assertLessEqual(sum(r["suggested_new_cash_split"].values()), 1e6 + 5)
        p = os.path.join(tempfile.mkdtemp(), "j.csv")
        journal.add(p, date="2026-01-05", symbol="AAA", bucket="satellite", side="BUY", qty=100, price=20000, fee=3000)
        journal.add(p, date="2026-01-20", symbol="AAA", bucket="satellite", side="SELL", qty=100, price=22000, fee=3300)
        s = journal.summary(p)["satellite"]; self.assertGreater(s["realized"], 0); self.assertEqual(s["trades"], 2)
        with self.assertRaises(ValueError): journal.add(p, bucket="x", side="BUY")

    def test_scan_etf_backtest_sample(self):
        syms = ["AAA", "BBB", "CCC"]
        sc = scanner.scan(syms, config.load(overrides={"scanner": {"min_adv_vnd": 1}}), "sample"); self.assertEqual(len(sc["rows"]), 3)
        e = etf.analyze(syms, CFG, "sample", bench="AAA"); self.assertEqual(e["rows"][0]["rank"], 1)
        bt = backtest.run(syms, CFG, "sample", top_n=2); self.assertGreaterEqual(bt["fees_taxes_paid"], 0)
        self.assertGreater(bt["final_equity"], 0); self.assertLessEqual(bt["max_drawdown"], 0)

if __name__ == "__main__":
    unittest.main()
