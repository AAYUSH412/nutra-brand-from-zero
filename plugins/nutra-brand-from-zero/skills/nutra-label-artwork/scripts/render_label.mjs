#!/usr/bin/env node
// Render label-content.json into a print PDF with the user's own Chrome, measuring as it goes.
//
//   node scripts/render_label.mjs out/label-content.json --tokens assets/tokens.example.json --out out/
//   node scripts/render_label.mjs ... --draft        # render even with blockers, watermarked DRAFT
//   CHROME_PATH=/path/to/chrome node scripts/render_label.mjs ...
//
// Node 22+ (built-in WebSocket), no npm packages. Writes label.html, label.pdf, preview.png and
// render-report.json. Refuses to write label.pdf if a check fails (unless --draft).
// Checks run on the painted geometry, never on containers: cap height of every text run vs the
// minimum letter height, whole-CSS-pixel leading, panel overflow, text inside the safe area,
// veg mark square (rect + stroke) and circle sizes, category word bold + caps on the front panel.
// After printing, the PDF bytes are scanned for Type3 fonts (printers cannot edit them).

import { spawn } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const args = process.argv.slice(2);
const opt = (name, d) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : d; };
const contentPath = args.find((a) => !a.startsWith("--") && args[args.indexOf(a) - 1] !== "--tokens" && args[args.indexOf(a) - 1] !== "--out");
if (!contentPath) { console.error("usage: node render_label.mjs label-content.json [--tokens t.json] [--out dir] [--draft]"); process.exit(2); }
const outDir = resolve(opt("--out", "out"));
const draft = args.includes("--draft");
const content = JSON.parse(readFileSync(contentPath, "utf8"));
const tokens = Object.assign({
  font: "Helvetica, Arial, sans-serif", fontFaces: [],
  ink: "#1a1a1a", muted: "#555555", accent: "#0b5cad", band: "#0b5cad", paper: "#ffffff",
  panels: [0.34, 0.32, 0.34], safe_mm: 2, small_pt: 4.5, small_lh_pt: 6, body_pt: 5.25, body_lh_pt: 6.75,
}, opt("--tokens") ? JSON.parse(readFileSync(opt("--tokens"), "utf8")) : {});

const L = content.geometry?.label;
if (!L || !L.trim_width_mm || !L.trim_height_mm) { console.error("label-content.json has no geometry.label (trim_width_mm, trim_height_mm). Add package.label to the spec."); process.exit(2); }
const bleed = L.bleed_mm ?? 3, marks = 8;
const pageW = L.trim_width_mm + 2 * (bleed + marks), pageH = L.trim_height_mm + 2 * (bleed + marks);
const blockers = (content.findings || []).filter((f) => f.severity === "block");
if (blockers.length && !draft) {
  console.error(`label-content.json has ${blockers.length} blocker(s). Fix them, or pass --draft for a watermarked proof:`);
  for (const b of blockers) console.error(" - " + b.message);
  process.exit(1);
}

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const sup = (s) => esc(s).replace(/®/g, '<sup class="r">®</sup>').replace(/™/g, '<sup class="r">™</sup>');
const veg = content.geometry.veg_mark_min || { circle_mm: 3, square_mm: 6 };
// viewBox in tenths of a mm, artwork inset 2 units from every edge (no clipping at the boundary)
const sq = Math.ceil(veg.square_mm * 10 + 1), vb = sq + 4, stroke = Math.max(3, Math.round(sq * 0.062 * 100) / 100);
const rectXY = 2 + stroke / 2, rectWH = sq - stroke, r = Math.ceil(veg.circle_mm * 10 + 1) / 2;
const isVeg = content.front.veg !== false;
const vegSvg = isVeg
  ? `<svg class="veg" viewBox="0 0 ${vb} ${vb}" style="width:${vb / 10}mm;height:${vb / 10}mm" role="img" aria-label="Vegetarian">
       <rect id="veg-sq" x="${rectXY}" y="${rectXY}" width="${rectWH}" height="${rectWH}" rx="${sq * 0.1}" fill="none" stroke="#007A00" stroke-width="${stroke}"/>
       <circle id="veg-ci" cx="${vb / 2}" cy="${vb / 2}" r="${r}" fill="#007A00"/></svg>`
  : `<svg class="veg" viewBox="0 0 ${vb} ${vb}" style="width:${vb / 10}mm;height:${vb / 10}mm" role="img" aria-label="Non-vegetarian">
       <rect id="veg-sq" x="${rectXY}" y="${rectXY}" width="${rectWH}" height="${rectWH}" rx="${sq * 0.1}" fill="none" stroke="#7B3F00" stroke-width="${stroke}"/>
       <polygon id="veg-ci" points="${vb / 2},${vb / 2 - r} ${vb / 2 + r},${vb / 2 + r * 0.8} ${vb / 2 - r},${vb / 2 + r * 0.8}" fill="#7B3F00"/></svg>`;

