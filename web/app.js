import { DEFAULTS, project, allocation, dca, planTrade, reserveGate } from "./logic.js";

const $ = (id) => document.getElementById(id);
const vnd = (x) => (x == null || isNaN(x) ? "–" : Math.round(x).toLocaleString("vi-VN") + " đ");
const pct = (x, d = 1) => (x == null || isNaN(x) ? "–" : (x * 100).toFixed(d) + "%");
const KEY = "vn-invest-kit:v1";

// ---- DOM helper: always textContent, never innerHTML with user data
function h(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) { if (k === "class") e.className = v; else if (k.startsWith("on")) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v); }
  for (const k of kids.flat()) if (k != null) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}
const field = (label, id, val, type = "number", step = "any") => h("label", {}, label, h("input", { id, type, value: val, step }));
const table = (head, rows) => h("table", {}, h("thead", {}, h("tr", {}, head.map((c) => h("th", {}, c)))), h("tbody", {}, rows.map((r) => h("tr", {}, r.map((c) => h("td", {}, c))))));
const msg = (cls, text) => h("div", { class: "box " + cls }, text);

// ---- state
function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch { return {}; } }
function save(v) { try { localStorage.setItem(KEY, JSON.stringify(v)); } catch { /* ignore */ } }
const saved = load();
const ids = { capital: 10_000_000, monthly: 2_000_000, target: 120_000_000, years: 4, rlow: 5, rbase: 9, rhigh: 13, infl: 3.5, broker: 0.15, minfee: 0 };
for (const [k, d] of Object.entries(ids)) $(k).value = saved[k] ?? d;

function state() {
  const n = (k) => Number($(k).value);
  const s = structuredClone(DEFAULTS);
  s.capital = n("capital"); s.monthly = n("monthly"); s.goal = { target: n("target"), years: n("years") };
  s.ret.low = n("rlow") / 100; s.ret.base = n("rbase") / 100; s.ret.high = n("rhigh") / 100; s.ret.infl = n("infl") / 100;
  s.costs.broker = n("broker") / 100; s.costs.minFee = n("minfee");
  return s;
}
function valid(s) {
  if (!(s.capital >= 0) || !(s.monthly >= 0) || !(s.goal.target > 0) || !(s.goal.years > 0)) return "Vui lòng nhập số hợp lệ cho vốn, góp hằng tháng, mục tiêu, thời hạn.";
  if (!(s.ret.low <= s.ret.base && s.ret.base <= s.ret.high)) return "Lợi suất phải theo thứ tự thấp ≤ cơ sở ≤ cao.";
  return null;
}

// ---- chart (SVG, no deps)
function chart(res, target) {
  const W = 640, H = 260, P = { l: 56, r: 10, t: 10, b: 24 }, series = [["Thấp", res.scen.low.path, "#667085"], ["Cơ sở", res.scen.base.path, "#0b5fff"], ["Cao", res.scen.high.path, "#067647"], ["Sụt giảm", res.stress.path, "#b42318"]];
  const max = Math.max(target, ...series.flatMap((s) => s[1])) * 1.05, n = res.months;
  const x = (i) => P.l + ((W - P.l - P.r) * i) / n, y = (v) => H - P.b - ((H - P.t - P.b) * v) / max;
  const NS = "http://www.w3.org/2000/svg", el = (t, a) => { const e = document.createElementNS(NS, t); for (const [k, v] of Object.entries(a)) e.setAttribute(k, v); return e; };
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Biểu đồ giá trị danh mục theo tháng" });
  for (let g = 0; g <= 4; g++) { const v = (max * g) / 4; svg.append(el("line", { x1: P.l, x2: W - P.r, y1: y(v), y2: y(v), stroke: "currentColor", "stroke-opacity": 0.12 })); const t = el("text", { x: 4, y: y(v) + 4, "font-size": 10, fill: "currentColor", "fill-opacity": 0.6 }); t.textContent = Math.round(v / 1e6) + "tr"; svg.append(t); }
  for (let yr = 0; yr <= n / 12; yr++) { const t = el("text", { x: x(yr * 12), y: H - 6, "font-size": 10, "text-anchor": "middle", fill: "currentColor", "fill-opacity": 0.6 }); t.textContent = yr + "n"; svg.append(t); }
  svg.append(el("line", { x1: P.l, x2: W - P.r, y1: y(target), y2: y(target), stroke: "#b54708", "stroke-dasharray": "5 4" }));
  for (const [, p, c] of series) svg.append(el("polyline", { fill: "none", stroke: c, "stroke-width": 2, points: p.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(" ") }));
  const lg = h("div", { class: "legend" }, series.map(([l, , c]) => h("span", {}, h("i", { style: `background:${c}` }), l)), h("span", {}, h("i", { style: "background:#b54708" }), "Mục tiêu"));
  return h("div", {}, svg, lg);
}

