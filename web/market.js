// Market analytics in the browser: CSV parsing, weekly scan, ETF ranking, backtest. Pure functions (mirror vn_invest/*.py).
const mulberry = (a) => () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const gauss = (r) => { let u = 0, v = 0; while (!u) u = r(); while (!v) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
const mean = (a) => a.reduce((x, y) => x + y, 0) / (a.length || 1);

// ---------- SAMPLE DATA (synthetic, NOT real market data)
export const SAMPLE_SYMBOLS = [
  { sym: "MAU_CP1", seed: 11, drift: 0.0009, start: 32000 }, { sym: "MAU_CP2", seed: 22, drift: 0.0004, start: 18000 },
  { sym: "MAU_CP3", seed: 33, drift: -0.0002, start: 45000 }, { sym: "MAU_CP4", seed: 44, drift: 0.0006, start: 25000 },
  { sym: "MAU_ETF1", seed: 55, drift: 0.0005, start: 22000, vol: 0.011 }, { sym: "MAU_ETF2", seed: 66, drift: 0.0003, start: 14000, vol: 0.012 },
];
export function sampleSeries({ seed, drift = 0.0004, start = 25000, vol = 0.017 }, days = 900) {
  const r = mulberry(seed), out = []; let p = start;
  const end = new Date(); end.setUTCHours(0, 0, 0, 0);
  const d = new Date(end.getTime() - Math.ceil((days * 7) / 5 + 14) * 86400000);
  while (out.length < days && d <= end) {
    const dow = d.getUTCDay();
    if (dow > 0 && dow < 6) {
      const o = p * (1 + 0.003 * gauss(r)); p *= Math.exp(drift + vol * gauss(r));
      out.push({ date: d.toISOString().slice(0, 10), open: o, high: Math.max(o, p) * (1 + Math.abs(0.006 * gauss(r))), low: Math.min(o, p) * (1 - Math.abs(0.006 * gauss(r))), close: p, volume: Math.floor(300000 + r() * 2700000) });
    }
    d.setUTCDate(d.getUTCDate() + 1);
  }
  return out;
}
export const loadSample = () => Object.fromEntries(SAMPLE_SYMBOLS.map((s) => [s.sym, sampleSeries(s)]));

// ---------- CSV
function parseDate(s) {
  s = String(s).trim().replace(/"/g, "");
  if (/^\d{9,13}$/.test(s)) return new Date(Number(s) * (s.length > 11 ? 1 : 1000)).toISOString().slice(0, 10);
  let m = s.match(/^(\d{4})[-/](\d{1,2})[-/](\d{1,2})/); if (m) return `${m[1]}-${m[2].padStart(2, "0")}-${m[3].padStart(2, "0")}`;
  m = s.match(/^(\d{1,2})[-/](\d{1,2})[-/](\d{4})/); if (m) return `${m[3]}-${m[2].padStart(2, "0")}-${m[1].padStart(2, "0")}`;
  return null;
}
const HEAD = { date: /^(date|time|ngay|ngày|datetime)$/i, open: /^(open|mo|mở|giá mở cửa|gia mo cua)$/i, high: /^(high|cao|cao nhất|cao nhat)$/i, low: /^(low|thap|thấp|thấp nhất|thap nhat)$/i, close: /^(close|dong|đóng|giá đóng cửa|gia dong cua|dong cua|đóng cửa)$/i, volume: /^(volume|vol|kl|khối lượng|khoi luong)$/i };
export function parseCsv(text) {
  const lines = text.replace(/^﻿/, "").split(/\r?\n/).filter((l) => l.trim());
  if (lines.length < 2) throw new Error("File rỗng hoặc thiếu dữ liệu");
  const delim = [",", ";", "\t"].map((d) => [d, lines[0].split(d).length]).sort((a, b) => b[1] - a[1])[0][0];
  const head = lines[0].split(delim).map((h) => h.trim().replace(/"/g, ""));
  const idx = {}; for (const [k, re] of Object.entries(HEAD)) idx[k] = head.findIndex((h) => re.test(h));
  for (const k of ["date", "open", "high", "low", "close"]) if (idx[k] < 0) throw new Error(`Thiếu cột "${k}" (cột tìm thấy: ${head.join(", ")})`);
  const num = (s) => Number(String(s ?? "").replace(/"/g, "").replace(/,/g, ""));
  const rows = [];
  for (const l of lines.slice(1)) {
    const c = l.split(delim), date = parseDate(c[idx.date]);
    const row = { date, open: num(c[idx.open]), high: num(c[idx.high]), low: num(c[idx.low]), close: num(c[idx.close]), volume: idx.volume >= 0 ? num(c[idx.volume]) : 0 };
    if (date && row.close > 0 && isFinite(row.close)) rows.push(row);
  }
  rows.sort((a, b) => (a.date < b.date ? -1 : 1));
  const dedup = rows.filter((r, i) => i === 0 || r.date !== rows[i - 1].date);
  if (dedup.length < 30) throw new Error("Cần ít nhất 30 dòng dữ liệu hợp lệ");
  const med = [...dedup.map((r) => r.close)].sort((a, b) => a - b)[Math.floor(dedup.length / 2)];
  if (med < 1000) for (const r of dedup) { r.open *= 1000; r.high *= 1000; r.low *= 1000; r.close *= 1000; }
  return dedup;
}

// ---------- indicators
export function toWeekly(daily) {
  const m = new Map();
  for (const r of daily) {
    const d = new Date(r.date + "T00:00:00Z"), delta = (5 - d.getUTCDay() + 7) % 7;
    const key = new Date(d.getTime() + delta * 86400000).toISOString().slice(0, 10);
    const w = m.get(key);
    if (!w) m.set(key, { date: key, open: r.open, high: r.high, low: r.low, close: r.close, volume: r.volume });
    else { w.high = Math.max(w.high, r.high); w.low = Math.min(w.low, r.low); w.close = r.close; w.volume += r.volume; }
  }
  return [...m.values()].sort((a, b) => (a.date < b.date ? -1 : 1));
}
export const sma = (a, n) => a.map((_, i) => (i < n - 1 ? NaN : mean(a.slice(i - n + 1, i + 1))));
function ewm(a, alpha) { const o = []; let p = null; for (const x of a) { p = p === null ? x : alpha * x + (1 - alpha) * p; o.push(p); } return o; }
export function rsi(c, n = 14) {
  const d = c.map((x, i) => (i ? x - c[i - 1] : 0)).slice(1);
  const up = ewm(d.map((x) => Math.max(x, 0)), 1 / n), dn = ewm(d.map((x) => Math.max(-x, 0)), 1 / n);
  return [NaN, ...up.map((u, i) => (dn[i] === 0 ? 100 : 100 - 100 / (1 + u / dn[i])))];
}
export function atr(w, n = 14) {
  return ewm(w.map((b, i) => (i === 0 ? b.high - b.low : Math.max(b.high - b.low, Math.abs(b.high - w[i - 1].close), Math.abs(b.low - w[i - 1].close)))), 1 / n);
}
export function maxDrawdown(eq) { let pk = -Infinity, mdd = 0; for (const e of eq) { pk = Math.max(pk, e); mdd = Math.min(mdd, e / pk - 1); } return mdd; }

// ---------- scanner (weekly)
export function metrics(daily) {
  const w = toWeekly(daily); if (w.length < 40) return null;
  const c = w.map((b) => b.close), L = c.length - 1, s10 = sma(c, 10), s30 = sma(c, 30);
  const adv = mean(daily.slice(-20).map((r) => r.close * r.volume));
  const hi26 = Math.max(...w.slice(-26).map((b) => b.high)), hi52 = Math.max(...w.slice(-52).map((b) => b.high));
  const volRatio = w[L].volume / Math.max(mean(w.slice(L - 10, L).map((b) => b.volume)), 1);
  return { close: c[L], adv, ret4: c[L] / c[L - 4] - 1, ret12: c[L] / c[L - 12] - 1, ret26: c[L] / c[L - 26] - 1, rsi: rsi(c)[L], atrPct: atr(w)[L] / c[L],
    trendUp: c[L] > s10[L] && s10[L] > s30[L], dist26: c[L] / hi26 - 1, volRatio, dd52: c[L] / hi52 - 1, aboveMa30: c[L] > s30[L],
    volAnn: stdev(c.slice(-53).map((x, i, a) => (i ? x / a[i - 1] - 1 : NaN)).slice(1)) * Math.sqrt(52), mdd1y: maxDrawdown(c.slice(-52)) };
}
const stdev = (a) => { const m = mean(a); return Math.sqrt(mean(a.map((x) => (x - m) ** 2))); };
export function score(m, minAdv) {
  if (m.adv < minAdv) return [-1, ["Thanh khoản thấp hơn ngưỡng"]];
  let s = 0; const why = [];
  if (m.trendUp) { s += 2; why.push("Giá > MA10 tuần > MA30 tuần"); }
  if (m.ret12 > 0.05) { s += 1; why.push(`Động lượng 12 tuần ${(m.ret12 * 100).toFixed(1)}%`); }
  if (m.ret26 > 0.10) { s += 1; why.push(`Động lượng 26 tuần ${(m.ret26 * 100).toFixed(1)}%`); }
  if (m.dist26 > -0.03) { s += 1; why.push("Gần đỉnh 26 tuần"); }
  if (m.volRatio > 1.3 && m.dist26 > -0.05) { s += 1; why.push("Khối lượng tuần tăng so với trung bình"); }
  if (m.rsi > 75) { s -= 1; why.push("RSI tuần quá cao (rủi ro mua đuổi)"); }
  if (m.atrPct > 0.08) { s -= 1; why.push("Biến động tuần lớn (ATR% cao)"); }
  return [s, why];
}
export function scan(map, minAdv) {
  const rows = [], errors = {};
  for (const [sym, d] of Object.entries(map)) {
    const m = metrics(d); if (!m) { errors[sym] = "Không đủ dữ liệu (cần ≥ 40 tuần)"; continue; }
    const [s, why] = score(m, minAdv); rows.push({ sym, score: s, why, ...m });
  }
  rows.sort((a, b) => b.score - a.score); return { rows, errors };
}
export function etfRank(map) {
  const rows = [], errors = {};
  for (const [sym, d] of Object.entries(map)) {
    const m = metrics(d); if (!m) { errors[sym] = "Không đủ dữ liệu (cần ≥ 40 tuần)"; continue; }
    rows.push({ sym, ...m, flags: m.aboveMa30 ? [] : ["Dưới MA30 tuần: xu hướng yếu"] });
  }
  rows.sort((a, b) => (b.aboveMa30 - a.aboveMa30) || (b.ret26 - a.ret26)); rows.forEach((r, i) => (r.rank = i + 1)); return { rows, errors };
}

// ---------- backtest (weekly top-N, own capital only, costs included)
export function backtest(map, { capital, topN = 2, stopPct = 0.08, lot = 100, costs }) {
  const syms = Object.keys(map), W = Object.fromEntries(syms.map((s) => [s, new Map(toWeekly(map[s]).map((b) => [b.date, b]))]));
  const dates = [...W[syms[0]].keys()].filter((d) => syms.every((s) => W[s].has(d))).sort();
  if (dates.length < 60) throw new Error("Không đủ dữ liệu chung giữa các mã (cần ≥ 60 tuần trùng nhau)");
  const bars = Object.fromEntries(syms.map((s) => [s, dates.map((d) => W[s].get(d))]));
  const feat = Object.fromEntries(syms.map((s) => { const c = bars[s].map((b) => b.close), s10 = sma(c, 10), s30 = sma(c, 30); return [s, { trend: c.map((x, i) => x > s10[i] && s10[i] > s30[i]), mom: c.map((x, i) => (i >= 12 ? x / c[i - 12] - 1 : NaN)) }]; }));
  const fee = (g) => Math.max(g * costs.broker, costs.minFee), slip = costs.slip;
  const buyCost = (px, q) => px * q + fee(px * q), sellNet = (px, q) => px * q - fee(px * q) - px * q * costs.tax;
  let cash = capital, pos = {}, fees = 0; const eq = [], trades = [];
  for (let i = 30; i < dates.length - 1; i++) {
    const n = i + 1;
    for (const s of Object.keys(pos)) {
      const b = bars[s][i], p = pos[s];
      if (b.low <= p.stop && i > p.entry) { const px = Math.min(b.open, p.stop) * (1 - slip); const net = sellNet(px, p.qty); cash += net; fees += fee(px * p.qty) + px * p.qty * costs.tax; trades.push(net - p.cost); delete pos[s]; }
    }
    const cand = syms.filter((s) => feat[s].trend[i] && feat[s].mom[i] > 0).sort((a, b) => feat[b].mom[i] - feat[a].mom[i]).slice(0, topN);
    for (const s of Object.keys(pos)) if (!cand.includes(s)) { const px = bars[s][n].open * (1 - slip); const net = sellNet(px, pos[s].qty); cash += net; fees += fee(px * pos[s].qty) + px * pos[s].qty * costs.tax; trades.push(net - pos[s].cost); delete pos[s]; }
    let slots = topN - Object.keys(pos).length;
    for (const s of cand.filter((x) => !pos[x]).slice(0, Math.max(slots, 0))) {
      const px = bars[s][n].open * (1 + slip), q = Math.floor(cash / Math.max(slots, 1) / (px * (1 + costs.broker)) / lot) * lot;
      if (q >= lot) { const cost = buyCost(px, q); if (cost <= cash) { cash -= cost; fees += fee(px * q); pos[s] = { qty: q, cost, stop: px * (1 - stopPct), entry: n }; slots--; } }
    }
    eq.push(cash + Object.entries(pos).reduce((a, [s, p]) => a + p.qty * bars[s][n].close, 0));
  }
  const yrs = eq.length / 52, last = eq.at(-1), wins = trades.filter((x) => x > 0), loss = trades.filter((x) => x <= 0).map((x) => -x);
  const bh = mean(syms.map((s) => bars[s][dates.length - 1].close / bars[s][30].close));
  return { weeks: eq.length, final: last, total: last / capital - 1, cagr: (last / capital) ** (1 / yrs) - 1, mdd: maxDrawdown(eq), trades: trades.length,
    winRate: trades.length ? wins.length / trades.length : null, pf: loss.length ? wins.reduce((a, b) => a + b, 0) / loss.reduce((a, b) => a + b, 0) : null,
    fees, bench: bh - 1, curve: eq };
}
