// Pure functions - mirror vn_invest/*.py. No DOM access.
export const DEFAULTS = {
  capital: 10_000_000, monthly: 2_000_000, reserve: 0.20,
  goal: { target: 120_000_000, years: 4 },
  ret: { low: 0.05, base: 0.09, high: 0.13, vol: 0.22, cash: 0.045, infl: 0.035, stressDD: 0.35, stressYear: 2 },
  costs: { broker: 0.0015, tax: 0.001, slip: 0.002, minFee: 0 },
  risk: { perTrade: 0.02, stopPct: 0.08, minRR: 2, satMax: 0.20, satPause: 0.15 },
  gate: { maxSingle: 0.25, maxLoss: 0.01, minThesis: 60 },
};
export const PROFILES = {
  conservative: { label: "Thận trọng", etf: 0.40, stock: 0.10, fund: 0.20, sat: 0.10, dd: 0.15 },
  balanced: { label: "Cân bằng", etf: 0.35, stock: 0.20, fund: 0.10, sat: 0.15, dd: 0.25 },
  growth: { label: "Tăng trưởng", etf: 0.30, stock: 0.30, fund: 0.00, sat: 0.20, dd: 0.35 },
};
const rm = (a) => (1 + a) ** (1 / 12) - 1;
export const blend = (s, risky) => s.reserve * s.ret.cash + (1 - s.reserve) * risky;

