"use strict";
const $ = id => document.getElementById(id);
const LABEL = {image: "Image", AHD: "AHD", VNG: "VNG", AHD_shift: "AHD, 1 px right"};
let current = null, cutoff = null, ready = false, busy = false;

function el(tag, text, attrs = {}) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  return node;
}
function num(v, digits = 4) {
  if (v === 0) return "0";
  return Math.abs(v) < 1e-3 || Math.abs(v) >= 1e4 ? v.toExponential(2) : v.toFixed(digits);
}
const signed = v => (v > 0 ? "+" : "") + num(v);
function row(cells, tag = "td") {
  const tr = el("tr");
  cells.forEach((c, i) => tr.append(el(i === 0 ? "th" : tag, c, {scope: i === 0 && tag === "td" ? "row" : "col"})));
  return tr;
}
const mode = () => document.querySelector("[name=mode]:checked").value;
function refresh() { $("go").disabled = busy || !ready; }

async function poll() {
  try {
    const s = await (await fetch("/api/status")).json();
    const all = Object.values(s.detectors);
    const missing = all.filter(d => d.error);
    ready = !s.loading && all.some(d => d.ready);
    $("status").textContent = s.loading ? "Loading detectors…"
      : missing.length ? missing.map(d => `${d.name} is unavailable. ${d.error}`).join(" ")
      : `Ready: ${all.map(d => d.name).join(" and ")}. Weights verified.`;
    refresh();
    if (s.loading) setTimeout(poll, 700);
  } catch { $("status").textContent = "The local server is not responding. Restart it and reload this page."; }
}

function updateMode() {
  const raw = mode() === "raw";
  $("shiftrow").hidden = !raw;
  $("file").accept = raw ? ".dng,.nef,.cr2,.cr3,.crw,.arw,.orf,.rw2,.pef,.srw,.nrw" : ".jpg,.jpeg,.png";
}

$("form").addEventListener("submit", async e => {
  e.preventDefault();
  const file = $("file").files[0];
  if (!file || busy) return;
  busy = true; refresh();
  $("message").textContent = "";
  $("result").hidden = true;
  $("go").textContent = mode() === "raw" ? "Developing and scoring…" : "Scoring…";
  try {
    const query = new URLSearchParams({name: file.name, mode: mode(), shift: mode() === "raw" && $("shift").checked ? "1" : "0"});
    const response = await fetch("/api/analyze?" + query, {method: "POST", headers: {"X-RDI": "1"}, body: file});
    const body = await response.json();
    if (!response.ok) throw new Error(body.error);
    current = body; cutoff = null;
    show();
  } catch (error) {
    $("message").textContent = error instanceof TypeError ? "The file could not be sent. Check that the server is running and the file is under 200 MB." : error.message;
  }
  busy = false; $("go").textContent = "Analyse"; refresh();
});

function figure(name, caption, src) {
  const f = el("figure");
  f.append(el("img", undefined, {src: "data:image/png;base64," + src, alt: caption, width: 224, height: 224}), el("figcaption", caption));
  $("crops").append(f);
}