const c = content;
const compRows = c.composition.rows.map((x) => `<tr><td>${sup(x.line)}</td><td class="n">${esc(x.amount ?? "MISSING")}</td><td class="n">${x.rda_pct ?? (x.kind === "nutrient" ? "MISSING" : "†")}</td></tr>`).join("");
const nutRows = (c.nutrition.rows || []).map((x) => `<tr><td>${esc(x.nutrient)} (${esc(x.unit)})</td><td class="n">${x.per_100g ?? "-"}</td><td class="n">${x.per_serve ?? "-"}</td><td class="n">${x.rda_pct_per_serve ?? "-"}</td></tr>`).join("");
const statements = c.statements.map((s) => `<li class="${s.style || ""}">${esc(s.text)}</li>`).join("");
const cautions = c.cautions.map((s) => `<li>${esc(s)}</li>`).join("");
const parties = c.parties.map((p) => `<p class="who"><b>${esc(p.role)}:</b> ${sup(p.name)}, ${esc(p.address)}. ${esc(p.licence_line)}</p>`).join("");
const faces = (tokens.fontFaces || []).map((f) => `@font-face{font-family:"${f.family}";src:url("${pathToFileURL(resolve(f.file))}");font-weight:${f.weight || 400};font-style:${f.style || "normal"}}`).join("\n");
const [pl, pf, pr] = tokens.panels;