export function deterministic(s, risky, months, stress = false) {
  const m = rm(blend(s, risky)); let v = s.capital; const path = [v];
  for (let i = 1; i <= months; i++) {
    v *= 1 + m;
    if (stress && i === s.ret.stressYear * 12) v -= v * (1 - s.reserve) * s.ret.stressDD;
    v += s.monthly; path.push(v);
  }
  return path;
}
export function requiredMonthly(s, risky, months, target) {
  const m = rm(blend(s, risky)), G = (1 + m) ** months;
  return Math.max(((target - s.capital * G) * m) / (G - 1), 0);
}
function mulberry(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function gauss(r) { let u = 0, v = 0; while (!u) u = r(); while (!v) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
export function monteCarlo(s, months, n = 3000, seed = 7) {
  const r = mulberry(seed), sig = s.ret.vol / Math.sqrt(12), mu = Math.log(1 + s.ret.base) / 12 - 0.5 * sig * sig, cash = 1 + rm(s.ret.cash);
  const fin = [];
  for (let i = 0; i < n; i++) { let v = s.capital; for (let m = 0; m < months; m++) v = v * (s.reserve * cash + (1 - s.reserve) * Math.exp(mu + sig * gauss(r))) + s.monthly; fin.push(v); }
  fin.sort((a, b) => a - b); const q = (p) => fin[Math.floor(p * (n - 1))];
  return { p10: q(0.1), p50: q(0.5), p90: q(0.9), prob: fin.filter((x) => x >= s.goal.target).length / n };
}
export function project(s) {
  const months = Math.round(s.goal.years * 12), defl = (1 + s.ret.infl) ** s.goal.years, out = { months, scen: {}, warnings: [] };
  out.contributed = s.capital + s.monthly * months;
  for (const k of ["low", "base", "high"]) {
    const path = deterministic(s, s.ret[k], months), fv = path.at(-1);
    out.scen[k] = { path, final: fv, real: fv / defl, ok: fv >= s.goal.target, need: requiredMonthly(s, s.ret[k], months, s.goal.target) };
  }
  const sp = deterministic(s, s.ret.base, months, true); out.stress = { path: sp, final: sp.at(-1), real: sp.at(-1) / defl, ok: sp.at(-1) >= s.goal.target };
  out.mc = monteCarlo(s, months);
  if (s.goal.years < 3) out.warnings.push("Mục tiêu dưới 3 năm: không nên để tiền cần dùng sớm vào cổ phiếu/ETF.");
  out.warnings.push("Lợi suất và biến động chỉ là giả định minh họa; thực tế có thể thấp hơn, kể cả âm.");
  return out;
}
export function allocation(s, includeFunds = false) {
  return Object.entries(PROFILES).map(([key, p]) => {
    const w = { reserve: s.reserve, etf: p.etf + (includeFunds ? 0 : p.fund), stock: p.stock, fund: includeFunds ? p.fund : 0, sat: p.sat };
    const amt = Object.fromEntries(Object.entries(w).map(([k, v]) => [k, Math.round(s.capital * v)]));
    return { key, label: p.label, w, amt, dd: p.dd };
  });
}
export const floorLot = (q, lot = 100) => Math.floor(q / lot) * lot;
export function dca(s, items, months) {
  const c = s.costs, pend = {}; let reserve = s.capital * s.reserve, fees = 0, spent = 0; const events = [];
  for (const i of items) pend[i.sym] = s.capital * (1 - s.reserve) * i.w;
  for (let m = 1; m <= months; m++) {
    reserve += s.monthly * s.reserve;
    for (const i of items) {
      pend[i.sym] += s.monthly * (1 - s.reserve) * i.w;
      let q = i.lot > 1 ? floorLot(pend[i.sym] / (i.price * (1 + c.broker)), i.lot) : Math.floor(pend[i.sym] / i.price);
      const cost = (qq) => { const g = qq * i.price, f = Math.max(g * c.broker, c.minFee); return [g + f, f]; };
      while (q > 0 && cost(q)[0] > pend[i.sym]) q -= i.lot;
      if (q > 0) { const [co, f] = cost(q); pend[i.sym] -= co; fees += f; spent += co; events.push({ m, sym: i.sym, q, co, f, pct: f / co }); }
    }
  }
  return { events, pend, reserve, fees, spent, drag: spent ? fees / spent : null };
}
export function planTrade(s, { equity, satCash, entry, stop, target, satPeak, satValue }) {
  const c = s.costs, r = s.risk, problems = [];
  if (stop >= entry) problems.push("Giá cắt lỗ phải thấp hơn giá vào (chỉ mua, không bán khống).");
  if (satPeak && satValue != null && satValue / satPeak - 1 <= -r.satPause) problems.push(`Túi vệ tinh giảm ≥ ${r.satPause * 100}% từ đỉnh: tạm dừng mở lệnh mới.`);
  if (problems.length) return { ok: false, problems };
  const rt = 2 * c.broker + c.tax + 2 * c.slip, perShare = entry - stop + entry * rt;
  const byRisk = (equity * r.perTrade) / perShare, byCash = Math.min(satCash, equity * r.satMax) / (entry * (1 + c.broker + c.slip));
  const qty = floorLot(Math.min(byRisk, byCash));
  if (qty < 100) return { ok: false, problems: [`Không đủ vốn/rủi ro cho 1 lô 100 cp: cần ≥ ${Math.round(entry * 100 * (1 + c.broker)).toLocaleString("vi-VN")} VND; rủi ro 1 lô ≈ ${Math.round(perShare * 100).toLocaleString("vi-VN")} VND (hạn mức ${Math.round(equity * r.perTrade).toLocaleString("vi-VN")}).`] };
  const gross = qty * entry, fee = Math.max(gross * c.broker, c.minFee), out = { ok: true, qty, cost: gross + fee, fee, maxLoss: qty * (entry - stop) + qty * entry * rt, breakeven: (entry * (1 + c.broker)) / (1 - c.broker - c.tax), problems: [] };
  if (target) { out.rr = (target - entry - entry * rt) / (entry - stop); if (out.rr < r.minRR) { out.ok = false; out.problems.push(`R:R sau chi phí = ${out.rr.toFixed(2)} < ${r.minRR}: không đạt tiêu chuẩn.`); } }
  return out;
}
export function reserveGate(s, total, reserveBal, p) {
  const g = s.gate, fails = [], warns = [];
  for (const k of ["thesis", "catalyst", "invalidation", "entry", "stop", "amount", "replenish"]) if (!p[k]) fails.push(`Thiếu trường bắt buộc: ${k}`);
  if (fails.length) return { ok: false, fails, warns };
  if (p.thesis.trim().length < g.minThesis) fails.push(`Luận điểm quá sơ sài (< ${g.minThesis} ký tự).`);
  const cap = reserveBal * g.maxSingle; if (p.amount > cap) fails.push(`Vượt trần ${g.maxSingle * 100}% quỹ dự phòng (${Math.round(cap).toLocaleString("vi-VN")} VND).`);
  if (p.stop >= p.entry) fails.push("Giá cắt lỗ phải thấp hơn giá vào.");
  else { const loss = (p.amount * (p.entry - p.stop)) / p.entry; if (loss > total * g.maxLoss) fails.push(`Lỗ tại điểm dừng ${Math.round(loss).toLocaleString("vi-VN")} VND vượt ${g.maxLoss * 100}% tổng tài sản.`); }
  const after = (reserveBal - p.amount) / total; if (after < 0.10) fails.push("Quỹ dự phòng sau giải ngân dưới 10% tổng tài sản.");
  warns.push(`Sau giải ngân quỹ dự phòng còn ${(after * 100).toFixed(1)}% (mục tiêu cố định 20%); cần kế hoạch bù trong ${p.replenish} tháng.`);
  return { ok: !fails.length, fails, warns };
}