function show() {
  const {record: r, images} = current;
  const raw = r.input.mode === "raw", names = Object.keys(r.crop.windows), w = r.crop.windows[names[0]];
  $("title").textContent = r.input.file_name;
  $("summary").textContent = `The detectors saw only the central ${r.crop.size} × ${r.crop.size} pixels of this ${r.input.width} × ${r.input.height} image ` +
    `(${(100 * r.crop.pixels_used_fraction).toFixed(2)}% of its area). Nothing was resized.` + (r.notes.length ? " " + r.notes.join(" ") : "");
  $("crops").replaceChildren();
  const whole = el("figure", undefined, {class: "wide"}), frame = el("div", undefined, {class: "frame"});
  frame.append(el("img", undefined, {src: "data:image/jpeg;base64," + images.preview, alt: "Reduced preview of the whole image"}));
  const box = el("div", undefined, {class: "box"});
  Object.assign(box.style, {left: 100 * w.x / r.input.width + "%", top: 100 * w.y / r.input.height + "%", width: 100 * r.crop.size / r.input.width + "%", height: 100 * r.crop.size / r.input.height + "%"});
  frame.append(box);
  whole.append(frame, el("figcaption", `Whole image${raw ? " (AHD)" : ""}, reduced for display. The box marks the crop.`));
  $("crops").append(whole);
  for (const n of names) figure(n, raw ? (n === "AHD_shift" ? "AHD crop, moved 1 px right" : `${n} crop`) : "Crop the detectors saw", images[n]);
  if (images.difference) figure("difference", "AHD to VNG difference, brightened 8×", images.difference);

  $("meaning").textContent = r.score_meaning;
  const table = $("scores");
  table.replaceChildren();
  const head = el("thead"), body = el("tbody");
  head.append(row(["Detector", "Input", "Logit", "Sigmoid score", ...(raw ? ["Logit change", "Score change"] : [])], "th"));
  for (const d of Object.values(r.detectors)) {
    if (d.error) {
      const tr = row([d.name]);
      tr.append(el("td", d.error, {colspan: raw ? 5 : 3, class: "err"}));
      body.append(tr); continue;
    }
    names.forEach((n, i) => {
      const s = d.scores[n], c = n === "VNG" ? d.VNG_minus_AHD : n === "AHD_shift" ? d.shift_minus_AHD : null;
      body.append(row([i ? "" : d.name, LABEL[n], num(s.logit), num(s.sigmoid), ...(raw ? (c ? [signed(c.logit), signed(c.sigmoid)] : ["baseline", "baseline"]) : [])]));
    });
  }
  table.append(head, body);

  $("joint").replaceChildren();
  if (raw) {
    const j = r.joint_comparison, p = r.pixel_difference;
    const text = {agreement: "Both scores moved in the same direction from AHD to VNG.", opposition: "The two scores moved in opposite directions from AHD to VNG.",
      "numerical tie": "Numerical tie: at least one score changed by no more than 0.000001."}[j.category] || `No joint comparison. ${j.reason}`;
    $("joint").append(el("h3", "AHD compared with VNG"), el("p", text));
    const pix = q => q.rmse ? `RMSE ${q.rmse.toFixed(3)} on the 0–255 scale, PSNR ${q.psnr_db.toFixed(2)} dB` : "identical pixels";
    $("joint").append(el("p", `Pixel difference between the crops: ${pix(p.AHD_to_VNG)}.` + (p.AHD_to_shift ? ` For the one-pixel shift: ${pix(p.AHD_to_shift)}.` : "")));
    $("joint").append(el("p", "Changes are VNG minus AHD, or shifted minus unshifted AHD. Compare sizes within one detector, not between them. The tie rule was fixed in the original study and has no practical meaning beyond numerical difference.", {class: "note"}));
  }
  const v = r.versions, dl = $("details");
  dl.replaceChildren();
  const add = (k, val) => dl.append(el("dt", k), el("dd", val));
  add("File SHA-256", r.input.sha256);
  for (const n of names) add(`${LABEL[n]} crop`, `x ${r.crop.windows[n].x}, y ${r.crop.windows[n].y}, SHA-256 ${r.crop.sha256[n]}`);
  if (raw) add("Fixed render settings", Object.entries(r.rendering.settings).map(([k, x]) => `${k}=${x}`).join(", "));
  for (const d of Object.values(r.detectors)) add(d.name, `${d.architecture}. ` + Object.entries(d.asset_sha256).map(([k, x]) => `${k} ${x}`).join(", "));
  add("Software", Object.entries(v).map(([k, x]) => `${k} ${x}`).join(", "));
  clearCutoff();
  $("result").hidden = false;
}

function clearCutoff() {
  cutoff = null;
  $("clear").hidden = true;
  $("cutoffsource").textContent = "";
  $("cutofftable").replaceChildren();
}
$("clear").addEventListener("click", clearCutoff);
$("apply").addEventListener("click", async () => {
  const value = $("cutoff").value, response = await fetch(`/api/cutoff?id=${current.id}&cutoff=${encodeURIComponent(value)}`);
  const view = await response.json();
  clearCutoff();
  if (!response.ok || !view) { $("cutoffsource").textContent = view ? view.error : "Enter a cutoff."; return; }
  cutoff = value;
  $("clear").hidden = false;
  $("cutoffsource").textContent = `Cutoff ${view.cutoff}. ${view.source}`;
  const head = el("thead"), body = el("tbody"), names = Object.keys(current.record.crop.windows), raw = current.record.input.mode === "raw";
  head.append(row(["Detector", ...names.map(n => LABEL[n]), ...(raw ? ["AHD to VNG"] : []), ...(names.includes("AHD_shift") ? ["AHD to shift"] : [])], "th"));
  for (const [k, d] of Object.entries(view.detectors)) {
    const cross = c => c ? "crosses" : "same side";
    body.append(row([current.record.detectors[k].name, ...names.map(n => d.above[n] ? "above" : "not above"),
      ...(raw ? [cross(d.crossed_AHD_to_VNG)] : []), ...("crossed_AHD_to_shift" in d ? [cross(d.crossed_AHD_to_shift)] : [])]));
  }
  $("cutofftable").append(head, body);
});
for (const b of document.querySelectorAll("[data-export]")) b.addEventListener("click", () => {
  const a = el("a", undefined, {href: `/api/export?id=${current.id}&format=${b.dataset.export}` + (cutoff ? `&cutoff=${encodeURIComponent(cutoff)}` : ""), download: ""});
  document.body.append(a); a.click(); a.remove();
});
document.querySelectorAll("[name=mode]").forEach(r => r.addEventListener("change", updateMode));
updateMode();
poll();