const html = `<!doctype html><html><head><meta charset="utf-8"><title>${esc(c.front.name)}</title><style>
${faces}
@page { size: ${pageW}mm ${pageH}mm; margin: 0 }
* { box-sizing: border-box; margin: 0; padding: 0 }
html, body { width: ${pageW}mm; height: ${pageH}mm; background: #fff }
body { font-family: ${tokens.font}; color: ${tokens.ink}; -webkit-print-color-adjust: exact; print-color-adjust: exact }
.sheet { position: relative; width: ${pageW}mm; height: ${pageH}mm }
.bleed { position: absolute; left: ${marks}mm; top: ${marks}mm; width: ${L.trim_width_mm + 2 * bleed}mm; height: ${L.trim_height_mm + 2 * bleed}mm; background: ${tokens.paper} }
.bleed .band { position: absolute; left: 0; right: 0; top: 0; height: ${bleed + 1.2}mm; background: ${tokens.band} }
.label { position: absolute; left: ${marks + bleed}mm; top: ${marks + bleed}mm; width: ${L.trim_width_mm}mm; height: ${L.trim_height_mm}mm;
  display: grid; grid-template-columns: ${pl}fr ${pf}fr ${pr}fr; grid-template-rows: 100% }
.panel { padding: ${tokens.safe_mm + 0.6}mm ${tokens.safe_mm + 0.4}mm ${tokens.safe_mm}mm; overflow: hidden; display: flex; flex-direction: column; gap: 0.8mm }
.panel + .panel { border-left: 0.15mm solid #d9d9d9 }
.front { text-align: center; justify-content: center; align-items: center }
.brand { font-size: 12pt; line-height: 15pt; font-weight: 700; letter-spacing: -0.01em; color: ${tokens.accent} }
.fancy { font-size: 9pt; line-height: 12pt; font-weight: 700 }
.name { font-size: ${tokens.body_pt}pt; line-height: ${tokens.body_lh_pt}pt }
.cat { font-size: 6pt; line-height: 8.25pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em; border: 0.2mm solid ${tokens.ink}; padding: 0 1.2mm }
.target, .net { font-size: ${tokens.body_pt}pt; line-height: ${tokens.body_lh_pt}pt }
.net { font-weight: 700 }
h3 { font-size: ${tokens.body_pt}pt; line-height: ${tokens.body_lh_pt}pt; font-weight: 700 }
table { width: 100%; border-collapse: collapse }
td, th { font-size: ${tokens.small_pt}pt; line-height: ${tokens.small_lh_pt}pt; padding: 0 0.4mm; border-bottom: 0.1mm solid #e3e3e3; vertical-align: top; text-align: left; font-weight: 400 }
th { font-weight: 700 }
td.n, th.n { text-align: right; white-space: nowrap }
p, li { font-size: ${tokens.small_pt}pt; line-height: ${tokens.small_lh_pt}pt }
ul { list-style: none }
li.caps-bold { font-weight: 700; text-transform: uppercase }
li.bold { font-weight: 700 }
.who b { font-weight: 700 }
.logo { display: inline-block; border: 0.15mm dashed ${tokens.muted}; padding: 0 0.8mm; font-size: ${tokens.small_pt}pt; line-height: ${tokens.small_lh_pt}pt; color: ${tokens.muted} }
.foot { margin-top: auto }
sup.r { font-size: 0.66em; line-height: 0; vertical-align: super }
.crop { position: absolute; background: #000 }
.draft { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font: 700 28pt/30pt Helvetica, Arial, sans-serif; color: rgba(220,0,0,0.28); transform: rotate(-12deg); pointer-events: none }
</style></head><body><div class="sheet">
<div class="bleed"><div class="band"></div></div>
${cropMarks()}
<div class="label" id="label">
  <section class="panel left" id="p-left">
    <h3>${esc(c.composition.serving_label)}</h3>
    <table><thead><tr><th>Composition</th><th class="n">Amount</th><th class="n">%RDA${c.composition.rows.some((x) => x.kind === "nutrient") ? "*" : ""}</th></tr></thead><tbody>${compRows}</tbody></table>
    <p>${c.composition.rows.some((x) => x.kind === "nutrient") ? `* ${esc(c.composition.rda_heading || "MISSING: %RDA basis")} · ` : ""}† RDA not established</p>
    ${c.nutrition.required || nutRows ? `<h3>Nutritional information</h3>
    <table><thead><tr><th></th><th class="n">per 100 g</th><th class="n">per serve</th><th class="n">%RDA/serve</th></tr></thead><tbody>${nutRows}</tbody></table>
    <p>${esc(c.nutrition.basis_heading)}. Servings per pack: ${esc(c.nutrition.servings_per_pack)}. Serve: ${esc(c.nutrition.serving)}</p>` : ""}
  </section>
  <section class="panel front" id="p-front">
    <div class="brand">${esc(c.front.brand)}${c.front.brand_symbol ? `<sup class="r">${esc(c.front.brand_symbol)}</sup>` : ""}</div>
    ${c.front.fancy_name ? `<div class="fancy">${sup(c.front.fancy_name)}</div>` : ""}
    <div class="name">${sup(c.front.name)}</div>
    <div class="cat" id="cat">${esc(c.front.category_word)}</div>
    ${c.front.target ? `<div class="target">${esc(c.front.target)}</div>` : ""}
    ${vegSvg}
    <div class="net">${esc(c.front.net_quantity)}</div>
  </section>
  <section class="panel right" id="p-right">
    <p>${sup(c.ingredients_list)}</p>
    ${c.allergens.map((a) => `<p><b>${esc(a)}</b></p>`).join("")}
    <ul>${statements}</ul>
    ${cautions ? `<ul>${cautions}</ul>` : ""}
    ${c.storage ? `<p>${esc(c.storage)}</p>` : ""}
    ${parties}
    ${c.trademark_lines.map((t) => `<p>${esc(t)}</p>`).join("")}
    <div class="foot">
      <p><span class="logo">FSSAI logo</span> Lic. No. ${esc(c.fssai_logo.licence || "MISSING")}</p>
      <p>${esc(c.legal_metrology.mrp)} · Unit sale price ${esc(c.legal_metrology.unit_sale_price)}</p>
      <p>Batch ${esc(c.batch.batch)} · Mfg ${esc(c.batch.mfg)} · Exp ${esc(c.batch.exp)}</p>
      <p>${esc(c.legal_metrology.consumer_care)}</p>
    </div>
  </section>
</div>
${draft ? '<div class="draft">DRAFT · NOT FOR PRINT</div>' : ""}
</div></body></html>`;

function cropMarks() {
  const len = 5, gap = 1, w = 0.25, x0 = marks + bleed, y0 = marks + bleed, x1 = x0 + L.trim_width_mm, y1 = y0 + L.trim_height_mm;
  const h = (x, y, dir) => `<div class="crop" style="left:${dir < 0 ? x - gap - len - bleed : x + gap + bleed}mm;top:${y - w / 2}mm;width:${len}mm;height:${w}mm"></div>`;
  const v = (x, y, dir) => `<div class="crop" style="left:${x - w / 2}mm;top:${dir < 0 ? y - gap - len - bleed : y + gap + bleed}mm;width:${w}mm;height:${len}mm"></div>`;
  return [h(x0, y0, -1), v(x0, y0, -1), h(x1, y0, 1), v(x1, y0, -1), h(x0, y1, -1), v(x0, y1, 1), h(x1, y1, 1), v(x1, y1, 1)].join("");
}