// ---- tabs
function renderGoal(s) {
  const t = $("tab-goal"); t.replaceChildren();
  const err = valid(s); if (err) { t.append(msg("bad", err)); return; }
  const r = project(s), ok = (b) => h("span", { class: b ? "ok" : "bad" }, b ? "Đạt" : "Chưa đạt");
  t.append(h("h2", {}, `Mục tiêu ${vnd(s.goal.target)} sau ${s.goal.years} năm`),
    h("p", {}, `Tổng tiền bạn góp: ${vnd(r.contributed)} (vốn đầu + ${vnd(s.monthly)} × ${r.months} tháng). Danh mục = 20% quỹ dự phòng (lãi tiền gửi) + 80% tài sản rủi ro.`),
    table(["Kịch bản", "Giá trị cuối", "Giá trị thực (trừ lạm phát)", "Mục tiêu", "Mức góp/tháng cần để đạt"],
      [["Thấp", vnd(r.scen.low.final), vnd(r.scen.low.real), ok(r.scen.low.ok), vnd(r.scen.low.need)],
       ["Cơ sở", vnd(r.scen.base.final), vnd(r.scen.base.real), ok(r.scen.base.ok), vnd(r.scen.base.need)],
       ["Cao", vnd(r.scen.high.final), vnd(r.scen.high.real), ok(r.scen.high.ok), vnd(r.scen.high.need)],
       ["Sụt giảm 35% năm 2", vnd(r.stress.final), vnd(r.stress.real), ok(r.stress.ok), "–"]]),
    h("h3", {}, "Mô phỏng ngẫu nhiên (Monte Carlo, biến động 22%/năm)"),
    h("p", {}, `Xác suất đạt mục tiêu ≈ ${pct(r.mc.prob, 0)}. Khoảng giá trị cuối: thấp (P10) ${vnd(r.mc.p10)} · giữa (P50) ${vnd(r.mc.p50)} · cao (P90) ${vnd(r.mc.p90)}.`),
    chart(r, s.goal.target), ...r.warnings.map((w) => msg("warn", w)));
}
function renderAlloc(s, includeFunds = false) {
  const t = $("tab-alloc"); t.replaceChildren();
  const rows = allocation(s, includeFunds).map((a) => [a.label, pct(a.w.reserve, 0) + " · " + vnd(a.amt.reserve), pct(a.w.etf, 0) + " · " + vnd(a.amt.etf), pct(a.w.stock, 0) + " · " + vnd(a.amt.stock),
    includeFunds ? pct(a.w.fund, 0) + " · " + vnd(a.amt.fund) : "–", pct(a.w.sat, 0) + " · " + vnd(a.amt.sat), pct(a.dd, 0)]);
  const cb = h("input", { type: "checkbox", id: "incfunds" }); cb.checked = includeFunds; cb.addEventListener("change", () => renderAlloc(state(), cb.checked));
  t.append(h("h2", {}, "Kịch bản phân bổ minh họa"), h("label", { style: "flex-direction:row;align-items:center;gap:6px" }, cb, "Có dùng quỹ mở/trái phiếu (ngoài VPS)"),
    table(["Hồ sơ", "Dự phòng (cố định)", "ETF (lõi)", "Cổ phiếu nền tảng (lõi)", "Quỹ mở", "Vệ tinh (ngắn hạn)", "Mức sụt giảm tham chiếu"], rows),
    msg("warn", "Với vốn nhỏ, 1 lô 100 cổ phiếu/ETF có thể chiếm gần hết một túi (ví dụ ETF giá 30.000đ ≈ 3 triệu/lô). Hãy dùng tab 'Tích sản' để xem thời điểm đủ tiền mua lô."),
    h("p", { class: "hint" }, "Chỉ là mô hình minh họa theo loại tài sản, không chọn mã cụ thể và không phải tư vấn cá nhân hóa."));
}
function renderDca() {
  const t = $("tab-dca"); t.replaceChildren();
  const rows = [["MÃ_ETF_1", 0.6, 30000, 100], ["MÃ_CP_2", 0.4, 25000, 100]].map((r, i) => h("div", { class: "grid" },
    field("Mã " + (i + 1), `ds${i}`, r[0], "text"), field("Tỷ trọng", `dw${i}`, r[1], "number", "0.05"), field("Giá (VND, ví dụ)", `dp${i}`, r[2]), field("Lô (100 / 1)", `dl${i}`, r[3])));
  const out = h("div");
  t.append(h("h2", {}, "Lịch tích sản: gom tiền đến khi đủ lô"), ...rows, field("Số tháng", "dm", 12),
    h("button", { class: "act", onclick: () => {
      const s = state(), items = [0, 1].map((i) => ({ sym: $(`ds${i}`).value.trim() || `M${i + 1}`, w: Number($(`dw${i}`).value), price: Number($(`dp${i}`).value), lot: Number($(`dl${i}`).value) }));
      out.replaceChildren();
      if (Math.abs(items.reduce((a, b) => a + b.w, 0) - 1) > 1e-6) return out.append(msg("bad", "Tổng tỷ trọng phải bằng 1."));
      if (items.some((i) => !(i.price > 0) || ![1, 100].includes(i.lot))) return out.append(msg("bad", "Giá phải > 0 và lô phải là 1 hoặc 100."));
      const r = dca(s, items, Number($("dm").value));
      out.append(h("p", {}, `Quỹ dự phòng sau kỳ: ${vnd(r.reserve)} · Tổng phí: ${vnd(r.fees)} · Tổng đã mua: ${vnd(r.spent)} · Phí/giá trị: ${pct(r.drag, 2)}`),
        r.events.length ? table(["Tháng", "Mã", "SL", "Giá trị", "Phí", "Phí %"], r.events.map((e) => [e.m, e.sym, e.q, vnd(e.co), vnd(e.f), h("span", { class: e.pct > 0.01 ? "bad" : "" }, pct(e.pct, 2))])) : msg("warn", "Chưa đủ tiền mua lô nào trong kỳ này."),
        h("p", { class: "hint" }, "Tiền chờ mua: " + Object.entries(r.pend).map(([k, v]) => `${k} ${vnd(v)}`).join(" · ")));
    } }, "Tính lịch"), out);
}
function renderTrade() {
  const t = $("tab-trade"); t.replaceChildren(); const s = state(), out = h("div");
  t.append(h("h2", {}, "Kiểm tra kế hoạch lệnh (túi vệ tinh)"), h("div", { class: "grid" },
    field("Tổng tài sản (VND)", "te", s.capital), field("Tiền mặt túi vệ tinh (VND)", "tc", Math.round(s.capital * 0.2)), field("Giá vào", "ten", 15000), field("Giá cắt lỗ", "tst", 13800), field("Giá mục tiêu (tùy chọn)", "ttg", 18000),
    field("Đỉnh túi vệ tinh (tùy chọn)", "tpk", ""), field("Giá trị túi vệ tinh hiện tại (tùy chọn)", "tpv", "")),
    h("button", { class: "act", onclick: () => {
      const v = (id) => ($(id).value === "" ? undefined : Number($(id).value));
      const r = planTrade(s, { equity: v("te"), satCash: v("tc"), entry: v("ten"), stop: v("tst"), target: v("ttg"), satPeak: v("tpk"), satValue: v("tpv") });
      out.replaceChildren();
      if (r.problems.length) r.problems.forEach((p) => out.append(msg("bad", p)));
      if (r.qty) out.append(table(["Khối lượng", "Giá trị mua", "Phí mua", "Lỗ tối đa tại điểm dừng", "Giá hòa vốn", "R:R sau chi phí"], [[r.qty, vnd(r.cost), vnd(r.fee), vnd(r.maxLoss), vnd(r.breakeven), r.rr ? r.rr.toFixed(2) : "–"]]));
      if (r.ok) out.append(msg("ok", "Đạt các kiểm tra kỷ luật. Đây không phải khuyến nghị mua; bạn tự quyết định và tự đặt lệnh."));
    } }, "Kiểm tra"), out, h("p", { class: "hint" }, "Quy tắc: rủi ro 2%/lệnh, trần túi vệ tinh 20% tổng vốn, R:R sau chi phí ≥ 2, dừng khi túi giảm 15% từ đỉnh, chỉ vốn tự có."));
}
function renderReserve() {
  const t = $("tab-reserve"); t.replaceChildren(); const s = state(), out = h("div");
  t.append(h("h2", {}, "Hồ sơ giải ngân quỹ dự phòng"), msg("warn", "Quỹ dự phòng 20% không bao giờ tự động giải ngân. Công cụ chỉ kiểm tra hồ sơ để bạn xem xét."),
    h("div", { class: "grid" }, field("Tổng tài sản", "rt", s.capital), field("Số dư quỹ dự phòng", "rb", Math.round(s.capital * 0.2)), field("Số tiền muốn giải ngân", "ra", ""), field("Giá vào", "re", ""), field("Giá cắt lỗ", "rs", ""), field("Bù lại trong (tháng)", "rr", 3, "number", "1")),
    h("label", {}, "Luận điểm (vì sao, bằng chứng, kỳ vọng)", h("textarea", { id: "rth", rows: 3 })),
    h("div", { class: "grid" }, field("Chất xúc tác (catalyst)", "rc", "", "text"), field("Điều kiện luận điểm sai", "ri", "", "text")),
    h("button", { class: "act", onclick: () => {
      const p = { thesis: $("rth").value, catalyst: $("rc").value, invalidation: $("ri").value, entry: Number($("re").value), stop: Number($("rs").value), amount: Number($("ra").value), replenish: Number($("rr").value) };
      const r = reserveGate(s, Number($("rt").value), Number($("rb").value), p); out.replaceChildren();
      r.fails.forEach((f) => out.append(msg("bad", f))); r.warns.forEach((w) => out.append(msg("warn", w)));
      out.append(msg(r.ok ? "ok" : "bad", r.ok ? "Hồ sơ đủ điều kiện để BẠN xem xét. Cần bạn tự xác nhận rõ ràng; đây không phải khuyến nghị." : "Hồ sơ chưa đạt: giữ nguyên quỹ dự phòng."));
    } }, "Đánh giá hồ sơ"), out);
}
function renderScan() {
  const t = $("tab-scan"); t.replaceChildren(); const out = h("div");
  const fi = h("input", { type: "file", accept: "application/json" });
  fi.addEventListener("change", async () => {
    out.replaceChildren(); const f = fi.files[0]; if (!f) return;
    try {
      const j = JSON.parse(await f.text()), rows = j.rows;
      if (Array.isArray(rows) && rows.length) {
        const cols = Object.keys(rows[0]).filter((k) => !["reasons", "flags"].includes(k));
        out.append(table(cols.concat(["ghi chú"]), rows.map((r) => cols.map((c) => typeof r[c] === "number" ? (Math.abs(r[c]) < 5 && c !== "score" && c !== "rank" ? pct(r[c]) : Math.round(r[c]).toLocaleString("vi-VN")) : String(r[c])).concat([[...(r.reasons || []), ...(r.flags || [])].join("; ")]))));
        if (j.note) out.append(h("p", { class: "hint" }, j.note));
      } else out.append(h("pre", {}, JSON.stringify(j, null, 2).slice(0, 4000)));
    } catch { out.append(msg("bad", "File không phải JSON hợp lệ. Hãy tạo bằng: python -m vn_invest --out scan.json scan")); }
  });
  t.append(h("h2", {}, "Xem kết quả quét/ETF từ Python"), h("p", { class: "hint" }, "Chạy: python -m vn_invest --out scan.json scan  (hoặc etf). Rồi chọn file bên dưới. File được đọc ngay trong trình duyệt, không tải lên đâu cả."), fi, out);
}

// ---- wiring
const RENDER = { goal: () => renderGoal(state()), alloc: () => renderAlloc(state()), dca: renderDca, trade: renderTrade, reserve: renderReserve, scan: renderScan };
const rendered = new Set();
function show(tab) {
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("on", b.dataset.tab === tab));
  document.querySelectorAll(".tab").forEach((s) => (s.hidden = s.id !== "tab-" + tab));
  if (tab === "goal" || tab === "alloc" || !rendered.has(tab)) { RENDER[tab](); rendered.add(tab); }
}
document.querySelectorAll("#tabs button").forEach((b) => b.addEventListener("click", () => show(b.dataset.tab)));
let cur = "goal";
document.querySelectorAll("#tabs button").forEach((b) => b.addEventListener("click", () => (cur = b.dataset.tab)));
document.querySelectorAll("#inputs input").forEach((i) => i.addEventListener("input", () => {
  save(Object.fromEntries(Object.keys(ids).map((k) => [k, $(k).value])));
  rendered.clear(); if (cur === "goal" || cur === "alloc") show(cur);
}));
show("goal");