// ------------------------------------------------------------------ Chrome over CDP
function chromePath() {
  const c = [process.env.CHROME_PATH, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium", "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium", "/usr/bin/chromium-browser", "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"].filter(Boolean);
  return c.find((p) => existsSync(p));
}

async function withChrome(fn) {
  const bin = chromePath();
  if (!bin) throw new Error("Chrome/Chromium not found. Set CHROME_PATH.");
  if (typeof WebSocket === "undefined") throw new Error("This Node has no built-in WebSocket. Use Node 22 or newer.");
  const profile = mkdtempSync(join(tmpdir(), "nbfz-chrome-"));
  const proc = spawn(bin, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run",
    "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
  try {
    const wsUrl = await new Promise((ok, bad) => {
      let buf = ""; const t = setTimeout(() => bad(new Error("Chrome did not start")), 20000);
      proc.stderr.on("data", (d) => { buf += d; const m = buf.match(/DevTools listening on (ws:\/\/\S+)/); if (m) { clearTimeout(t); ok(m[1]); } });
      proc.on("exit", () => bad(new Error("Chrome exited early")));
    });
    const ws = new WebSocket(wsUrl);
    await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = bad; });
    let id = 0; const pending = new Map(); const waiters = [];
    ws.onmessage = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.bad(new Error(m.error.message)) : p.ok(m.result); }
      else if (m.method) for (const w of waiters.splice(0)) w(m);
    };
    const send = (method, params = {}, sessionId) => new Promise((ok, bad) => { const i = ++id; pending.set(i, { ok, bad }); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
    const waitFor = (method) => new Promise((ok) => { const w = (m) => (m.method === method ? ok(m) : waiters.push(w)); waiters.push(w); });
    const { targetId } = await send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
    const s = (m, p) => send(m, p, sessionId);
    await s("Page.enable");
    return await fn({ s, waitFor });
  } finally {
    proc.kill("SIGKILL");
    try { rmSync(profile, { recursive: true, force: true }); } catch {}
  }
}

const MEASURE = (minLetterMm, safeMm, square, circle) => `(async () => {
  await document.fonts.ready;
  const PX_MM = 25.4 / 96, out = { checks: [], text: [] };
  const fail = (code, msg) => out.checks.push({ ok: false, code, msg });
  const pass = (code, msg) => out.checks.push({ ok: true, code, msg });
  const cv = document.createElement("canvas").getContext("2d"), capCache = {};
  const cap = (cs) => { const k = cs.fontWeight + " " + cs.fontFamily; if (!(k in capCache)) { cv.font = cs.fontWeight + " 100px " + cs.fontFamily; capCache[k] = cv.measureText("H").actualBoundingBoxAscent / 100; } return capCache[k]; };
  const label = document.getElementById("label").getBoundingClientRect(), safe = ${safeMm} / PX_MM;
  const walker = document.createTreeWalker(document.getElementById("label"), NodeFilter.SHOW_TEXT);
  let minCap = 99, badLead = 0, outside = 0;
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.textContent.trim()) continue;
    const el = n.parentElement; if (el.closest("sup.r")) continue;
    const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize), capMm = fs * cap(cs) * PX_MM;
    minCap = Math.min(minCap, capMm);
    const lh = cs.lineHeight === "normal" ? NaN : parseFloat(cs.lineHeight);
    if (!(Math.abs(lh - Math.round(lh)) < 0.02)) badLead++;
    const range = document.createRange(); range.selectNodeContents(n);
    for (const r of range.getClientRects()) if (r.left < label.left + safe - 0.5 || r.right > label.right - safe + 0.5 || r.top < label.top + safe - 0.5 || r.bottom > label.bottom - safe + 0.5) { outside++; break; }
    if (capMm < ${minLetterMm} - 0.005) out.text.push({ text: n.textContent.trim().slice(0, 40), cap_mm: +capMm.toFixed(3) });
  }
  minCap < ${minLetterMm} - 0.005 ? fail("letter-height", "smallest cap height " + minCap.toFixed(3) + " mm < " + ${minLetterMm} + " mm (" + out.text.length + " runs)") : pass("letter-height", "smallest cap height " + minCap.toFixed(3) + " mm");
  badLead ? fail("leading", badLead + " text runs with a non-whole-pixel line-height (set line-height in pt, multiples of 0.75pt)") : pass("leading", "all line-heights are whole CSS pixels");
  outside ? fail("safe-area", outside + " text runs cross the " + ${safeMm} + " mm safe area inside the trim") : pass("safe-area", "all text inside the safe area");
  for (const p of document.querySelectorAll(".panel")) p.scrollHeight > p.clientHeight + 0.5 ? fail("overflow", p.id + " overflows by " + ((p.scrollHeight - p.clientHeight) * PX_MM).toFixed(2) + " mm") : pass("overflow", p.id + " fits");
  const svg = document.querySelector("svg.veg");
  if (svg) {
    const scale = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
    const sq = document.getElementById("veg-sq"), ci = document.getElementById("veg-ci");
    const sqMm = (sq.getBBox().width + parseFloat(sq.getAttribute("stroke-width"))) * scale * PX_MM;
    const ciMm = ci.getBBox().width * scale * PX_MM;
    sqMm + 0.001 >= ${square} ? pass("veg-square", "square " + sqMm.toFixed(3) + " mm ≥ " + ${square}) : fail("veg-square", "square " + sqMm.toFixed(3) + " mm < " + ${square} + " mm");
    ciMm + 0.001 >= ${circle} ? pass("veg-circle", "circle " + ciMm.toFixed(3) + " mm ≥ " + ${circle}) : fail("veg-circle", "circle " + ciMm.toFixed(3) + " mm < " + ${circle} + " mm");
    svg.closest("#p-front") ? pass("veg-front", "veg mark on the front panel") : fail("veg-front", "veg mark is not on the front panel");
  } else fail("veg-mark", "no veg/non-veg mark");
  const cat = document.getElementById("cat"), ccs = getComputedStyle(cat);
  (parseInt(ccs.fontWeight) >= 700 && (ccs.textTransform === "uppercase" || cat.textContent === cat.textContent.toUpperCase()) && cat.closest("#p-front"))
    ? pass("category-word", "category word bold, capitals, front panel") : fail("category-word", "category word must be bold capitals on the front panel");
  return out;
})()`;

(async () => {
  mkdirSync(outDir, { recursive: true });
  const htmlPath = join(outDir, "label.html");
  writeFileSync(htmlPath, html);
  const report = { input: resolve(contentPath), draft, page_mm: [pageW, pageH], trim_mm: [L.trim_width_mm, L.trim_height_mm], bleed_mm: bleed, checks: [] };
  await withChrome(async ({ s, waitFor }) => {
    const loaded = waitFor("Page.loadEventFired");
    await s("Page.navigate", { url: pathToFileURL(htmlPath).href });
    await loaded;
    await s("Emulation.setEmulatedMedia", { media: "print" });
    const g = content.geometry;
    const res = await s("Runtime.evaluate", { expression: MEASURE(g.min_letter_height_mm ?? 1, tokens.safe_mm, veg.square_mm, veg.circle_mm), awaitPromise: true, returnByValue: true });
    if (res.exceptionDetails) throw new Error("measure failed: " + JSON.stringify(res.exceptionDetails).slice(0, 400));
    Object.assign(report, res.result.value);
    const shot = await s("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: 0, y: 0, width: pageW / 25.4 * 96, height: pageH / 25.4 * 96, scale: 4 } });
    writeFileSync(join(outDir, "preview.png"), Buffer.from(shot.data, "base64"));
    const failed = report.checks.filter((x) => !x.ok);
    if (failed.length && !draft) { report.pdf = null; return; }
    const pdf = await s("Page.printToPDF", { printBackground: true, preferCSSPageSize: true, marginTop: 0, marginBottom: 0, marginLeft: 0, marginRight: 0 });
    const bytes = Buffer.from(pdf.data, "base64");
    writeFileSync(join(outDir, "label.pdf"), bytes);
    report.pdf = join(outDir, "label.pdf");
    const type3 = bytes.includes(Buffer.from("/Type3")) || bytes.includes(Buffer.from("/Subtype /Type3"));
    report.checks.push(type3 ? { ok: false, code: "type3", msg: "PDF contains Type3 fonts. Use static TTF fonts (no variable fonts, no synthesised italics)" } : { ok: true, code: "type3", msg: "no Type3 fonts" });
  });
  writeFileSync(join(outDir, "render-report.json"), JSON.stringify(report, null, 2));
  const failed = report.checks.filter((x) => !x.ok);
  for (const x of report.checks) console.log(`${x.ok ? "PASS" : "FAIL"}  ${x.code.padEnd(14)} ${x.msg}`);
  if (draft) console.log("\nDRAFT render: watermarked, not for print.");
  console.log(`\nWrote ${htmlPath}, preview.png, render-report.json${report.pdf ? ", label.pdf" : ""} in ${outDir}`);
  if (failed.length && !draft) { console.error(`\n${failed.length} check(s) failed: no PDF written.`); process.exit(1); }
})().catch((e) => { console.error(e.message || e); process.exit(2); });
