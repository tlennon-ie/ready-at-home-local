/* Ready at Home – offline app. Plain JS, no build step. */
(() => {
"use strict";
const CFG = window.RAH_CONFIG || {};
/* Inside the Google Play app (Trusted Web Activity) external tip links aren't allowed, so the tip jar is hidden there. */
const TWA = (() => {
  let t = false;
  try {
    t = document.referrer.startsWith("android-app://info.readyathome.app") || new URLSearchParams(location.search).get("src") === "twa";
    if (t) localStorage.setItem("rah-twa", "1"); else t = localStorage.getItem("rah-twa") === "1";
  } catch (e) {}
  return t;
})();
const TIP = !TWA && CFG.tipUrl ? CFG.tipUrl : "";
const $ = (s, el = document) => el.querySelector(s);
const main = $("#main"), titleEl = $("#title"), backBtn = $("#back");
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const store = {
  get(k, d) { try { const v = localStorage.getItem("rah-" + k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem("rah-" + k, JSON.stringify(v)); return true; } catch (e) { return false; } }
};
const LICENCE = 'Free to print and share (<a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="noopener license">CC BY-NC 4.0</a>)';
/* "Report a mistake" mailto link; empty when no contact address is configured. */
function feedback(label = "Report a mistake or suggest something", cls = "") {
  if (!CFG.contactEmail) return "";
  const page = location.origin + location.pathname + location.hash;
  const href = `mailto:${CFG.contactEmail}?subject=${encodeURIComponent("Ready at Home: feedback")}&body=${encodeURIComponent(`Page: ${page}\n\nWhat I noticed or would suggest:\n\n`)}`;
  return `<a class="${cls}" href="${esc(href)}">${esc(label)}</a>`;
}
function toast(msg) { const t = document.createElement("div"); t.className = "toast"; t.textContent = msg; document.body.appendChild(t); setTimeout(() => t.remove(), 2400); }

/* ---------- icons ---------- */
const P = {
  home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
  book: '<path d="M4 4h6a3 3 0 013 3v13a2 2 0 00-2-2H4z"/><path d="M20 4h-6a3 3 0 00-3 3"/><path d="M20 4v14h-7"/>',
  library: '<rect x="3" y="4" width="4" height="16" rx="1"/><rect x="9" y="4" width="4" height="16" rx="1"/><path d="M15.5 5.2l3.9-1 3.6 14.7-3.9 1z"/>',
  tools: '<path d="M14.7 6.3a4 4 0 00-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 005.4-5.4l-2.5 2.5-2.5-.5-.5-2.5z"/>',
  plan: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3v3h6V3"/><path d="M9 11h6M9 15h4"/>',
  phone: '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 006 6L16 13l5 2v4a2 2 0 01-2 2A16 16 0 013 5a2 2 0 012-2z"/>',
  pdf: '<path d="M14 3H6a2 2 0 00-2 2v14a2 2 0 002 2h12a2 2 0 002-2V9z"/><path d="M14 3v6h6"/><path d="M12 12v6M9 15l3 3 3-3"/>',
  map: '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
  chip: '<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
  heart: '<path d="M12 20s-7-4.5-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.5-7 10-7 10z"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
  cross: '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/>',
  headphones: '<path d="M4 15v-3a8 8 0 0116 0v3"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/>',
  candle: '<rect x="9" y="10" width="6" height="11" rx="1"/><path d="M12 10V8"/><path d="M12 3c1.5 1.8 1.5 3.2 0 4-1.5-.8-1.5-2.2 0-4z"/>',
  music: '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
  light: '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 00-4 10.5c.6.6 1 1.5 1 2.5h6c0-1 .4-1.9 1-2.5A6 6 0 0012 3z"/>',
  sound: '<path d="M4 9v6h4l5 4V5L8 9z"/><path d="M17 8a5 5 0 010 8M19.5 5.5a9 9 0 010 13"/>',
  compass: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
  drop: '<path d="M12 3s6 6.5 6 11a6 6 0 01-12 0c0-4.5 6-11 6-11z"/>',
  pin: '<path d="M12 21s7-6 7-12a7 7 0 00-14 0c0 6 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
  wind: '<path d="M3 8h11a3 3 0 10-3-3"/><path d="M3 12h16a3 3 0 11-3 3"/><path d="M3 16h7"/>',
  run: '<circle cx="14" cy="4" r="2"/><path d="M8 21l3-6 3 2v5"/><path d="M6 12l3-4 4 1 3 3 3 1"/>',
  leaf: '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19c3-4 6-7 10-9"/>',
  coffee: '<path d="M4 9h13v5a5 5 0 01-5 5H9a5 5 0 01-5-5z"/><path d="M17 11h1.5a2.5 2.5 0 010 5H17"/><path d="M8 3v3M12 3v3"/>',
  dl: '<path d="M12 4v11M7 10l5 5 5-5"/><path d="M5 20h14"/>',
  ext: '<path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"/>',
  chev: '<path d="M9 6l6 6-6 6"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
  users: '<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0112 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2a5 5 0 015 4.8"/>',
  box: '<path d="M3 7.5l9-4.5 9 4.5v9L12 21l-9-4.5z"/><path d="M3 7.5l9 4.5 9-4.5M12 12v9"/>',
  bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
  bag: '<rect x="4" y="7" width="16" height="13" rx="2"/><path d="M9 7V5a3 3 0 016 0v2"/><path d="M4 12h16"/>',
  sparkle: '<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16l.8 2.2L22 19l-2.2.8L19 22l-.8-2.2L16 19l2.2-.8z"/>'
};
const ico = (n, cls = "ico") => `<svg class="${cls}" viewBox="0 0 24 24" aria-hidden="true">${P[n] || ""}</svg>`;
document.querySelectorAll("[data-ico]").forEach(el => el.insertAdjacentHTML("afterbegin", ico(el.dataset.ico)));

/* ---------- data ---------- */
const cache = {};
async function getJSON(url) {
  if (cache[url]) return cache[url];
  const r = await fetch(url); if (!r.ok) throw new Error(url + " " + r.status);
  return (cache[url] = await r.json());
}
/* ---------- country edition (see assets/edition.js) ---------- */
const ED = window.RAH_EDITION || { current: () => ({ code: "ie", name: "Ireland", nation: null }), resolve: () => Promise.resolve({ code: "ie", name: "Ireland", nation: null }), label: e => e.name, openPicker() {}, mountNote() {} };
let edition = ED.current();
const edCode = () => edition.code;
const edLabel = () => ED.label(edition);
const isIE = () => edition.code === "ie";
const pad = n => String(n).padStart(2, "0");
/* Handbook data per edition lives in /data/<cc>/. The Irish files are also at the old /data/ paths (old installs
   may only have those saved), so Ireland falls back to them. */
function edJSON(path) {
  const cc = edCode();
  return getJSON(`/data/${cc}/${path}`).catch(e => { if (cc === "ie") return getJSON(`/data/${path}`); throw e; });
}
const vols = () => edJSON("volumes.json");
const vol = n => edJSON(`vol/${pad(n)}.json`);
const numbers = () => edJSON("numbers.json");
/* PDFs per edition live in /pdf/<cc>/ (the old /pdf/<file> links still work for Ireland). */
const pdfUrl = f => `/pdf/${edCode()}/${f}`;
/* The main emergency line from numbers.json row 0, e.g. ["Emergency services", "112 or 999", "Ambulance, Garda, ..."] */
function mainLine(rows) {
  const r = (rows && rows[0]) || ["Emergency services", "112", ""];
  const call = (String(r[1]).match(/\d{2,4}/) || ["112"])[0];
  const first = String(r[2] || "").split(/\.\s/)[0].replace(/\.$/, "");
  return { text: r[1] || call, call, who: first.split(/,\s*/).filter(Boolean).map(w => w[0].toUpperCase() + w.slice(1)).join(" · ") };
}
/* Volume badge: thumbnail picture with the number on a small coloured tag, or just the number. */
const volBadge = x => x.thumb ? `<span class="vthumb"><img src="${esc(x.thumb)}" alt="" loading="lazy"><span class="num" style="background:${x.color}">${x.num}</span></span>`
  : `<span class="num" style="background:${x.color}">${x.num}</span>`;

/* ---------- router ---------- */
const routes = [];
const route = (re, fn) => routes.push([re, fn]);
let cleanup = null;
async function render() {
  if (cleanup) { try { cleanup(); } catch (e) {} cleanup = null; }
  const h = decodeURIComponent(location.hash.replace(/^#\/?/, ""));
  const [path, query] = h.split("?");
  const parts = path.split("/").filter(Boolean);
  const tab = { "": "home", read: "read", pdf: "read", search: "read", library: "library", maps: "library", digital: "library",
    tools: "tools", wellbeing: "tools", plan: "plan", about: "home" }[parts[0] || ""] || "home";
  document.querySelectorAll("nav.tabs a").forEach(a => a.classList.toggle("on", a.dataset.tab === tab));
  backBtn.hidden = parts.length === 0;
  for (const [re, fn] of routes) {
    const m = path.match(re);
    if (m) {
      try { await fn(m, new URLSearchParams(query || "")); }
      catch (e) { console.error(e); setPage("Not available", `<div class="panel"><p>This page isn't available just now. If you're offline, open it once while you're online and it will be saved on this device for next time.</p><p class="small">${esc(e.message)}</p></div>`); }
      if (!/^read\/\d+\/./.test(path)) window.scrollTo(0, 0);
      return;
    }
  }
  location.hash = "#/";
}
function setPage(title, html) { titleEl.textContent = title; document.title = title === "Ready at Home" ? title : `${title} · Ready at Home`; main.innerHTML = html; }
backBtn.addEventListener("click", () => { if (history.length > 1) history.back(); else location.hash = "#/"; });
window.addEventListener("hashchange", render);

/* ---------- home ---------- */
const tile = (href, icon, t, s, cls = "") => `<a class="tile ${cls}" href="${href}">${ico(icon)}<b>${t}</b><span>${s}</span></a>`;
route(/^$/, async () => {
  const em = mainLine(await numbers().catch(() => null));
  const tip = TIP ? `<div class="panel">${ico("coffee")}<h3 style="margin:.3em 0">Tip jar</h3><p class="small">${esc(CFG.tipText)}</p><a class="btn" href="${esc(TIP)}" target="_blank" rel="noopener">Leave a tip</a></div>` : "";
  setPage("Ready at Home", `
  <div class="hello"><h1>Ready at Home</h1><p class="muted">A calm, practical household emergency guide for ${esc(edition.name)}. Everything here works offline once it's opened.</p></div>
  <div class="grid">
    ${tile("#/tools/numbers", "phone", "Emergency numbers", isIE() ? "112 or 999, ESB, gas, water, poisons" : `${esc(em.text)}, power, gas, water, poisons`, "urgent")}
    ${tile("#/read", "book", "The handbook", "17 volumes to read on any device")}
    ${tile("#/pdf", "pdf", "PDF downloads", "Print or keep the whole binder")}
    ${tile("#/library", "library", "Offline library", "Medical, survival, learning, faith, music")}
    ${tile("#/maps", "map", "Offline maps", "Any country or region, no signal needed")}
    ${tile("#/digital", "chip", "Digital prep", "What to download, local AI on your phone")}
    ${tile("#/wellbeing", "heart", "Wellbeing", "Breathing, daily movement, calm")}
    ${tile("#/tools", "tools", "Tools", "Torch, whistle, compass, location, water")}
    ${tile("#/plan", "plan", "My household plan", "Plan, pantry, water, logs and kit dates")}
  </div>
  <div class="search" style="margin-top:16px"><form id="sf">${ico("search")}<input id="sq" type="search" placeholder="Search the handbook (e.g. burns, stopcock, radiator)" aria-label="Search the handbook"></form></div>
  <div id="install"></div>
  ${tip}
  <p class="small" style="margin-top:2em">${esc(CFG.edition || "")} · <a href="#/about">About, offline &amp; settings</a></p>
  <p class="small edline">Edition: ${esc(edLabel())} · <button type="button" class="linkish" data-pick-country>Change country</button></p>`);
  $("#sf").addEventListener("submit", e => { e.preventDefault(); location.hash = "#/search?q=" + encodeURIComponent($("#sq").value); });
  showInstall($("#install"));
});

/* install prompt */
let deferredPrompt = null;
window.addEventListener("beforeinstallprompt", e => { e.preventDefault(); deferredPrompt = e; const el = $("#install"); if (el) showInstall(el); });
function showInstall(el) {
  if (matchMedia("(display-mode: standalone)").matches || navigator.standalone) return;
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
  if (deferredPrompt) {
    el.innerHTML = `<div class="panel"><b>Install on this device</b><p class="small">Adds Ready at Home to your home screen so it opens like an app, even with no signal.</p><button id="inst">${ico("dl")}Install app</button></div>`;
    $("#inst").onclick = async () => { deferredPrompt.prompt(); await deferredPrompt.userChoice; deferredPrompt = null; el.innerHTML = ""; };
  } else if (ios) {
    el.innerHTML = `<div class="panel"><b>Add to your home screen</b><p class="small">In Safari, tap the Share button, then <b>Add to Home Screen</b>. It then opens like an app and works offline.</p></div>`;
  }
}

/* ---------- handbook ---------- */
route(/^read$/, async () => {
  const v = await vols();
  setPage("The handbook", `
  <div class="search"><form id="sf">${ico("search")}<input id="sq" type="search" placeholder="Search all volumes" aria-label="Search all volumes"></form></div>
  <ul class="list">${v.map(x => `<li><a class="row" href="${x.pdfOnly ? "#/pdf/" + x.num : "#/read/" + x.num}">
    ${volBadge(x)}<span class="t"><b>${esc(x.title)}</b><span>${esc(x.sub)}${x.pdfOnly ? " · PDF" : ""}</span></span>${ico("chev", "ico go")}</a></li>`).join("")}</ul>
  <p class="small">Prefer paper? <a href="#/pdf">Download or print the PDFs</a>.</p>`);
  $("#sf").addEventListener("submit", e => { e.preventDefault(); location.hash = "#/search?q=" + encodeURIComponent($("#sq").value); });
});

route(/^read\/(\d+)(?:\/(.+))?$/, async m => {
  const n = +m[1], d = await vol(n), list = await vols();
  const i = list.findIndex(x => x.num === n), prev = list[i - 1], next = list[i + 1];
  setPage(`${n}. ${d.title}`, `
  <div class="volhead${d.thumb ? " has-thumb" : ""}" style="background:${d.color}">${d.thumb ? `<img class="vh-thumb" src="${esc(d.thumb)}" alt="">` : ""}<small>Volume ${n}</small><h1>${esc(d.title)}</h1><p>${esc(d.sub)}</p>
    <div class="acts"><a class="btn small" href="#/pdf/${n}">${ico("pdf")}PDF</a><a class="btn small" href="${pdfUrl(d.pdf)}" download>${ico("dl")}Download</a></div></div>
  ${d.sections.length ? `<details class="toc"><summary>Contents</summary><ol>${d.sections.map(s => `<li><a href="#/read/${n}/${s.id}">${esc(s.title.replace(/^\d+\.\s*/, ""))}</a></li>`).join("")}</ol></details>` : ""}
  <article class="doc" style="--vc:${d.color}">${d.html}</article>
  <div class="pager">${prev ? `<a class="btn ghost small" href="#/read/${prev.num}">‹ ${esc(prev.title)}</a>` : "<span></span>"}${next ? `<a class="btn ghost small" href="#/read/${next.num}">${esc(next.title)} ›</a>` : ""}</div>
  ${CFG.contactEmail ? `<p class="small noprint">Spotted a mistake in this volume, or have a suggestion? ${feedback("Let us know")}.</p>` : ""}`);
  const q = new URLSearchParams(location.hash.split("?")[1] || "").get("hl");
  if (q) highlight($(".doc"), q);
  if (m[2]) { const el = document.getElementById(m[2]); if (el) el.scrollIntoView(); }
});

function highlight(root, q) {
  const re = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  const nodes = []; let first = null;
  while (walker.nextNode()) {
    const t = walker.currentNode;
    if (t.parentElement && t.parentElement.closest("svg, figure.vec")) continue; // never touch diagrams
    re.lastIndex = 0;
    if (re.test(t.nodeValue)) nodes.push(t);
  }
  nodes.forEach(t => {
    const span = document.createElement("span");
    span.innerHTML = esc(t.nodeValue).replace(new RegExp(re.source, "gi"), x => `<mark>${x}</mark>`);
    t.replaceWith(span); if (!first) first = span;
  });
  if (first) setTimeout(() => first.scrollIntoView({ block: "center" }), 50);
}

route(/^search$/, async (m, qs) => {
  const q = (qs.get("q") || "").trim();
  const list = await vols();
  setPage("Search", `<div class="search"><form id="sf">${ico("search")}<input id="sq" type="search" value="${esc(q)}" placeholder="Search all volumes" aria-label="Search"></form></div><div id="res"><p class="muted">Searching…</p></div>`);
  $("#sf").addEventListener("submit", e => { e.preventDefault(); location.hash = "#/search?q=" + encodeURIComponent($("#sq").value); });
  if (q.length < 2) { $("#res").innerHTML = '<p class="muted">Type at least two letters.</p>'; return; }
  const docs = await Promise.all(list.filter(x => !x.pdfOnly).map(x => vol(x.num)));
  const needle = q.toLowerCase(), out = [];
  const tmp = document.createElement("div");
  for (const d of docs) {
    tmp.innerHTML = d.html;
    let sec = null;
    tmp.querySelectorAll("h2, h3, h4, p, li, td, figcaption, h5, strong").forEach(el => {
      if (el.tagName === "H2") sec = el;
      const t = el.textContent;
      const at = t.toLowerCase().indexOf(needle);
      if (at >= 0 && out.length < 80 && !out.some(o => o.d === d && o.sec === sec)) {
        const s = Math.max(0, at - 60);
        out.push({ d, sec, text: t, snip: (s ? "…" : "") + t.slice(s, at + needle.length + 90) + "…" });
      }
    });
  }
  $("#res").innerHTML = out.length ? `<p class="small">${out.length}${out.length === 80 ? "+" : ""} results</p><ul class="list">` + out.map(o => `<li><a class="row" href="#/read/${o.d.num}${o.sec ? "/" + o.sec.id : ""}?hl=${encodeURIComponent(q)}">
     <span class="num" style="background:${o.d.color}">${o.d.num}</span><span class="t"><b>${esc(o.sec ? o.sec.textContent : o.d.title)}</b><span>${esc(o.snip).replace(new RegExp(needle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi"), x => `<mark>${x}</mark>`)}</span></span></a></li>`).join("") + "</ul>"
    : `<p class="muted">Nothing found for “${esc(q)}”. Try a simpler word.</p>`;
});

/* ---------- PDFs ---------- */
const BINDER = "Ready-at-Home-Complete-Binder.pdf";
const CARDS = [
  { id: "CPR", thumb: "/img/fa-cpr.jpg", t: "CPR", s: "Hands-only CPR, step by step", icon: "heart", color: "#B3261E" },
  { id: "Choking", thumb: "/img/fa-backblows.jpg", t: "Choking", s: "Back blows and abdominal thrusts", icon: "cross", color: "#A8462F" },
  { id: "Recovery-Position", thumb: "/img/fa-recovery.jpg", t: "Recovery position", s: "For someone breathing but not responding", icon: "shield", color: "#1C7C8C" },
  { id: "Household-Plan", thumb: "/img/hs-board.jpg", t: "Household plan", s: "Fill in and keep on the fridge", icon: "plan", color: "#3A3F44" },
  { id: "Workbook", file: "RAH-Workbook.pdf", thumb: "/img/st-shelf.jpg", t: "Household Workbook", s: "32 printable pages: plan, pantry, water, medicines, logs", icon: "plan", color: "#365C72" }];
const cardFile = c => c.file || `RAH-Card-${c.id}.pdf`;
route(/^pdf$/, async () => {
  const v = await vols();
  setPage("PDF downloads", `
  <p class="small edline">Edition: ${esc(edLabel())} · <button type="button" class="linkish" data-pick-country>Change country</button></p>
  <div class="panel"><h3>The complete binder</h3><p class="small">All 17 volumes in one file (180 pages, about 5 MB). ${LICENCE}.</p>
   <div class="chips" style="margin:0"><a class="btn small" href="#/pdf/all">${ico("book")}Read</a><a class="btn small ghost" href="${pdfUrl(BINDER)}" download>${ico("dl")}Download</a>
   <button class="small ghost" id="saveall">${ico("dl")}Save all for offline</button></div></div>
  <ul class="list">${v.map(x => `<li class="row pdfrow">${volBadge(x)}<span class="t"><b>${esc(x.title)}</b><span>${esc(x.sub)}</span></span>
    <span class="acts"><a class="btn small ghost" href="#/pdf/${x.num}" aria-label="Read ${esc(x.title)}">Read</a><a class="btn small ghost" href="${pdfUrl(x.pdf)}" download aria-label="Download ${esc(x.title)}">${ico("dl")}Download</a></span></li>`).join("")}</ul>
  <h2>Printable cards</h2><p class="small">One-page cards to print and keep on the fridge, in the first-aid kit or in the car.</p>
  <ul class="list">${CARDS.map(c => `<li class="row pdfrow"><span class="vthumb"><img src="${c.thumb}" alt="" loading="lazy"></span><span class="t"><b>${esc(c.t)}</b><span>${esc(c.s)}</span></span>
    <span class="acts"><a class="btn small ghost" href="#/pdf/card/${c.id}" aria-label="View ${esc(c.t)} card">View</a><a class="btn small ghost" href="${pdfUrl(cardFile(c))}" download aria-label="Download ${esc(c.t)} card">${ico("dl")}Download</a></span></li>`).join("")}</ul>
  <p class="small">Tip: print Volume 0, the First Aid volume and the cards, and keep them with your torch, so they're handy when phones are flat.</p>`);
  $("#saveall").onclick = async e => {
    const b = e.currentTarget; b.disabled = true; b.textContent = "Saving…";
    try { if (navigator.storage && navigator.storage.persist) await navigator.storage.persist();
      const c = await caches.open("rah-pdf"); await c.addAll([BINDER, ...v.map(x => x.pdf)].map(pdfUrl));
      await Promise.allSettled(CARDS.map(x => c.add(pdfUrl(cardFile(x)))));
      b.textContent = "Saved on this device"; } catch (err) { b.textContent = "Not saved yet: try again on Wi-Fi"; b.disabled = false; }
  };
});

let pdfjsReady = null;
function loadPdfJs() {
  if (pdfjsReady) return pdfjsReady;
  pdfjsReady = new Promise((res, rej) => {
    const s = document.createElement("script");
    s.src = "/assets/vendor/pdfjs/pdf.min.js";
    s.onload = () => { window.pdfjsLib.GlobalWorkerOptions.workerSrc = "/assets/vendor/pdfjs/pdf.worker.min.js"; res(window.pdfjsLib); };
    s.onerror = () => { pdfjsReady = null; rej(new Error("viewer unavailable")); };
    document.head.appendChild(s);
  });
  return pdfjsReady;
}
route(/^pdf\/(all|\d+|card\/[\w-]+)$/, async m => {
  let x;
  if (m[1] === "all") x = { title: "Complete binder", pdf: BINDER, num: "all" };
  else if (m[1].startsWith("card/")) {
    const c = CARDS.find(y => y.id.toLowerCase() === m[1].slice(5).toLowerCase());
    if (!c) throw new Error("No card called " + m[1].slice(5));
    x = { title: c.t + " card", pdf: cardFile(c), num: "card" };
  } else {
    x = (await vols()).find(y => y.num === +m[1]);
    if (!x) throw new Error("No volume " + m[1]);
    x = { ...x, text: !x.pdfOnly };
  }
  const url = pdfUrl(x.pdf);
  setPage(x.title, `<div class="pdfbar"><a class="btn small" href="${url}" download>${ico("dl")}Download</a><a class="btn small ghost" href="${url}" target="_blank" rel="noopener">${ico("ext")}Open in viewer</a>
   ${x.text ? `<a class="btn small ghost" href="#/read/${x.num}">${ico("book")}Read as text</a>` : ""}<span class="small" id="pinfo"></span></div><div class="pdfpages" id="pages"><p class="muted">Loading…</p></div>`);
  let alive = true; cleanup = () => { alive = false; };
  try {
    const lib = await loadPdfJs();
    const doc = await lib.getDocument(url).promise;
    if (!alive) return;
    $("#pinfo").textContent = doc.numPages + " pages";
    const wrap = $("#pages"); wrap.innerHTML = "";
    const io = new IntersectionObserver(ents => ents.forEach(async en => {
      if (!en.isIntersecting || en.target.dataset.done) return;
      en.target.dataset.done = 1;
      const page = await doc.getPage(+en.target.dataset.p);
      const scale = Math.min(2.2, (wrap.clientWidth * (devicePixelRatio || 1)) / page.getViewport({ scale: 1 }).width);
      const vp = page.getViewport({ scale });
      const c = document.createElement("canvas"); c.width = vp.width; c.height = vp.height;
      await page.render({ canvasContext: c.getContext("2d"), viewport: vp }).promise;
      en.target.replaceWith(c);
    }), { rootMargin: "800px 0px" });
    for (let p = 1; p <= doc.numPages; p++) { const ph = document.createElement("div"); ph.className = "ph"; ph.dataset.p = p; wrap.appendChild(ph); io.observe(ph); }
    cleanup = () => { alive = false; io.disconnect(); doc.destroy(); };
  } catch (e) {
    $("#pages").innerHTML = `<div class="panel"><p>The page viewer isn't available right now. Use <b>Download</b> or <b>Open in viewer</b> above${x.text ? `, or <a href="#/read/${x.num}">read it as text</a>` : ""}.</p></div>`;
  }
});

/* ---------- library ---------- */
/* Sizes are in MB. Accepts a number or [min, max]. */
const mbRange = v => Array.isArray(v) ? [+v[0] || 0, +(v[1] ?? v[0]) || 0] : [+v || 0, +v || 0];
const fmtMB = mb => mb >= 1000 ? `${(mb / 1000).toFixed(mb >= 10000 ? 0 : 1).replace(/\.0$/, "")} GB` : `${Math.max(1, Math.round(mb))} MB`;
const fmtRange = ([a, b]) => a === b ? fmtMB(a) : (a >= 1000) === (b >= 1000) ? `${fmtMB(a).split(" ")[0]}–${fmtMB(b)}` : `${fmtMB(a)}–${fmtMB(b)}`;
const sumRanges = list => list.reduce((t, v) => { const [a, b] = mbRange(v); return [t[0] + a, t[1] + b]; }, [0, 0]);
const isExt = u => !String(u).startsWith("/") && !String(u).startsWith("#");
/* Normalise a catalogue item, so older entries (single url, text size) still work. */
function libItem(it) {
  const links = it.links && it.links.length ? it.links : it.url ? [{ label: isExt(it.url) ? "Get it" : "Open", url: it.url }] : [];
  const arr = v => Array.isArray(v) ? v : v ? [v] : [];
  return { ...it, links, install: arr(it.install), tips: arr(it.tips), requirements: it.requirements || {},
    sizeText: it.sizeMB != null ? fmtRange(mbRange(it.sizeMB)) : it.size || "" };
}
async function catalog() {
  const cat = await getJSON("/data/catalog.json");
  if (!cat._byId) {
    cat._byId = {};
    cat.categories.forEach(c => { c.items = c.items.map(it => ({ ...libItem(it), _cat: c.id, _icon: c.icon })); c.items.forEach(it => { if (it.id) cat._byId[it.id] = it; }); });
  }
  return cat;
}
const linkBtn = (l, cls = "btn small ghost") => `<a class="${cls}" href="${esc(l.url)}"${isExt(l.url) ? ' target="_blank" rel="noopener"' : ""}>${isExt(l.url) ? ico("ext") : ""}${esc(l.label)}</a>`;
const reqLine = r => [r.devices, r.needs, r.ram && r.ram !== "Any" ? `${r.ram} RAM` : ""].filter(Boolean).map(esc).join(" · ");
const imgSrc = n => !n ? "" : /^(\/|https?:)/.test(n) ? n : `/img/${n}${/\.\w+$/.test(n) ? "" : ".jpg"}`;
const isApp = it => it._cat === "apps" || /\bapps?\b/i.test(it.format || "");
/* Picture for an item: its illustration, or its category icon on a soft tile. */
const pic = (it, cls = "pic") => it && it.image ? `<img class="${cls}" src="${esc(imgSrc(it.image))}" alt="" loading="lazy">` : `<span class="${cls} icotile">${ico((it && it._icon) || "dl")}</span>`;
const storeLabel = l => /google play/i.test(l) ? "Get on Google Play" : /app store/i.test(l) ? "App Store" : /f-?droid/i.test(l) ? "F-Droid" : l;
/* Which platform a link is for: explicit "platform" field, else guessed from its label. */
const linkKind = l => l.platform || (/google play|app store|f-?droid|apk|android|iphone|ios/i.test(l.label) ? "mobile"
  : /windows|mac|linux|desktop|kiwix-serve|server/i.test(l.label) ? "desktop" : "any");
/* For a package on a laptop/server, show desktop downloads first and hide phone stores; for phones/tablets the reverse. */
function linksFor(it, device, override) {
  if (override && override.length) return override;
  const want = /laptop|server|pc|desktop/i.test(device || "") ? "desktop" : /phone|tablet/i.test(device || "") ? "mobile" : null;
  if (!want) return it.links;
  const kept = it.links.filter(l => { const k = linkKind(l); return k === "any" || k === want || (["android", "ios"].includes(k) && want === "mobile") || (["windows", "mac", "linux"].includes(k) && want === "desktop"); });
  const rank = l => { const k = linkKind(l); return k === "any" ? 1 : 0; };
  return (kept.length ? kept : it.links).slice().sort((a, b) => rank(a) - rank(b));
}
const actionBtns = (it, max = 3) => it.links.slice(0, max).map((l, i) => linkBtn({ ...l, label: storeLabel(l.label) }, i ? "btn small ghost" : "btn small")).join("");
const howBtn = it => it.id ? `<a class="btn small ghost" href="#/library/item/${esc(it.id)}" data-item="${esc(it.id)}">How to install</a>` : "";

/* Item details in an accessible <dialog>. */
let dlg = null;
async function openItem(id, { setUrl = false } = {}) {
  const cat = await catalog(), it = cat._byId[id];
  if (!it) { toast("That item isn't in the library any more"); return; }
  if (!dlg) {
    dlg = document.createElement("dialog"); dlg.className = "modal"; dlg.setAttribute("aria-labelledby", "dlg-t");
    document.body.appendChild(dlg);
    dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", () => { document.documentElement.classList.remove("modal-open"); if (dlg.dataset.url) history.replaceState(null, "", dlg.dataset.url); });
  }
  const r = it.requirements, rows = [["Size", it.sizeText + (it.sizeNote ? ` (${it.sizeNote})` : "")], ["Storage", r.storage], ["Memory (RAM)", r.ram], ["Works on", r.devices], ["You'll need", r.needs], ["Format", it.format], ["Licence", it.licence]].filter(x => x[1]);
  dlg.innerHTML = `<div class="modal-in">
    <div class="modal-head"><h2 id="dlg-t">${esc(it.name)}</h2><button class="ghost small" data-close aria-label="Close">✕</button></div>
    <p>${esc(it.what || "")}</p>
    ${rows.length ? `<div class="tbl"><table>${rows.map(([k, v]) => `<tr><th scope="row">${esc(k)}</th><td>${esc(v)}</td></tr>`).join("")}</table></div>` : ""}
    ${it.install.length ? `<h3>How to install</h3><ol class="steps">${it.install.map(x => `<li>${esc(x)}</li>`).join("")}</ol>` : ""}
    ${it.tips.length ? `<h3>Tips</h3><ul>${it.tips.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
    ${it.links.length ? `<div class="chips">${it.links.map((l, i) => linkBtn(l, i ? "btn small ghost" : "btn small")).join("")}</div>` : ""}
    <p class="small">Downloads come from the official source, not from Ready at Home. Start large downloads on Wi-Fi.</p></div>`;
  dlg.querySelector("[data-close]").onclick = () => dlg.close();
  if (setUrl) { dlg.dataset.url = "#/library"; history.replaceState(null, "", "#/library/item/" + id); } else delete dlg.dataset.url;
  if (!dlg.open) { dlg.showModal(); document.documentElement.classList.add("modal-open"); }
  dlg.scrollTop = 0; dlg.querySelector("[data-close]").focus();
}
/* Any element with data-item opens that item's details. */
main.addEventListener("click", e => {
  const a = e.target.closest("[data-item]");
  if (!a) return;
  e.preventDefault(); openItem(a.dataset.item, { setUrl: /^#\/library/.test(location.hash) });
});

const statBlock = (label, range, note = "") => `<div class="stat"><span class="stat-l">${esc(label)}</span><span class="stat-n">${fmtRange(range)}</span>${note ? `<span class="stat-s">${note}</span>` : ""}</div>`;
route(/^library(?:\/item\/([\w-]+)|\/(\w+))?$/, async (m, qs) => {
  const cat = await catalog();
  const sel = m[2] || "all", q = (qs.get("q") || "").toLowerCase();
  const cats = cat.categories.filter(c => sel === "all" || c.id === sel);
  const match = it => !q || (it.name + " " + it.what + " " + it.format).toLowerCase().includes(q);
  const sized = cat.categories.some(c => c.items.some(it => it.sizeMB != null));
  const catTotal = c => sumRanges(c.items.filter(it => it.sizeMB != null).map(it => it.sizeMB));
  const all = sumRanges(cat.categories.map(catTotal)), maxCat = Math.max(1, ...cat.categories.map(c => catTotal(c)[1]));
  const card = it => `<article class="litem">
      <div class="litem-h">${pic(it)}<div><h3>${esc(it.name)}</h3><div class="meta">${it.sizeText ? `<span class="tag">${esc(it.sizeText)}</span>` : ""}${it.format ? `<span class="tag">${esc(it.format)}</span>` : ""}${it.licence ? `<span class="tag">${esc(it.licence)}</span>` : ""}</div></div></div>
      <p class="desc">${esc(it.what || "")}</p>
      ${reqLine(it.requirements) ? `<p class="small req">${reqLine(it.requirements)}</p>` : ""}
      <div class="acts">${actionBtns(it)}${howBtn(it)}</div></article>`;
  setPage("Offline library", `
  <div class="pagehead"><p class="lede">${esc(cat.note)}</p></div>
  ${sized ? `<section class="statcard">${statBlock("Everything in the library", all, "smallest to largest versions · most people pick a few")}
    <ul class="bars">${cat.categories.map(c => { const t = catTotal(c); return t[1] ? `<li><a href="#/library/${c.id}"><span>${esc(c.title)}</span><b>${fmtRange(t)}</b><i style="--w:${Math.max(2, 100 * t[1] / maxCat)}%"></i></a></li>` : ""; }).join("")}</ul>
    <p class="small" style="margin:0">Not sure where to start? <a href="#/digital">Pick a ready-made package</a>.</p></section>` : ""}
  <div class="grid two">${tile("#/maps", "map", "Offline maps", "Countries and regions")}${tile("#/digital", "chip", "Digital prep", "Packages and local AI")}</div>
  <div class="search" style="margin-top:16px"><form id="lf">${ico("search")}<input id="lq" type="search" value="${esc(q)}" placeholder="Filter the library" aria-label="Filter the library"></form></div>
  <div class="chips"><a class="chip ${sel === "all" ? "on" : ""}" href="#/library">All</a>${cat.categories.map(c => `<a class="chip ${sel === c.id ? "on" : ""}" href="#/library/${c.id}">${esc(c.title.split(" & ")[0])}</a>`).join("")}</div>
  ${cats.map(c => { const items = c.items.filter(match); return items.length ? `<section class="libsec"><div class="sechead">${ico(c.icon)}<div><h2>${esc(c.title)}</h2><p class="small">${esc(c.intro)}${sized && catTotal(c)[1] ? ` <span class="tag">All of it: ${fmtRange(catTotal(c))}</span>` : ""}</p></div></div>
    <div class="lgrid">${items.map(card).join("")}</div></section>` : ""; }).join("")}
  <p class="small">Links go to the official source of each item. Downloads come from those sites, not from Ready at Home. Licences are summarised; check the source before redistributing.</p>
  <p class="small">Updated ${esc(cat.updated)}.</p>`);
  $("#lf").addEventListener("submit", e => e.preventDefault());
  $("#lq").addEventListener("input", e => {
    const v = e.target.value.toLowerCase();
    main.querySelectorAll("section.libsec").forEach(sec => {
      let any = false;
      sec.querySelectorAll(".litem").forEach(it => { const ok = !v || it.textContent.toLowerCase().includes(v); it.hidden = !ok; any = any || ok; });
      sec.hidden = !any;
    });
  });
  if (m[1]) openItem(m[1], { setUrl: true });
});

/* ---------- maps ---------- */
route(/^maps$/, async () => {
  setPage("Offline maps", `
  <div class="side" style="margin-top:1rem"><img src="/img/ok-phone.jpg" alt=""><div>
   <p><b>Your phone's GPS works without mobile signal or Wi-Fi.</b> What you lose offline is the map itself. Download maps in advance and you can still see where you are, search places and get directions.</p></div></div>
  <section class="panel"><h2>Organic Maps: the simplest option</h2><p class="small">Free, no ads, no account, built on OpenStreetMap. Covers every country in the world.</p>
  <ol class="steps">
   <li>Install <b>Organic Maps</b> from the App Store or Google Play (or F-Droid).</li>
   <li>Open the menu, then <b>Download maps</b>. Search for a country.</li>
   <li>Download the <b>whole country</b>, or open it and pick just the <b>regions</b> you need. Larger countries are split into regions or states.</li>
   <li>Ireland is small: get all of it, plus anywhere you travel or have family.</li>
   <li>Switch to airplane mode and check you can search an address and get walking or driving directions.</li>
  </ol><a class="btn small" href="https://organicmaps.app/" target="_blank" rel="noopener">${ico("ext")}organicmaps.app</a></section>
  <section class="panel"><h2>Other ways to carry maps</h2><div class="tbl"><table>
   <tr><th>Option</th><th>Best for</th></tr>
   <tr><td><b>OsmAnd</b> (Android, iPhone)</td><td>Hill-walking and detail: contour lines, trails, more settings. Free version allows a number of downloads.</td></tr>
   <tr><td><b>Google Maps offline areas</b></td><td>Draw a box around an area to save it. Areas expire after about a year unless updated.</td></tr>
   <tr><td><b>Paper maps</b></td><td>Tailte Éireann Discovery Series 1:50,000. Never run out of battery. Keep your county's sheet in the grab bag.</td></tr>
   <tr><td><b>Raw map data</b> (advanced)</td><td>Geofabrik and Protomaps publish OpenStreetMap extracts by country or region for home servers such as Project NOMAD.</td></tr>
  </table></div>
  <div class="chips"><a class="chip" href="https://osmand.net/" target="_blank" rel="noopener">OsmAnd</a><a class="chip" href="https://download.geofabrik.de/" target="_blank" rel="noopener">Geofabrik</a><a class="chip" href="https://maps.protomaps.com/builds/" target="_blank" rel="noopener">Protomaps</a></div></section>
  <section class="panel"><h2>Before you need them</h2><ul class="check">
   <li>Mark favourites: family homes, your three meeting points (<a href="#/plan">Plan</a>), hospitals, pharmacies, Garda stations.</li>
   <li>Download maps for every phone in the house, not just one.</li><li>Update maps every few months.</li>
   <li>Use <a href="#/tools/where">My location</a> to read your coordinates to 112 if you can't give an address.</li></ul></section>
  <p class="small">Coming in the store app: choose and download map regions for any country inside Ready at Home itself.</p>`);
});

/* ---------- digital prep ---------- */
const PACKS = [
  { t: "Pocket kit", s: "Any phone · about 3-8 GB", items: ["This app (install it) and the Volume 0 and First Aid PDFs", "Organic Maps: Ireland plus places you travel", "Kiwix with NHS Medicines (15 MB) and MDWiki 'mini' or 'nopic'", "Wikipedia 'mini' if you have room (about 14 GB on an SD card)", "A Bible, Quran or other text you use (Library › Faith)", "A few LibriVox audiobooks and some music", "Optional: PocketPal AI with a 1-3B model (1-2 GB)", "Scans of IDs, prescriptions and insurance in an encrypted folder"] },
  { t: "Family laptop", s: "Windows, Mac or Linux · about 60-150 GB", items: ["Everything in the Pocket kit", "Wikipedia 'nopic' or full, MDWiki full, MedlinePlus", "iFixit, Home Improvement Q&A, Wikibooks, PhET", "Gutenberg books and Wikivoyage", "Maps for Europe or the regions you might travel", "Ollama or LM Studio with an 8B model (about 5 GB)", "Kiwix-serve, to share the library to every phone over Wi-Fi"] },
  { t: "Home knowledge server", s: "Mini PC or old laptop · 1-2 TB SSD", items: ["Project NOMAD or Internet-in-a-Box", "Full Wikipedia with images (about 120 GB)", "Khan Academy courses via Kolibri for the children", "Jellyfin with your own films, music and photos", "A larger local model if you have a graphics card", "Runs from a 1 kWh power station for a day or more"] },
  { t: "Children's add-on", s: "Tablet · 5-20 GB", items: ["PhET science simulations", "Kolibri lessons for their age", "LibriVox children's audiobooks and favourite films", "Offline games that need no account", "Keep the tablet charged in the no-power box (Volume 13)"] }
];
function digitalFallback() {
  setPage("Digital prep", `
  <aside class="callout info" style="margin-top:1rem"><strong>Do it while the internet works</strong><p>Everything here has to be downloaded in advance. Start the big downloads overnight on Wi-Fi, and refresh them every six months.</p></aside>
  <h2>Choose a package</h2>
  ${PACKS.map(p => `<section class="panel"><h3>${esc(p.t)}</h3><p class="small">${esc(p.s)}</p><ul class="plain">${p.items.map(i => `<li>${ico("dl")}<span>${esc(i)}</span></li>`).join("")}</ul></section>`).join("")}
  <p><a href="#/library">Browse the library</a> for links and sizes. More detail in <a href="#/read/14">Volume 14</a>.</p>
  <h2>AI that runs on your phone</h2>
  <p>Small language models now run entirely on a phone or laptop, with no connection. They're useful for explaining things, summarising saved documents and homework help.</p>
  <section class="panel"><h3>On a phone</h3><ol class="steps">
   <li>Install <b>PocketPal AI</b> (free, open source, Android and iPhone). On Android you can also try Google's <b>AI Edge Gallery</b>.</li>
   <li>In the app, download a small model while on Wi-Fi: Gemma 3 1B or Llama 3.2 1B for older phones; Gemma 3 4B, Qwen 3 4B or Llama 3.2 3B if your phone has 8 GB of memory or more.</li>
   <li>Turn on airplane mode and ask it something to check it works.</li></ol>
   <div class="chips"><a class="chip" href="https://github.com/a-ghorbani/pocketpal-ai" target="_blank" rel="noopener">PocketPal AI</a><a class="chip" href="https://github.com/google-ai-edge/gallery" target="_blank" rel="noopener">AI Edge Gallery</a></div></section>
  <section class="panel"><h3>On a laptop or PC</h3><p>Install <b>Ollama</b> or <b>LM Studio</b> (both free) and download a 4-8B model such as Gemma 3, Qwen 3, Llama 3.x or Mistral 7B. 8 GB of RAM is the minimum; 16 GB is better.</p>
   <div class="chips"><a class="chip" href="https://ollama.com/" target="_blank" rel="noopener">Ollama</a><a class="chip" href="https://lmstudio.ai/" target="_blank" rel="noopener">LM Studio</a></div></section>
  <div class="tbl"><table><tr><th>Model size</th><th>Download</th><th>Device</th></tr>
   <tr><td>1B</td><td>about 0.7 GB</td><td>Most phones from the last few years</td></tr>
   <tr><td>3-4B</td><td>2-3 GB</td><td>Phones with 8 GB memory; any laptop</td></tr>
   <tr><td>7-8B</td><td>4-5 GB</td><td>Laptops with 16 GB; flagship phones (slow)</td></tr>
   <tr><td>12B+</td><td>7 GB+</td><td>Desktop or laptop with a graphics card</td></tr></table></div>
  <aside class="callout warn"><strong>A helper, not a doctor</strong><p>Offline AI can sound confident and still be wrong. For medicines, doses or deciding whether someone needs care, use the First Aid and Symptoms volumes, and call 112 if someone seems seriously unwell.</p></aside>`);
}
const AI_LIMITS = "Offline AI can sound confident and still be wrong. For medicines, doses or deciding whether someone needs care, use the First Aid and Symptoms volumes, and call 112 if someone seems seriously unwell.";
const PKG_IMG = id => /kid|child|tablet/.test(id) ? "kd-fort" : /server|home|nomad/.test(id) ? "pw-station" : /laptop|family|pc/.test(id) ? "ok-server" : "ok-phone";
async function digitalData() {
  const [dg, cat] = await Promise.all([getJSON("/data/digital.json"), catalog()]);
  (dg.packages || []).forEach(p => { p._total = sumRanges((p.items || []).map(x => x.sizeMB || 0)); });
  return { dg, cat, dev: id => (dg.devices || []).find(d => d.id === id) || null };
}
const withUnit = (v, unit) => !v ? "" : new RegExp(unit, "i").test(v) ? v : `${v} ${unit}`;
const chipsFor = (r, d) => [d && d.title, r && withUnit(r.storage, "free"), r && withUnit(r.ram, "RAM")].filter(Boolean).map(x => `<span class="tag" title="${esc(x)}">${esc(x)}</span>`).join("");
const gb = v => v == null ? "–" : String(v).replace(/^([\d.]+\+?)(?!\s*GB)/i, "$1 GB");
route(/^digital$/, async () => {
  let D; try { D = await digitalData(); } catch (e) { digitalFallback(); return; }
  const { dg, cat, dev } = D, ai = dg.ai || {}, devs = dg.devices || [];
  const apps = (ai.apps || []).map(a => ({ ...a, it: cat._byId[a.ref] })).filter(a => a.it);
  const onPhone = a => /android|iphone|ios|ipad/i.test(a.it.requirements.devices || "") || /phone/i.test(a.why || "");
  const hero = apps.find(onPhone) || apps[0], rest = apps.filter(a => a !== hero);
  const phoneApps = rest.filter(onPhone), pcApps = rest.filter(a => !onPhone(a));
  const appCard = a => `<article class="litem"><div class="litem-h">${pic(a.it)}<div><h3>${esc(a.it.name)}</h3><div class="meta">${a.it.requirements.ram && a.it.requirements.ram !== "Any" ? `<span class="tag">${esc(a.it.requirements.ram)} RAM</span>` : ""}${a.it.requirements.devices ? `<span class="tag">${esc(a.it.requirements.devices)}</span>` : ""}</div></div></div><p class="desc">${esc(a.why || a.it.what)}</p><div class="acts">${actionBtns(a.it)}${howBtn(a.it)}</div></article>`;
  const devRows = [["Free storage", "storage"], ["Memory (RAM)", "ram"], ["Works with", "os"], ["Power", "power"], ["Good to know", "notes"]].filter(([, k]) => devs.some(d => d[k]));
  const libAll = sumRanges(cat.categories.flatMap(c => c.items.filter(it => it.sizeMB != null).map(it => it.sizeMB)));
  setPage("Digital prep", `
  <div class="pagehead"><h1>Your offline digital kit</h1><p class="lede">${esc(dg.intro || "Everything here has to be downloaded in advance, while the internet works. Pick the package that fits your device, then start the big downloads overnight on Wi-Fi.")}</p></div>
  <div class="pkgcards">${(dg.packages || []).map(p => `<a class="pkgcard" href="#/digital/${esc(p.id)}">
    <img src="${esc(imgSrc(p.image || PKG_IMG(p.id)))}" alt="" loading="lazy">
    <div class="pc-in"><h3>${esc(p.title)}</h3><p>${esc(p.summary || "")}</p>
      <div class="meta">${chipsFor(p.requirements, dev(p.device))}</div>
      ${p._total[1] ? `<div class="pc-size"><span>Download</span><b>${fmtRange(p._total)}</b></div>` : ""}
      <span class="btn small">See what's in it ${ico("chev")}</span></div></a>`).join("")}</div>
  ${dg.totals_note ? `<p class="small">${esc(dg.totals_note)}</p>` : ""}
  ${devRows.length ? `<h2>What each device needs</h2><div class="tbl devtbl"><table><tr><th></th>${devs.map(d => `<th scope="col">${esc(d.title)}</th>`).join("")}</tr>
    ${devRows.map(([l, k]) => `<tr><th scope="row">${l}</th>${devs.map(d => `<td>${esc(d[k] || "–")}</td>`).join("")}</tr>`).join("")}</table></div>` : ""}
  <h2 id="ai">AI that runs on your own device</h2>
  <p class="lede">${esc(ai.intro || "Small language models now run entirely on a phone or laptop, with no connection.")}</p>
  ${hero ? `<section class="hero-app">${pic(hero.it, "hero-pic")}<div><span class="kicker">Start here</span><h3>${esc(hero.it.name)}</h3><p>${esc(hero.why || hero.it.what)}</p><div class="acts">${actionBtns(hero.it)}${howBtn(hero.it)}</div></div></section>` : ""}
  ${(ai.phoneSteps || []).length ? `<ol class="stepcards">${ai.phoneSteps.map(x => `<li>${esc(x)}</li>`).join("")}</ol>` : ""}
  ${(ai.models || []).length ? `<h3>Which model fits my device?</h3><div class="tbl"><table><tr><th>Device memory</th><th>Model</th><th>Download</th><th>Good for</th></tr>
    ${[...ai.models].sort((a, b) => (a.ramGB || 0) - (b.ramGB || 0)).map(x => `<tr><td><b>${esc(gb(x.ramGB))}</b></td><td>${esc(x.name)}${x.where ? `<br><span class="small">${esc(x.where)}</span>` : ""}</td><td>${x.downloadGB != null ? esc(gb(x.downloadGB)) : ""}</td><td>${esc(x.goodFor || "")}</td></tr>`).join("")}</table></div>
    <p class="small">Check your memory in Settings › About phone. If in doubt, start with the smallest model.</p>` : ""}
  ${phoneApps.length ? `<h3>Another option for phones</h3><div class="lgrid">${phoneApps.map(appCard).join("")}</div>` : ""}
  ${pcApps.length ? `<h3>On a laptop or PC</h3><div class="lgrid">${pcApps.map(appCard).join("")}</div>` : ""}
  ${(ai.pcSteps || []).length ? `<ol class="steps compact">${ai.pcSteps.map(x => `<li>${esc(x)}</li>`).join("")}</ol>` : ""}
  <aside class="callout warn"><strong>A helper, not a doctor</strong>${Array.isArray(ai.limits) ? `<ul>${ai.limits.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : `<p>${esc(ai.limits || AI_LIMITS)}</p>`}</aside>
  ${libAll[1] ? `<a class="statcard link" href="#/library">${statBlock("Everything in the library", libAll, "Browse every item, with sizes and install steps ›")}</a>` : ""}
  <p class="small">More detail in <a href="#/read/14">Volume 14</a>.</p>`);
});

route(/^digital\/([\w-]+)$/, async m => {
  let D; try { D = await digitalData(); } catch (e) { location.hash = "#/digital"; return; }
  const { dg, cat, dev } = D, list = dg.packages || [], i = list.findIndex(p => p.id === m[1]), p = list[i];
  if (!p) throw new Error("No package called " + m[1]);
  const prev = list[i - 1], next = list[i + 1], r = p.requirements || {};
  const step = (x, n) => { const it = cat._byId[x.ref];
    if (!it) return `<li class="pstep"><span class="n">${n}</span><span class="pic icotile">${ico("dl")}</span><div class="ps-b"><h3>${esc(x.ref)}${x.choice ? ` · ${esc(x.choice)}` : ""}</h3>${x.sizeMB ? `<div class="meta"><span class="tag">${fmtRange(mbRange(x.sizeMB))}</span></div>` : ""}</div></li>`;
    const verb = x.choice && /^(install|download|save|open|get|add|use)\b/i.test(x.choice) ? "" : isApp(it) ? "Install " : "Download ";
    return `<li class="pstep"><span class="n">${n}</span>${pic(it)}<div class="ps-b"><h3>${verb}${esc(it.name)}</h3>${x.choice ? `<p class="choice">${esc(x.choice)}</p>` : ""}
      <p>${esc(it.what || "")}</p><div class="meta">${x.sizeMB ? `<span class="tag">${fmtRange(mbRange(x.sizeMB))}</span>` : it.sizeText ? `<span class="tag">${esc(it.sizeText)}</span>` : ""}${it.requirements.needs && !/^(nothing|none|no )/i.test(it.requirements.needs) ? `<span class="tag" title="${esc(it.requirements.needs)}">Needs ${esc(it.requirements.needs.replace(/^./, c => c.toLowerCase()))}</span>` : ""}</div>
      <div class="acts">${actionBtns({ ...it, links: linksFor(it, p.device, x.links) }, 4)}${howBtn(it)}</div></div></li>`; };
  const extra = x => esc(typeof x === "string" ? x : x.name || x.t || x.text || "");
  setPage(p.title, `
  <section class="pkghero"><img src="${esc(imgSrc(p.image || PKG_IMG(p.id)))}" alt=""><div>
    <span class="kicker">Digital prep package</span><h1>${esc(p.title)}</h1><p>${esc(p.summary || "")}</p>
    <div class="meta">${chipsFor(r, dev(p.device))}${r.os ? `<span class="tag">${esc(r.os)}</span>` : ""}</div>
    ${p._total[1] ? `<div class="pc-size big"><span>Total download</span><b>${fmtRange(p._total)}</b></div>
    <p class="small">You'll need about <b>${fmtMB(p._total[1] * 1.2)}</b> free, to leave room for updates. Download on Wi-Fi, ideally overnight.</p>` : ""}</div></section>
  <h2>Step by step</h2>
  <ol class="psteps">${(p.items || []).map((x, k) => step(x, k + 1)).join("")}</ol>
  ${(p.extras || []).length ? `<section class="panel"><h3>Also worth saving</h3><ul class="plain">${p.extras.map(x => `<li>${ico("sparkle")}<span>${extra(x)}</span></li>`).join("")}</ul></section>` : ""}
  <p class="small">When it's all downloaded, switch on airplane mode and open each one to check it works.</p>
  <div class="pager">${prev ? `<a class="btn ghost small" href="#/digital/${esc(prev.id)}">‹ ${esc(prev.title)}</a>` : `<a class="btn ghost small" href="#/digital">‹ All packages</a>`}${next ? `<a class="btn ghost small" href="#/digital/${esc(next.id)}">${esc(next.title)} ›</a>` : `<a class="btn ghost small" href="#/digital">All packages ›</a>`}</div>`);
});

/* ---------- tools ---------- */
route(/^tools$/, async () => {
  setPage("Tools", `<div class="grid" style="margin-top:1rem">
   ${tile("#/tools/numbers", "phone", "Emergency numbers", "Tap to call", "urgent")}
   ${tile("#/tools/where", "pin", "My location", "Coordinates to read to 112")}
   ${tile("#/tools/flash", "light", "Light & SOS", "Screen torch and SOS signal")}
   ${tile("#/tools/whistle", "sound", "Whistle", "A loud tone to call for help")}
   ${tile("#/tools/compass", "compass", "Compass", "Uses the phone's sensor")}
   ${tile("#/tools/water", "drop", "Water calculator", "How much to store")}
   ${tile("#/wellbeing", "heart", "Wellbeing", "Breathing, movement, calm")}
   ${tile("#/plan/kit", "plan", "Kit dates", "Know what needs replacing")}
  </div>`);
});

route(/^tools\/numbers$/, async () => {
  const rows = await numbers(), em = mainLine(rows);
  const link = num => {
    if (/text/i.test(num)) { const m = num.match(/(\w+) to (\d+)/i); return m ? `sms:${m[2]}?&body=${m[1]}` : null; }
    const m = num.match(/\d[\d ]{2,}\d/); return m ? "tel:" + m[0].replace(/\s/g, "") : null;
  };
  setPage("Emergency numbers", `
  <div class="panel" style="text-align:center">${em.who ? `<p class="small" style="margin:0">${esc(em.who)}</p>` : ""}<div class="big-num">${esc(em.text)}</div>
   <a class="btn" style="background:var(--danger);color:#fff" href="tel:${esc(em.call)}">${ico("phone")}Call ${esc(em.call)}</a>
   <p class="small">Works from any phone, on any network, even without credit. Say which service, then your location.</p></div>
  <div class="panel">${rows.slice(1).map(r => { const l = link(r[1]);
     // rows without a number (e.g. "Your county council") are local: point to the household plan
     if (!String(r[1] || "").trim()) return `<div class="callrow"><div class="t"><b>${esc(r[0])}</b><span>${esc(r[2] || "")}. Add the number in your <a href="#/plan">plan</a>.</span></div></div>`;
     return `<div class="callrow"><div class="t"><b>${esc(r[0])}</b><span>${esc(r[2] || "")}</span></div>${l ? `<a class="btn small ghost" href="${l}">${esc(r[1])}</a>` : `<span class="small">${esc(r[1])}</span>`}</div>`; }).join("")}</div>
  <p class="small">${esc(edLabel())} edition · <button type="button" class="linkish" data-pick-country>Change country</button></p>
  <p class="small">If you can't say an address, open <a href="#/tools/where">My location</a> and read out the coordinates.</p>`);
});

route(/^tools\/where$/, async () => {
  setPage("My location", `<div class="panel" style="text-align:center" id="loc"><p>Uses your phone's GPS, which works without mobile signal. Stand outside or by a window for the best fix.</p><button id="go">${ico("pin")}Find my location</button></div>`);
  const dms = (v, p, n) => { const a = Math.abs(v), d = Math.floor(a), m = Math.floor((a - d) * 60), s = ((a - d - m / 60) * 3600).toFixed(1); return `${d}° ${m}′ ${s}″ ${v >= 0 ? p : n}`; };
  let watch = null; cleanup = () => watch !== null && navigator.geolocation.clearWatch(watch);
  $("#go").onclick = () => {
    if (!navigator.geolocation) { $("#loc").innerHTML = "<p>This device doesn't offer location.</p>"; return; }
    $("#loc").innerHTML = '<p class="muted">Getting a fix… this can take a minute outdoors.</p>';
    watch = navigator.geolocation.watchPosition(p => {
      const { latitude: la, longitude: lo, accuracy: ac } = p.coords;
      $("#loc").innerHTML = `<p class="small">Latitude, longitude</p><div class="big-num" style="font-size:1.9rem">${la.toFixed(5)}, ${lo.toFixed(5)}</div>
       <p>${dms(la, "N", "S")}<br>${dms(lo, "E", "W")}</p><p class="small">Accurate to about ${Math.round(ac)} m · updated ${new Date().toLocaleTimeString()}</p>
       <p class="small">Read the numbers to the call-taker slowly, including the minus sign if there is one (most of Ireland's longitude is negative, meaning West).</p>
       <button class="small ghost" id="cp">Copy</button>`;
      $("#cp").onclick = () => navigator.clipboard && navigator.clipboard.writeText(`${la.toFixed(5)}, ${lo.toFixed(5)}`).then(() => toast("Copied"));
    }, e => {
      const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
      const how = ios ? "On iPhone: Settings › Privacy &amp; Security › Location Services › turn it on, then Safari Websites › <b>While Using the App</b>. Then reload this page."
        : "On Android: tap the icon to the left of the web address (or ⋮ › Settings › Site settings), open <b>Permissions</b> › <b>Location</b> › <b>Allow</b>, and make sure Location is on in the phone's quick settings. Then reload this page.";
      const why = e.code === 1 ? "<b>Location isn't allowed for this site.</b>" : e.code === 3 ? "<b>No GPS fix yet.</b> Move outside or near a window and try again." : "<b>Location isn't available right now.</b> Check that Location is switched on.";
      $("#loc").innerHTML = `<aside class="callout warn" style="text-align:left"><p>${why}</p><p>${how}</p></aside><button id="go2">Try again</button>`;
      $("#go2").onclick = () => render();
    }, { enableHighAccuracy: true, maximumAge: 5000, timeout: 120000 });
  };
});

async function wakeLock() { try { return navigator.wakeLock ? await navigator.wakeLock.request("screen") : null; } catch (e) { return null; } }
route(/^tools\/flash$/, async () => {
  setPage("Light & SOS", `<div class="panel"><p>Turns the whole screen into a light. For the brightest light, turn your screen brightness up first.</p>
   <div class="chips"><button id="steady">${ico("light")}Steady light</button><button id="sos" class="ghost">SOS signal</button></div>
   <p class="small">SOS is three short, three long, three short flashes (··· ––– ···), repeated. It's understood worldwide. Your phone's own torch is brighter: use it too if you can.</p></div>`);
  let timer = null, lock = null;
  const ov = document.createElement("div"); ov.className = "flash";
  const stop = () => { clearTimeout(timer); ov.remove(); lock && lock.release && lock.release(); lock = null; };
  ov.innerHTML = '<button>Tap to stop</button>'; ov.addEventListener("click", stop);
  cleanup = stop;
  $("#steady").onclick = async () => { document.body.appendChild(ov); ov.classList.add("on"); lock = await wakeLock(); };
  $("#sos").onclick = async () => {
    document.body.appendChild(ov); lock = await wakeLock();
    const u = 250, seq = [];
    const add = (on, off) => seq.push([1, on], [0, off]);
    [1, 1, 1].forEach(() => add(u, u)); seq[seq.length - 1][1] = 3 * u;
    [1, 1, 1].forEach(() => add(3 * u, u)); seq[seq.length - 1][1] = 3 * u;
    [1, 1, 1].forEach(() => add(u, u)); seq[seq.length - 1][1] = 7 * u;
    let i = 0; const step = () => { const [on, d] = seq[i++ % seq.length]; ov.classList.toggle("on", !!on); timer = setTimeout(step, d); }; step();
  };
});

route(/^tools\/whistle$/, async () => {
  setPage("Whistle", `<div class="panel" style="text-align:center"><p>Plays a loud, high tone through the speaker. A real whistle carries further and never runs out of battery: keep one in every grab bag.</p>
   <div class="chips" style="justify-content:center"><button id="hold">${ico("sound")}Hold to sound</button><button id="dist" class="ghost">Distress pattern</button><button id="off" class="ghost">Stop</button></div>
   <p class="small">The distress pattern is six blasts, then a minute's pause, repeated. Three blasts is the reply.</p></div>`);
  let ctx = null, osc = null, t = null;
  const on = () => { ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); if (osc) return; osc = ctx.createOscillator(); const g = ctx.createGain(); osc.type = "square"; osc.frequency.value = 3150; g.gain.value = .9; osc.connect(g).connect(ctx.destination); osc.start(); };
  const offT = () => { if (osc) { osc.stop(); osc = null; } };
  const stopAll = () => { clearTimeout(t); offT(); };
  cleanup = stopAll;
  const h = $("#hold");
  ["pointerdown"].forEach(e => h.addEventListener(e, ev => { ev.preventDefault(); on(); }));
  ["pointerup", "pointerleave", "pointercancel"].forEach(e => h.addEventListener(e, offT));
  $("#off").onclick = stopAll;
  $("#dist").onclick = () => { stopAll(); let n = 0; const step = () => { if (n < 12) { (n % 2 ? offT : on)(); n++; t = setTimeout(step, n % 2 ? 1500 : 1000); } else { offT(); n = 0; t = setTimeout(step, 60000); } }; step(); };
});

route(/^tools\/compass$/, async () => {
  setPage("Compass", `<div class="panel" style="text-align:center"><div class="compass"><svg class="dial" id="dial" viewBox="0 0 200 200">
   <circle cx="100" cy="100" r="96" fill="var(--card)" stroke="var(--line)" stroke-width="3"/>
   ${[...Array(36)].map((_, i) => `<line x1="100" y1="8" x2="100" y2="${i % 9 ? 16 : 24}" stroke="var(--muted)" stroke-width="${i % 9 ? 1.5 : 3}" transform="rotate(${i * 10} 100 100)"/>`).join("")}
   <text x="100" y="44" text-anchor="middle" font-size="22" font-weight="800" fill="var(--danger)">N</text>
   <text x="160" y="107" text-anchor="middle" font-size="18" font-weight="700" fill="var(--ink)">E</text>
   <text x="100" y="170" text-anchor="middle" font-size="18" font-weight="700" fill="var(--ink)">S</text>
   <text x="40" y="107" text-anchor="middle" font-size="18" font-weight="700" fill="var(--ink)">W</text></svg>
   <svg viewBox="0 0 200 200" style="position:absolute;inset:0"><path d="M100 30l10 70h-20z" fill="var(--danger)"/><circle cx="100" cy="100" r="6" fill="var(--ink)"/></svg></div>
   <div class="big-num" id="hd">–</div><button id="start">${ico("compass")}Start compass</button>
   <aside class="callout warn" id="cmsg" hidden style="text-align:left"></aside>
   <p class="small">Hold the phone flat, away from metal and magnets. If it seems wrong, move the phone in a figure-of-eight to recalibrate. This shows magnetic north, which in Ireland is within a few degrees of true north. A real button compass doesn't need a battery.</p></div>`);
  const show = h => {
    h = (h + 360) % 360; $("#dial").style.transform = `rotate(${-h}deg)`;
    const d = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(h / 45) % 8]; $("#hd").textContent = `${Math.round(h)}° ${d}`;
    got = true;
  };
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const help = ios
    ? "On iPhone: tap <b>Start compass</b> and choose <b>Allow</b>. If you said no before, close Safari fully (swipe it away), reopen this page and tap Start again. Check Settings › Privacy &amp; Security › Location Services › System Services › Compass Calibration is on."
    : "On Android: tap the icon to the left of the web address (or ⋮ › Settings › Site settings), open <b>Permissions</b> and set <b>Motion sensors</b> to <b>Allow</b>, then reload this page. In the installed app: long-press the app icon › App info › Permissions.";
  const msg = html => { const m = $("#cmsg"); if (m) { m.innerHTML = html; m.hidden = false; } };
  let got = false, sensor = null, timer = null;
  const handler = e => {
    const h = e.webkitCompassHeading != null ? e.webkitCompassHeading : (e.absolute || e.type === "deviceorientationabsolute") && e.alpha != null ? 360 - e.alpha : null;
    if (h != null) show(h);
  };
  cleanup = () => { removeEventListener("deviceorientationabsolute", handler); removeEventListener("deviceorientation", handler); if (sensor) try { sensor.stop(); } catch (e) {} clearTimeout(timer); };
  // Say up front if the browser has already been told to block motion sensors
  (async () => { try { if (navigator.permissions) { const st = await Promise.all(["magnetometer", "accelerometer", "gyroscope"].map(n => navigator.permissions.query({ name: n }).then(r => r.state).catch(() => "unknown")));
    if (st.includes("denied")) msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); } } catch (e) {} })();
  const useEvents = () => { if ("ondeviceorientationabsolute" in window) addEventListener("deviceorientationabsolute", handler); else addEventListener("deviceorientation", handler); };
  $("#start").onclick = async () => {
    $("#cmsg").hidden = true;
    // iPhone/iPad: Safari only shows its permission prompt from a button tap like this one
    if (window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === "function") {
      let r = "denied"; try { r = await DeviceOrientationEvent.requestPermission(); } catch (e) {}
      if (r !== "granted") { msg(`<b>Compass access wasn't allowed.</b> ${help}`); return; }
      useEvents();
    } else if ("AbsoluteOrientationSensor" in window) {
      // Chrome/Android: the sensor API asks for (or reports blocked) motion-sensor permission
      try {
        sensor = new AbsoluteOrientationSensor({ frequency: 20, referenceFrame: "device" });
        sensor.addEventListener("reading", () => { const [x, y, z, w] = sensor.quaternion; const a = Math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)) * 180 / Math.PI; show(360 - a); });
        sensor.addEventListener("error", ev => { sensor = null; if (ev.error && ev.error.name === "NotAllowedError") msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); else useEvents(); });
        sensor.start();
      } catch (e) { sensor = null; if (e && e.name === "SecurityError") msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); else useEvents(); }
    } else useEvents();
    $("#start").textContent = "Starting…";
    timer = setTimeout(() => { const b = $("#start"); if (!b) return;
      if (got) { b.hidden = true; return; }
      b.textContent = "Try again"; $("#hd").textContent = "–";
      if ($("#cmsg").hidden) msg(`<b>No compass reading yet.</b> This needs a phone or tablet with a compass sensor (most have one; laptops don't). ${help}`);
    }, 3000);
  };
});

route(/^tools\/water$/, async () => {
  const s = store.get("water", { p: 2, d: 3 });
  setPage("Water calculator", `<div class="panel"><p>Plan on at least <b>3 litres per person per day</b> for drinking and food (Volume 3), plus extra for washing and flushing.</p>
   <label for="wp">People in the house</label><input id="wp" type="number" min="1" max="30" value="${s.p}" inputmode="numeric">
   <label for="wd">Days to cover</label><input id="wd" type="number" min="1" max="60" value="${s.d}" inputmode="numeric">
   <div id="wr" style="margin-top:1rem"></div></div>
   <p class="small">Store tap water in clean food-grade containers and replace it every six months. If you're on a well, store more: the pump stops when the power does. <a href="#/read/3">Read Volume 3</a>.</p>`);
  const calc = () => { const p = Math.max(1, +$("#wp").value || 1), d = Math.max(1, +$("#wd").value || 1), l = p * d * 3; store.set("water", { p, d });
    $("#wr").innerHTML = `<div class="big-num">${l} litres</div><p>for drinking and food. That's about <b>${Math.ceil(l / 20)}</b> × 20-litre containers, or <b>${Math.ceil(l / 2)}</b> × 2-litre bottles.</p>`; };
  $("#wp").oninput = $("#wd").oninput = calc; calc();
});

/* ---------- wellbeing ---------- */
const EX = [["ex-march", "March on the spot", "Lift knees, swing arms."], ["ex-squat", "Sit-to-stand", "Stand up from a chair and sit back down slowly."],
  ["ex-wallpush", "Wall press-ups", "Hands on the wall at shoulder height, bend elbows, push back."], ["ex-lunge", "Supported lunges", "Hold a chair, step forward and bend both knees a little. Swap sides halfway."],
  ["ex-plank", "Plank", "On forearms and knees (or toes), body straight. Rest if you need to."], ["ex-hamstring", "Hamstring stretch", "Sit, one leg straight, reach towards your toes. Swap halfway."],
  ["ex-catcow", "Cat-cow", "On hands and knees, slowly round then arch your back with each breath."], ["ex-chest", "Doorway chest stretch", "Forearms on the door frame, lean gently through."]];
route(/^wellbeing$/, async () => {
  setPage("Wellbeing", `<p class="muted" style="margin-top:1rem">Small daily habits keep a household steady through a long outage, and through ordinary weeks too.</p>
   <div class="grid">${tile("#/wellbeing/breathe", "wind", "Box breathing", "4 minutes to settle your body")}${tile("#/wellbeing/move", "run", "10-minute movement", "Eight gentle exercises, timed")}${tile("#/wellbeing/calm", "leaf", "Calm practices", "Grounding, body scan, sleep")}</div>
   <section class="panel"><h3>Talk to someone</h3><div class="callrow"><div class="t"><b>Samaritans</b><span>Any time, free, confidential</span></div><a class="btn small ghost" href="tel:116123">116 123</a></div>
   <div class="callrow"><div class="t"><b>Text About It</b><span>Text HELLO, any time</span></div><a class="btn small ghost" href="sms:50808?&body=HELLO">50808</a></div>
   <div class="callrow"><div class="t"><b>Childline</b><span>For under-18s</span></div><a class="btn small ghost" href="tel:1800666666">1800 66 66 66</a></div></section>
   <p class="small">Games, routines and keeping children's spirits up: <a href="#/read/13">Volume 13</a>.</p>`);
});
route(/^wellbeing\/breathe$/, async () => {
  setPage("Box breathing", `<div class="panel timer"><p>Breathe in for 4, hold for 4, out for 4, hold for 4. Follow the circle. Four minutes is plenty.</p>
   <div class="breath" id="b">Ready</div><div class="small" id="bc">&nbsp;</div><button id="go">Start</button></div>
   <p class="small">If you feel light-headed, stop and breathe normally. Slow breathing is a quick way to calm a racing heart before you deal with a problem, or to help a child settle.</p>`);
  let t = null, run = false, lock = null; const b = $("#b");
  const stop = () => { clearTimeout(t); run = false; lock && lock.release && lock.release(); };
  cleanup = stop;
  $("#go").onclick = async () => {
    if (run) { stop(); $("#go").textContent = "Start"; b.textContent = "Ready"; b.style.transform = "scale(.6)"; return; }
    run = true; $("#go").textContent = "Stop"; lock = await wakeLock();
    const phases = [["Breathe in", "scale(1)"], ["Hold", "scale(1)"], ["Breathe out", "scale(.6)"], ["Hold", "scale(.6)"]];
    let i = 0; const end = Date.now() + 4 * 60000;
    const step = () => { if (!run) return; if (Date.now() > end) { stop(); b.textContent = "Well done"; $("#go").textContent = "Start"; return; }
      const [w, tr] = phases[i++ % 4]; b.textContent = w; b.style.transform = tr; $("#bc").textContent = `${Math.ceil((end - Date.now()) / 60000)} min left`; t = setTimeout(step, 4000); };
    step();
  };
});
route(/^wellbeing\/move$/, async () => {
  const WORK = 50, REST = 20;
  setPage("10-minute movement", `<div class="panel timer" id="tm"><p>Eight gentle exercises, ${WORK} seconds each with ${REST} seconds' rest. Go at your own pace; it's fine to sit some out.</p>
   <button id="go">${ico("run")}Start</button></div>
   <div class="cards">${EX.map(([im, t, d]) => `<div class="card"><img src="/img/${im}.jpg" alt=""><h5>${t}</h5><p>${d}</p></div>`).join("")}</div>
   <p class="small">Stop if anything hurts, and check with your GP before starting new exercise if you have a heart or joint condition.</p>`);
  let t = null, lock = null; cleanup = () => { clearInterval(t); lock && lock.release && lock.release(); };
  const beep = () => { try { const c = new (window.AudioContext || window.webkitAudioContext)(), o = c.createOscillator(); o.frequency.value = 880; o.connect(c.destination); o.start(); o.stop(c.currentTime + .15); } catch (e) {} };
  $("#go").onclick = async () => {
    lock = await wakeLock();
    const plan = []; EX.forEach((e, i) => { plan.push(["work", e, WORK]); if (i < EX.length - 1) plan.push(["rest", EX[i + 1], REST]); });
    let i = 0, left = plan[0][2];
    const draw = () => { const [k, e] = plan[i]; $("#tm").innerHTML = `<p class="small">${k === "work" ? `Exercise ${EX.indexOf(e) + 1} of 8` : "Rest · next up"}</p><img src="/img/${e[0]}.jpg" alt=""><h3 style="margin:.3em 0">${e[1]}</h3><p class="small">${e[2]}</p>
       <div class="count">${left}</div><div class="bar"><i style="width:${100 * (1 - left / plan[i][2])}%"></i></div><button class="ghost small" id="sk" style="margin-top:10px">Skip</button>`;
      $("#sk").onclick = () => { left = 0; tick(); }; };
    const tick = () => { if (left <= 0) { i++; beep(); if (i >= plan.length) { clearInterval(t); $("#tm").innerHTML = '<h3>All done</h3><p>Ten minutes of movement. Same time tomorrow?</p><a class="btn" href="#/wellbeing">Back</a>'; return; } left = plan[i][2]; } draw(); left--; };
    beep(); tick(); t = setInterval(tick, 1000);
  };
});
route(/^wellbeing\/calm$/, async () => {
  const P2 = [["5-4-3-2-1 grounding", "When worry is running away with you. Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell and 1 you can taste. Works well with children too."],
    ["Three-minute body scan", "Sit or lie down. Move your attention slowly from your toes to the top of your head, noticing tension and letting each part soften as you breathe out."],
    ["Worry time", "Write worries down as they come, then deal with them all in one 15-minute slot each day. Outside that slot, tell yourself: it's on the list."],
    ["Mindful cuppa", "Make a hot drink and give it your full attention: the warmth of the mug, the smell, the taste. A small reset in a long day."],
    ["Three good things", "Each evening, everyone in the house names three things that went well or that they're grateful for. Keeps morale up in a long outage."],
    ["Sleep in a power cut", "Keep a routine: same bedtime, warm layers, a hat in a cold room. Get daylight in the morning, and keep screens out of the bedroom so phones stay charged."],
    ["Get outside", "A short walk in daylight lifts mood and helps sleep. Check on a neighbour on the way."]];
  setPage("Calm practices", `<div style="margin-top:1rem">${P2.map(([t, d]) => `<section class="panel"><h3>${t}</h3><p>${d}</p></section>`).join("")}</div>
   <p class="small">If you or someone at home is struggling, talk to your GP, or call Samaritans on <a href="tel:116123">116 123</a> any time.</p>`);
});

/* ---------- plan: household trackers, stored on this device only ---------- */
/* Each tracker keeps one object in localStorage (via store): household, neighbours, pantry, waterlog, homelog, outage, kit.
   Older versions saved a flat "plan" object and a "kit" list; migratePlan() turns those into the new household tracker
   the first time the Plan tab opens, and leaves the old keys in place as a safety copy. */
/* the Workbook PDF of the chosen edition (/pdf/<cc>/) */
const workbook = () => pdfUrl("RAH-Workbook.pdf");
const isoDay = (d = new Date()) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const nowLocal = (d = new Date()) => `${isoDay(d)}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
const daysTo = d => d ? Math.round((new Date(d + "T00:00") - new Date(isoDay() + "T00:00")) / 864e5) : null;
const addMonths = (d, m) => { if (!d || !m) return ""; const x = new Date(d + "T00:00"); if (isNaN(x)) return ""; x.setMonth(x.getMonth() + +m); return isoDay(x); };
const fmtD = d => { if (!d) return ""; const x = new Date(d.length > 10 ? d : d + "T00:00"); return isNaN(x) ? d : x.toLocaleDateString("en-IE", { day: "numeric", month: "short", year: "numeric" }); };
const fmtT = t => { const x = new Date(t); return isNaN(x) ? "" : x.toLocaleString("en-IE", { weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }); };
const dur = ms => { const m = Math.max(0, Math.round(ms / 6e4)), h = Math.floor(m / 60), d = Math.floor(h / 24);
  return d ? `${d} d ${h % 24} h` : h ? `${h} h ${pad(m % 60)} min` : `${m} min`; };
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
const getP = (o, p) => p.split(".").reduce((a, k) => a == null ? a : a[k], o);
const setP = (o, p, v) => { const ks = p.split("."); let a = o;
  for (let i = 0; i < ks.length - 1; i++) { if (a[ks[i]] == null) a[ks[i]] = /^\d+$/.test(ks[i + 1]) ? [] : {}; a = a[ks[i]]; }
  a[ks[ks.length - 1]] = v; };
const num = v => +v || 0;
const plural = (n, w, ws = w + "s") => `${n} ${n === 1 ? w : ws}`;
/* status badge for a due date: over / due (within `soon` days) / ok */
const dueCls = (n, soon = 30) => n == null ? "" : n < 0 ? "over" : n <= soon ? "due" : "ok";
const dueTxt = n => n == null ? "" : n < 0 ? `${plural(-n, "day")} overdue` : n === 0 ? "Due today" : `Due in ${plural(n, "day")}`;
const badge = (cls, txt) => txt ? `<span class="badge ${cls}">${esc(txt)}</span>` : "";

/* form fields: every input carries data-p, the path of the value inside the tracker's state */
function fld(p, label, v, o = {}) {
  const id = "f-" + p.replace(/\./g, "-");
  const a = `id="${id}" data-p="${p}"${o.ph ? ` placeholder="${esc(o.ph)}"` : ""}${o.attrs ? " " + o.attrs : ""}`;
  let ctl;
  if (o.type === "area") ctl = `<textarea ${a} rows="${o.rows || 2}">${esc(v == null ? "" : v)}</textarea>`;
  else if (o.type === "select") ctl = `<select ${a}>${o.opts.map(x => `<option${x === v ? " selected" : ""}>${esc(x)}</option>`).join("")}</select>`;
  else ctl = `<input ${a} type="${o.type || "text"}" value="${esc(v == null ? "" : v)}"${o.type === "number" ? ' inputmode="decimal"' : ""}${o.type === "tel" ? ' inputmode="tel"' : ""}>`;
  return `<div class="fl ${o.cls || ""}"><label for="${id}">${label}</label>${ctl}</div>`;
}
const tickbox = (p, label, on) => `<label class="tick"><input type="checkbox" data-p="${p}"${on ? " checked" : ""}><span>${esc(label)}</span></label>`;
const delBtn = (list, i, what = "entry") => `<button type="button" class="ghost small noprint del" data-act="del" data-list="${list}" data-i="${i}" aria-label="Remove this ${what}">Remove</button>`;
const addBtn = (list, tpl, label) => `<button type="button" class="small ghost noprint" data-act="add" data-list="${list}" data-tpl="${tpl}">+ ${label}</button>`;
const recHead = (title, extra = "") => `<div class="rec-h"><h3>${title}</h3>${extra}</div>`;
const wbNote = forms => `<p class="small wbnote">Paper version: <a href="${workbook()}" target="_blank" rel="noopener">Household Workbook</a>, ${forms}.</p>`;

/* -------- defaults and migration -------- */
const HH_PLACES = ["Water stopcock (inside)", "Water stopcock (outside / road)", "Gas meter and shut-off valve", "Fuse board / main switch",
  "Oil tank and valve / heat source", "Well pump / pressure switch", "Torches and batteries", "First-aid kit", "Grab bags", "Stored water",
  "Spare keys", "Important documents", "Emergency cash"];
const HH_CONTACTS = ["GP / surgery", "Out-of-hours doctor", "Pharmacy", "County council", "Electricity network (power cuts)", "Heating oil / gas supplier",
  "Plumber", "Electrician", "Home insurer (claims)", "Neighbour", "Family", "Work", "School / crèche / childminder", "Vet"];
const HH_ROLES = ["Calls 112 or 999", "Gets children and anyone who needs help", "Brings the grab bags and medicines", "Turns off gas, water or power",
  "Looks after pets", "Checks on neighbours", "Calls the out-of-area contact", "Collects children from school"];
const NEEDS = [["walk", "Stairs / walking"], ["hear", "Hearing"], ["see", "Sight"], ["mem", "Memory"], ["power", "Equipment needing power"], ["cold", "Medicines kept cold"]];
const newPerson = () => ({ id: uid(), name: "", dob: "", mobile: "", blood: "", cond: "", meds: "", allergies: "", gp: "", pharmacy: "", needs: {}, notes: "" });
const hhDefault = () => ({ v: 2, people: [newPerson()], pets: [], meet: { near: {}, local: {}, away: {} }, ooa: {},
  roles: HH_ROLES.map(job => ({ job, who: "", backup: "" })), places: HH_PLACES.map(what => ({ what, where: "", how: "", shown: false })),
  contacts: HH_CONTACTS.map(who => ({ who, name: "", phone: "", notes: "" })), notes: "" });
/* the old flat plan used its field labels as keys */
function householdFrom(old) {
  const h = hhDefault(); if (!old || typeof old !== "object") return h;
  const g = k => (old[k] || "").trim();
  const placeMap = { "Gas meter & shut-off valve": "Gas meter and shut-off valve", "Oil tank & valve": "Oil tank and valve / heat source",
    "Well pump / pressure switch (if any)": "Well pump / pressure switch", "Torches & batteries": "Torches and batteries" };
  for (const k of ["Water stopcock (inside)", "Water stopcock (outside / road)", "Gas meter & shut-off valve", "Oil tank & valve", "Fuse board / main switch",
    "Well pump / pressure switch (if any)", "Torches & batteries", "First-aid kit", "Grab bags", "Stored water", "Spare keys", "Important documents", "Emergency cash"]) {
    if (!g(k)) continue;
    const name = placeMap[k] || k, row = h.places.find(r => r.what === name);
    if (row) row.where = g(k); else h.places.push({ what: name, where: g(k), how: "", shown: false });
  }
  h.meet.near.place = g("1. Just outside the house (fire)");
  h.meet.local.place = g("2. In our area (can't get home)");
  h.meet.away.place = g("3. Out of area (evacuation)");
  h.ooa.name = g("Out-of-area contact person & number");
  const numMap = { "GP & out-of-hours": "GP / surgery", "Pharmacy": "Pharmacy", "County council": "County council",
    "Oil supplier / plumber / electrician": "Plumber", "Neighbours": "Neighbour", "Work / school / childminder": "Work" };
  for (const [k, who] of Object.entries(numMap)) if (g(k)) {
    if (k === "Oil supplier / plumber / electrician" || k === "Work / school / childminder" || k === "GP & out-of-hours") h.contacts.push({ who: k, name: "", phone: g(k), notes: "" });
    else { const row = h.contacts.find(r => r.who === who); row.phone = g(k); }
  }
  const care = ["Medical equipment needing power", "Medicines that must stay cold", "Mobility / hearing / sight", "Babies & young children",
    "Pets & animals", "Elderly neighbours we check on"].filter(g).map(k => `${k}: ${g(k)}`);
  h.notes = [care.length ? "Extra help we need to plan for\n" + care.join("\n") : "", g("notes")].filter(Boolean).join("\n\n");
  h.migrated = isoDay();
  return h;
}
const KIT = ["Stored water (refresh)", "Torch and radio batteries", "First-aid kit", "Medicines in grab bags", "Tinned and dry food", "Gas cartridges",
  "Power banks (charge)", "Smoke and CO alarm test", "Fire extinguisher / blanket check", "Baby supplies / pet food"];
const KIT_MORE = ["Grab bag: children's clothes size", "Car winter kit", "Spare glasses / contact lenses", "Cash in small notes", "Water filter cartridge",
  "Generator fuel (rotate)", "Candles and matches", "Documents copies up to date"];
function migratePlan() {
  if (store.get("household", null)) return;
  const old = store.get("plan", null);
  store.set("household", householdFrom(old));
}

/* -------- the other trackers' defaults -------- */
const PANTRY_CATS = ["Water", "Tins", "Dry goods", "Breakfast", "Snacks", "Ready meals", "Baby", "Pet", "Hygiene", "Medicines", "Fuel and batteries", "Other"];
const HOME_JOBS = [["Test smoke and CO alarms", 1], ["Boiler or heat pump service", 12], ["Chimney / flue swept", 12], ["Gutters and drains cleared", 12],
  ["Turn the stopcock off and on (check it moves)", 6], ["Oil tank and bund checked", 6], ["Generator / power station test run", 3],
  ["Fire extinguisher / blanket check", 6], ["Sump pump / flood barriers tested", 6]];
const DEFAULTS = {
  household: hhDefault,
  neighbours: () => ({ by: "", people: [], log: [] }),
  pantry: () => ({ items: [] }),
  waterlog: () => ({ people: 2, days: 3, per: 3, cont: [], out: null, use: [] }),
  homelog: () => ({ jobs: HOME_JOBS.map(([what, every]) => ({ what, every, last: "", next: "", who: "" })), inc: [] }),
  outage: () => ({ outs: [] }),
  kit: () => KIT.map(n => ({ n, d: "" }))
};
const loadT = k => { let v = store.get(k, null); if (v == null) v = DEFAULTS[k](); return v; };

/* -------- shared page scaffold: fields bind to state, actions redraw, toolbar prints / saves / loads -------- */
function exportJSON(keys, name) {
  const data = {}; keys.forEach(k => data[k] = loadT(k));
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify({ app: "ready-at-home", v: 2, saved: new Date().toISOString(), data }, null, 1)], { type: "application/json" }));
  a.download = `ready-at-home-${name}-${isoDay()}.json`; document.body.appendChild(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
/* returns {key: value} for whatever the file holds; understands the old {plan, kit} format too */
function readBackup(o) {
  if (!o || typeof o !== "object") throw new Error("bad");
  if (o.app === "ready-at-home" && o.data && typeof o.data === "object") return o.data;
  if ("plan" in o || "kit" in o) { const r = {}; if (o.plan) r.household = householdFrom(o.plan); if (Array.isArray(o.kit)) r.kit = o.kit; return r; }
  throw new Error("bad");
}
async function importJSON(file, keys) {
  try {
    const got = readBackup(JSON.parse(await file.text()));
    const ks = keys.filter(k => k in got);
    if (!ks.length) { toast("That file has nothing for this page"); return false; }
    if (!confirm(`Replace what's saved on this device with the copy from the file? (${ks.length === 1 ? "this page" : ks.length + " sections"})`)) return false;
    let ok = true; ks.forEach(k => { ok = store.set(k, got[k]) && ok; });
    toast(ok ? "Copy loaded" : "Couldn't save on this device"); return true;
  } catch (e) { toast("That file couldn't be read"); return false; }
}
const toolbar = (wb) => `<div class="plan-bar noprint">
   <button type="button" id="pprint">${ico("pdf")}Print</button>
   <button type="button" class="ghost" id="pexp">${ico("dl")}Save a copy</button>
   <label class="btn ghost">Load a copy<input type="file" id="pimp" accept=".json,application/json" hidden></label></div>
   ${wb ? wbNote(wb) : ""}`;
const printHead = t => `<div class="print-head"><b>Ready at Home</b><span>${esc(t)} · printed ${fmtD(isoDay())}</span></div>`;
const COMMON_ACT = {
  add(ctx, b) { const arr = getP(ctx.st, b.dataset.list) || (setP(ctx.st, b.dataset.list, []), getP(ctx.st, b.dataset.list));
    arr.push(ctx.tpl[b.dataset.tpl]()); ctx.focusLast = b.dataset.list; },
  del(ctx, b) { const arr = getP(ctx.st, b.dataset.list), i = +b.dataset.i, it = arr[i];
    const filled = it && typeof it === "object" && Object.entries(it).some(([k, v]) => k !== "id" && v && typeof v !== "object" && !(k in ctx.keepOnDel));
    if (filled && !confirm("Remove this entry? This can't be undone.")) return "none";
    arr.splice(i, 1); }
};
function planPage(o) {
  migratePlan();
  const ctx = { key: o.key, st: loadT(o.key), tpl: o.tpl || {}, keepOnDel: o.keepOnDel || {}, ui: {} };
  ctx.save = () => { store.set(o.key, ctx.st) || toast("Couldn't save on this device"); };
  setPage(o.title, `<div class="plan">${printHead(o.title)}
   <header class="pagehead plan-head"><span class="kicker">My plan · saved on this device</span><h1>${o.title}</h1><p class="lede">${o.lede}</p></header>
   <div id="pb"></div>${toolbar(o.wb)}</div>`);
  const pb = $("#pb");
  ctx.draw = () => {
    pb.innerHTML = o.body(ctx.st, ctx);
    if (ctx.focusLast) { const f = pb.querySelector(`[data-p^="${ctx.focusLast}.${(getP(ctx.st, ctx.focusLast) || []).length - 1}."]`); if (f) { f.focus(); f.scrollIntoView({ block: "center" }); } ctx.focusLast = null; }
    o.after && o.after(ctx);
  };
  ctx.draw();
  pb.addEventListener("input", e => {
    const t = e.target;
    if (t.dataset.p) {
      const v = t.type === "checkbox" ? t.checked : t.type === "number" ? (t.value === "" ? "" : +t.value) : t.value;
      setP(ctx.st, t.dataset.p, v); ctx.save(); if (t.tagName === "INPUT" && t.type !== "checkbox") t.setAttribute("value", t.value); o.live && o.live(ctx, t);
    } else if (t.dataset.f !== undefined && o.filter) o.filter(ctx, t);
  });
  pb.addEventListener("click", e => {
    const b = e.target.closest("[data-act]"); if (!b) return;
    const f = (o.act && o.act[b.dataset.act]) || COMMON_ACT[b.dataset.act]; if (!f) return;
    e.preventDefault();
    const r = f(ctx, b);
    if (r === "none") return;
    ctx.save(); if (r !== false) ctx.draw();
  });
  $("#pprint").onclick = () => print();
  $("#pexp").onclick = () => exportJSON([o.key], o.key);
  $("#pimp").onchange = async e => { if (e.target.files[0] && await importJSON(e.target.files[0], [o.key])) render(); e.target.value = ""; };
  if (o.timer) { const t = setInterval(() => o.timer(ctx), 30000); cleanup = () => clearInterval(t); }
  return ctx;
}

/* -------- hub -------- */
function planStatus() {
  const s = {};
  const hh = loadT("household");
  const ppl = (hh.people || []).filter(p => p.name).length, mp = ["near", "local", "away"].filter(k => hh.meet && hh.meet[k] && hh.meet[k].place).length;
  s.household = ppl ? `${plural(ppl, "person", "people")} · ${mp} of 3 meeting points` : "Start with the people at home";
  const nb = loadT("neighbours"), last = (nb.log || [])[0];
  s.neighbours = (nb.people || []).length ? `${plural(nb.people.length, "neighbour")}${last ? ` · last check ${fmtT(last.t)}` : ""}` : "Who you'll check on, and a log";
  const pi = loadT("pantry").items || [];
  const low = pi.filter(i => i.min !== "" && i.min != null && num(i.qty) < num(i.min)).length, soon = pi.filter(i => { const d = daysTo(i.bb); return d != null && d <= 30; }).length;
  s.pantry = pi.length ? `${plural(pi.length, "item")}${low ? ` · ${low} low` : ""}${soon ? ` · ${soon} to use soon` : ""}` : "What you have, where, and best-before";
  s.pantryWarn = !!(low || soon);
  const w = loadT("waterlog"), stored = (w.cont || []).reduce((a, c) => a + num(c.l), 0), need = num(w.people) * num(w.days) * num(w.per || 3);
  s.waterlog = w.out && !w.out.end ? "Outage log running" : (w.cont || []).length ? `${stored} of ${need} litres stored` : "Stored water and outage use";
  s.waterWarn = (w.cont || []).some(c => { const d = daysTo(c.refresh); return d != null && d < 0; }) || (w.out && !w.out.end);
  const jobs = (loadT("homelog").jobs || []).map(j => daysTo(j.next || addMonths(j.last, j.every))).filter(n => n != null && n <= 30).length;
  s.homelog = jobs ? `${plural(jobs, "job")} due in the next 30 days` : "Servicing, repairs and incidents";
  s.homeWarn = !!jobs;
  const o = loadT("outage").outs || [], cur = o.find(x => !x.stop);
  s.outage = cur ? `Power off since ${fmtT(cur.start)}` : o.length ? `${plural(o.length, "outage")} logged` : "Times, temperatures, generator";
  s.outWarn = !!cur;
  const k = loadT("kit"), over = k.filter(x => { const d = daysTo(x.d); return d != null && d < 0; }).length, due = k.filter(x => { const d = daysTo(x.d); return d != null && d >= 0 && d <= 60; }).length;
  s.kit = over || due ? [over ? `${over} overdue` : "", due ? `${due} due soon` : ""].filter(Boolean).join(" · ") : "What needs checking or replacing";
  s.kitWarn = !!(over || due);
  return s;
}
const PLAN_TILES = [["household", "home", "Household plan", "Forms 1–3"], ["neighbours", "users", "Neighbours", "Form 5"], ["pantry", "box", "Pantry", "Form 6"],
  ["water", "drop", "Water", "Form 7"], ["home", "tools", "Home log", "Forms 9–10"], ["outage", "bolt", "Power cut log", "Form 11"], ["kit", "bag", "Kit dates", "Form 12"]];
const TILE_KEY = { household: "household", neighbours: "neighbours", pantry: "pantry", water: "waterlog", home: "homelog", outage: "outage", kit: "kit" };
const TILE_WARN = { pantry: "pantryWarn", water: "waterWarn", home: "homeWarn", outage: "outWarn", kit: "kitWarn" };
route(/^plan$/, async () => {
  migratePlan();
  const s = planStatus();
  setPage("My plan", `<div class="plan">
  <header class="pagehead"><span class="kicker">My plan</span><h1>Your household, in one place</h1>
   <p class="lede">Fill these in once, then keep them up to date. They're saved on this phone or computer only and work with no signal.</p></header>
  <div class="ptiles">${PLAN_TILES.map(([r, icon, t, f]) => `<a class="ptile${s[TILE_WARN[r]] ? " warn" : ""}" href="#/plan/${r}">${ico(icon)}<span class="t"><b>${t}</b><span>${esc(s[TILE_KEY[r]])}</span></span><span class="f">${f}</span></a>`).join("")}</div>
  <section class="panel wbpanel"><div class="wb-pic" aria-hidden="true">${ico("pdf")}</div><div><h3>Household Workbook</h3>
   <p>The same forms on paper: 32 full A4 pages with room to write by hand, plus fire-escape grids, a medicines dose chart and a medical sheet for responders. Print the pages you need, as often as you need them.</p>
   <div class="acts"><a class="btn small" href="${workbook()}" download>${ico("dl")}Download the Workbook</a><a class="btn small ghost" href="${workbook()}" target="_blank" rel="noopener">${ico("ext")}Open</a></div></div></section>
  <section class="panel"><h3>Back up everything</h3><p class="small">Your entries live in this browser. Save a copy to your files now and then, and after big changes; load it on a new phone to carry everything over.</p>
   <div class="acts"><button type="button" class="small" id="expall">${ico("dl")}Save a copy of everything</button><label class="btn small ghost">Load a copy<input type="file" id="impall" accept=".json,application/json" hidden></label></div></section>
  <aside class="callout info"><strong>Private by design</strong><p>Nothing you type here is sent anywhere. Clearing your browser's data for this site deletes it, so keep a saved copy and a printed one.</p></aside></div>`);
  $("#expall").onclick = () => exportJSON(Object.keys(DEFAULTS), "plan");
  $("#impall").onchange = async e => { if (e.target.files[0] && await importJSON(e.target.files[0], Object.keys(DEFAULTS))) render(); e.target.value = ""; };
});

/* -------- household -------- */
route(/^plan\/household$/, async () => {
  const MEET = [["near", "1. Near home", "A safe spot outside, if there's a fire"], ["local", "2. In our area", "If we can't get home"], ["away", "3. Out of the area", "If we have to leave the area"]];
  planPage({
    key: "household", title: "Household plan", wb: "Forms 1, 2, 3 and 14",
    lede: "Who lives here and what they need, where you'll meet, who does what, and where the shut-offs are.",
    tpl: { person: newPerson, pet: () => ({ name: "", animal: "", vet: "", needs: "", plan: "" }), role: () => ({ job: "", who: "", backup: "" }),
      place: () => ({ what: "", where: "", how: "", shown: false }), contact: () => ({ who: "", name: "", phone: "", notes: "" }) },
    keepOnDel: { what: 1, who: 1, job: 1 },
    body: h => `
    ${h.migrated ? `<aside class="callout tip noprint"><strong>Your earlier plan is here</strong><p>We moved what you'd saved before into these new sections. Have a look through, and add anything new.</p></aside>` : ""}
    <h2>People at home</h2><p class="small">Include anyone who stays often. For responders, print the medical details from the Workbook (Form 14).</p>
    ${(h.people || []).map((p, i) => `<section class="panel rec">${recHead(p.name ? esc(p.name) : `Person ${i + 1}`, delBtn("people", i, "person"))}
      <div class="fgrid">${fld(`people.${i}.name`, "Name", p.name)}${fld(`people.${i}.dob`, "Date of birth", p.dob, { type: "date" })}
      ${fld(`people.${i}.mobile`, "Mobile", p.mobile, { type: "tel" })}${fld(`people.${i}.blood`, "Blood group (if known)", p.blood)}
      ${fld(`people.${i}.cond`, "Medical conditions", p.cond, { type: "area", cls: "full" })}
      ${fld(`people.${i}.meds`, "Medicines and doses", p.meds, { type: "area", cls: "full" })}
      ${fld(`people.${i}.allergies`, "Allergies", p.allergies, { cls: "full", ph: "Medicines, foods, latex, stings" })}
      ${fld(`people.${i}.gp`, "GP / surgery", p.gp)}${fld(`people.${i}.pharmacy`, "Pharmacy", p.pharmacy)}</div>
      <p class="sublabel">Needs help with</p><div class="ticks">${NEEDS.map(([k, l]) => tickbox(`people.${i}.needs.${k}`, l, p.needs && p.needs[k])).join("")}</div>
      ${fld(`people.${i}.notes`, "Other care needs or notes", p.notes, { type: "area" })}</section>`).join("")}
    <div class="addrow">${addBtn("people", "person", "Add a person")}</div>

    <h2>Pets and animals</h2>
    ${(h.pets || []).length ? h.pets.map((p, i) => `<section class="panel rec">${recHead(p.name ? esc(p.name) : `Pet ${i + 1}`, delBtn("pets", i, "pet"))}<div class="fgrid">
      ${fld(`pets.${i}.name`, "Name", p.name)}${fld(`pets.${i}.animal`, "Animal", p.animal)}${fld(`pets.${i}.vet`, "Vet and phone", p.vet)}
      ${fld(`pets.${i}.needs`, "Food, medicines, needs", p.needs)}${fld(`pets.${i}.plan`, "Where they'd go if we have to leave", p.plan, { cls: "full" })}</div></section>`).join("") : `<p class="small">No pets added.</p>`}
    <div class="addrow">${addBtn("pets", "pet", "Add a pet")}</div>

    <h2>Meeting points</h2><p class="small">Agree all three with everyone, and walk to the local one together once.</p>
    <div class="meet">${MEET.map(([k, t, s]) => `<section class="panel rec"><h3>${t}</h3><p class="small">${s}</p>
      ${fld(`meet.${k}.place`, "Place", (h.meet[k] || {}).place)}${fld(`meet.${k}.how`, "How to get there", (h.meet[k] || {}).how, { type: "area", rows: 3 })}</section>`).join("")}</div>

    <section class="panel"><h3>Out-of-area contact</h3><p class="small">Everyone checks in with this person if you're split up. Long-distance calls often get through when local ones don't.</p>
     <div class="fgrid">${fld("ooa.name", "Name", h.ooa.name)}${fld("ooa.rel", "Relationship", h.ooa.rel)}${fld("ooa.phone", "Phone", h.ooa.phone, { type: "tel" })}
     ${fld("ooa.phone2", "Other phone", h.ooa.phone2, { type: "tel" })}${fld("ooa.times", "Check-in times", h.ooa.times, { cls: "full", ph: "e.g. 8am and 8pm" })}</div></section>

    <h2>Who does what in an emergency</h2>
    <div class="tbl rows"><table><thead><tr><th>Job</th><th>Person</th><th>Back-up</th><th class="noprint"></th></tr></thead><tbody>
     ${(h.roles || []).map((r, i) => `<tr><td><input data-p="roles.${i}.job" value="${esc(r.job)}" placeholder="Job" aria-label="Job"></td><td><input data-p="roles.${i}.who" value="${esc(r.who)}" placeholder="Person" aria-label="Person for ${esc(r.job)}"></td>
      <td><input data-p="roles.${i}.backup" value="${esc(r.backup)}" placeholder="Back-up" aria-label="Back-up for ${esc(r.job)}"></td><td class="noprint"><button type="button" class="ghost small x" data-act="del" data-list="roles" data-i="${i}" aria-label="Remove">×</button></td></tr>`).join("")}</tbody></table></div>
    <div class="addrow">${addBtn("roles", "role", "Add a job")}</div>

    <h2>Shut-offs and where things are</h2><p class="small">Write exactly where each one is and how to turn it off. Tick when everyone over 12 has been shown.</p>
    ${(h.places || []).map((r, i) => `<section class="panel rec mini"><div class="fgrid c3">${fld(`places.${i}.what`, "What", r.what)}${fld(`places.${i}.where`, "Exactly where", r.where)}${fld(`places.${i}.how`, "How to turn off / use", r.how)}</div>
      <div class="rec-f">${tickbox(`places.${i}.shown`, "Shown to everyone", r.shown)}${delBtn("places", i)}</div></section>`).join("")}
    <div class="addrow">${addBtn("places", "place", "Add a place")}</div>

    <h2>Contacts</h2><p class="small">Save these in every phone too. National numbers are on the <a href="#/tools/numbers">Emergency numbers</a> page. Never store account numbers here.</p>
    <div class="tbl rows"><table><thead><tr><th>Who</th><th>Name</th><th>Phone</th><th>Notes</th><th class="noprint"></th></tr></thead><tbody>
     ${(h.contacts || []).map((r, i) => `<tr><td><input data-p="contacts.${i}.who" value="${esc(r.who)}" placeholder="Who" aria-label="Who"></td><td><input data-p="contacts.${i}.name" value="${esc(r.name)}" placeholder="Name" aria-label="Name"></td>
      <td><input data-p="contacts.${i}.phone" type="tel" value="${esc(r.phone)}" placeholder="Phone" aria-label="Phone for ${esc(r.who)}"></td><td><input data-p="contacts.${i}.notes" value="${esc(r.notes)}" placeholder="Notes" aria-label="Notes"></td>
      <td class="noprint">${r.phone ? `<a class="btn small ghost call" href="tel:${esc(r.phone.replace(/[^\d+]/g, ""))}" aria-label="Call ${esc(r.who)}">${ico("phone")}</a>` : ""}<button type="button" class="ghost small x" data-act="del" data-list="contacts" data-i="${i}" aria-label="Remove">×</button></td></tr>`).join("")}</tbody></table></div>
    <div class="addrow">${addBtn("contacts", "contact", "Add a contact")}</div>

    <section class="panel"><h3>Notes</h3>${fld("notes", "Anything else", h.notes, { type: "area", rows: 5 })}</section>`
  });
});

/* -------- neighbours -------- */
const NB_NEEDS = [["mob", "Mobility"], ["med", "Medical"], ["power", "Power-dependent equipment"], ["pets", "Pets"], ["lang", "Language"], ["sense", "Hearing / sight"], ["alone", "Lives alone"]];
route(/^plan\/neighbours$/, async () => {
  planPage({
    key: "neighbours", title: "Neighbours", wb: "Form 5",
    lede: "People nearby you've agreed to check on in a storm, outage or heatwave, and a log of every check.",
    tpl: { nb: () => ({ id: uid(), name: "", addr: "", phone: "", phone2: "", contact: "", cphone: "", needs: {}, agreed: "", notes: "" }) },
    body: s => {
      const lastFor = id => (s.log || []).find(l => l.id === id);
      return `<aside class="callout info noprint"><strong>Ask first</strong><p>Agree how and when you'll check, and note only what they're happy to share. If someone doesn't answer and you're worried, call 112.</p></aside>
      <section class="panel">${fld("by", "Your name, for the log", s.by, { ph: "Who's doing the checks" })}</section>
      ${(s.people || []).map((p, i) => { const l = lastFor(p.id); return `<section class="panel rec">${recHead(p.name ? esc(p.name) : `Neighbour ${i + 1}`, delBtn("people", i, "neighbour"))}
        <p class="lastcheck ${l ? (l.ok ? "ok" : "help") : ""}">${l ? `Last checked ${fmtT(l.t)}${l.by ? ` by ${esc(l.by)}` : ""}: <b>${l.ok ? "OK" : "needs help"}</b>${l.note ? ` · ${esc(l.note)}` : ""}` : "Not checked yet"}</p>
        <div class="checknow noprint"><input data-n="${i}" placeholder="Note (optional): e.g. has heat, needs bread" aria-label="Note for this check">
         <div class="acts"><button type="button" class="small okbtn" data-act="check" data-i="${i}" data-ok="1">Checked now: OK</button><button type="button" class="small ghost" data-act="check" data-i="${i}" data-ok="0">Checked now: needs help</button></div></div>
        <div class="fgrid">${fld(`people.${i}.name`, "Name", p.name)}${fld(`people.${i}.addr`, "House / address", p.addr)}
        ${fld(`people.${i}.phone`, "Phone", p.phone, { type: "tel" })}${fld(`people.${i}.phone2`, "Other phone", p.phone2, { type: "tel" })}
        ${fld(`people.${i}.contact`, "If worried, contact", p.contact)}${fld(`people.${i}.cphone`, "Their phone", p.cphone, { type: "tel" })}</div>
        <p class="sublabel">Needs</p><div class="ticks">${NB_NEEDS.map(([k, t]) => tickbox(`people.${i}.needs.${k}`, t, p.needs && p.needs[k])).join("")}</div>
        <div class="fgrid">${fld(`people.${i}.agreed`, "We agreed to check by (call, knock, text) and when", p.agreed, { cls: "full" })}${fld(`people.${i}.notes`, "Notes", p.notes, { type: "area", cls: "full" })}</div></section>`; }).join("")}
      ${(s.people || []).length ? "" : `<p class="small">No neighbours added yet.</p>`}
      <div class="addrow">${addBtn("people", "nb", "Add a neighbour")}</div>
      <h2>Check-in log</h2>
      ${(s.log || []).length ? `<div class="tbl"><table><thead><tr><th>When</th><th>Neighbour</th><th>Checked by</th><th>OK?</th><th>Note</th><th class="noprint"></th></tr></thead><tbody>
       ${s.log.map((l, i) => `<tr><td class="nw">${fmtT(l.t)}</td><td>${esc(l.name || "")}</td><td>${esc(l.by || "")}</td><td>${l.ok ? badge("ok", "OK") : badge("over", "Needs help")}</td>
        <td><input data-p="log.${i}.note" value="${esc(l.note || "")}" aria-label="Note"></td><td class="noprint"><button type="button" class="ghost small x" data-act="del" data-list="log" data-i="${i}" aria-label="Remove">×</button></td></tr>`).join("")}</tbody></table></div>`
      : `<p class="small">Checks you log with the buttons above appear here, newest first.</p>`}`;
    },
    act: {
      check(ctx, b) { const i = +b.dataset.i, p = ctx.st.people[i], n = $(`[data-n="${i}"]`);
        ctx.st.log = ctx.st.log || [];
        ctx.st.log.unshift({ t: Date.now(), id: p.id, name: p.name || `Neighbour ${i + 1}`, by: ctx.st.by || "", ok: b.dataset.ok === "1", note: n ? n.value.trim() : "" });
        toast("Check logged"); }
    }
  });
});

/* -------- pantry -------- */
let pantryF = { q: "", where: "", cat: "", only: "", sort: "added" };
route(/^plan\/pantry$/, async () => {
  const state = it => { const d = daysTo(it.bb), low = it.min !== "" && it.min != null && num(it.qty) < num(it.min);
    return { d, low, cls: d != null && d < 0 ? "over" : d != null && d <= 30 ? "due" : "", out: num(it.qty) <= 0 }; };
  const badges = it => { const s = state(it);
    return [s.d != null && s.d < 0 ? badge("over", "Past best-before") : s.d != null && s.d <= 30 ? badge("due", s.d === 0 ? "Best before today" : `Use within ${plural(s.d, "day")}`) : "",
      s.out ? badge("over", "None left") : s.low ? badge("due", `Low: keep ${it.min}`) : ""].join(""); };
  const list = st => {
    const f = pantryF, q = f.q.toLowerCase();
    let rows = (st.items || []).map((it, i) => [it, i]).filter(([it]) => (!q || (it.name || "").toLowerCase().includes(q)) && (!f.where || it.where === f.where) && (!f.cat || it.cat === f.cat)
      && (!f.only || (f.only === "low" ? state(it).low || state(it).out : (state(it).d != null && state(it).d <= 30))));
    const by = { name: x => (x.name || "").toLowerCase(), bb: x => x.bb || "9999", cat: x => x.cat || "", where: x => x.where || "" }[f.sort];
    if (by) rows.sort((a, b) => by(a[0]) < by(b[0]) ? -1 : by(a[0]) > by(b[0]) ? 1 : 0);
    if (!rows.length) return `<p class="small">${(st.items || []).length ? "Nothing matches these filters." : "No items yet. Add what you keep in stock: water, tins, dry food, medicines, batteries, pet food."}</p>`;
    return rows.map(([it, i]) => `<section class="pitem ${state(it).cls}" id="pi-${i}"><div class="pi-top">${fld(`items.${i}.name`, "Item", it.name, { cls: "pi-name" })}
      ${fld(`items.${i}.cat`, "Category", it.cat || "Other", { type: "select", opts: PANTRY_CATS })}</div>
      <div class="pi-grid"><div class="fl"><label for="q-${i}">Quantity</label><div class="stepper"><button type="button" class="ghost" data-act="dec" data-i="${i}" aria-label="One less">−</button>
        <input id="q-${i}" data-p="items.${i}.qty" type="number" min="0" step="any" inputmode="decimal" value="${esc(it.qty)}"><button type="button" class="ghost" data-act="inc" data-i="${i}" aria-label="One more">+</button></div></div>
       ${fld(`items.${i}.unit`, "Unit", it.unit, { ph: "tins, kg, L" })}${fld(`items.${i}.min`, "Keep at least", it.min, { type: "number", attrs: 'min="0" step="any"' })}
       ${fld(`items.${i}.where`, "Where", it.where, { attrs: 'list="pwhere"' })}${fld(`items.${i}.bb`, "Best before", it.bb, { type: "date" })}${fld(`items.${i}.added`, "Added", it.added, { type: "date" })}</div>
      <div class="rec-f"><span class="badges" id="pb-${i}">${badges(it)}</span>${delBtn("items", i, "item")}</div></section>`).join("");
  };
  const stats = st => { const it = st.items || []; const ss = it.map(state);
    return `<b>${plural(it.length, "item")}</b> · ${ss.filter(s => s.low || s.out).length} low · ${ss.filter(s => s.d != null && s.d >= 0 && s.d <= 30).length} to use soon · ${ss.filter(s => s.d != null && s.d < 0).length} past best-before`; };
  planPage({
    key: "pantry", title: "Pantry and stock", wb: "Form 6",
    lede: "One row per item. Use the oldest first, and when stock drops below 'keep at least', add it to the shopping list.",
    tpl: { item: () => ({ name: "", cat: "Other", qty: 1, unit: "", min: "", where: pantryF.where || "", bb: "", added: isoDay() }) },
    keepOnDel: { cat: 1, qty: 1, added: 1 },
    body: st => { const it = st.items || [], wh = [...new Set(it.map(x => x.where).filter(Boolean))].sort(), cats = [...new Set(it.map(x => x.cat).filter(Boolean))];
      return `<p class="pstats" id="pstats">${stats(st)}</p>
      <div class="filters noprint"><input type="search" data-f="q" value="${esc(pantryF.q)}" placeholder="Find an item" aria-label="Find an item">
       <select data-f="where" aria-label="Location"><option value="">All places</option>${wh.map(w => `<option${w === pantryF.where ? " selected" : ""}>${esc(w)}</option>`).join("")}</select>
       <select data-f="cat" aria-label="Category"><option value="">All categories</option>${PANTRY_CATS.filter(c => cats.includes(c)).map(c => `<option${c === pantryF.cat ? " selected" : ""}>${esc(c)}</option>`).join("")}</select>
       <select data-f="only" aria-label="Show"><option value="">Everything</option><option value="low"${pantryF.only === "low" ? " selected" : ""}>Low stock</option><option value="soon"${pantryF.only === "soon" ? " selected" : ""}>Use soon / past date</option></select>
       <select data-f="sort" aria-label="Sort"><option value="added">As added</option>${[["bb", "By best-before"], ["name", "By name"], ["cat", "By category"], ["where", "By place"]].map(([v, t]) => `<option value="${v}"${pantryF.sort === v ? " selected" : ""}>${t}</option>`).join("")}</select></div>
      <div class="addrow">${addBtn("items", "item", "Add an item")}</div>
      <datalist id="pwhere">${wh.map(w => `<option value="${esc(w)}">`).join("")}</datalist>
      <div id="plist">${list(st)}</div>`; },
    filter(ctx, t) { pantryF[t.dataset.f] = t.value; $("#plist").innerHTML = list(ctx.st); },
    live(ctx, t) { const m = t.dataset.p.match(/^items\.(\d+)\.(qty|min|bb)$/); if (!m) return; const it = ctx.st.items[+m[1]];
      $(`#pb-${m[1]}`).innerHTML = badges(it); $(`#pi-${m[1]}`).className = "pitem " + state(it).cls; $("#pstats").innerHTML = stats(ctx.st); },
    act: {
      inc(ctx, b) { const it = ctx.st.items[+b.dataset.i]; it.qty = num(it.qty) + 1; COMMON_ACT_STEP(ctx, b.dataset.i); return false; },
      dec(ctx, b) { const it = ctx.st.items[+b.dataset.i]; it.qty = Math.max(0, num(it.qty) - 1); COMMON_ACT_STEP(ctx, b.dataset.i); return false; },
      add(ctx, b) { pantryF = { ...pantryF, q: "", cat: "", only: "" }; COMMON_ACT.add(ctx, b); }
    }
  });
  function COMMON_ACT_STEP(ctx, i) { const it = ctx.st.items[+i]; $(`#q-${i}`).value = it.qty; $(`#pb-${i}`).innerHTML = badges(it); $(`#pi-${i}`).className = "pitem " + state(it).cls; $("#pstats").innerHTML = stats(ctx.st); }
});

/* -------- water -------- */
route(/^plan\/water$/, async () => {
  const USES = ["Drinking", "Cooking", "Washing", "Toilet", "Pets", "Other"];
  const calc = w => { const per = num(w.per) || 3, daily = num(w.people) * per, need = daily * num(w.days), stored = (w.cont || []).reduce((a, c) => a + num(c.l), 0);
    const since = w.out ? new Date(w.out.since).getTime() : 0, used = w.out ? (w.use || []).filter(u => u.t >= since).reduce((a, u) => a + num(u.l), 0) : 0;
    const today = (w.use || []).filter(u => isoDay(new Date(u.t)) === isoDay()).reduce((a, u) => a + num(u.l), 0);
    return { per, daily, need, stored, used, left: Math.max(0, stored - used), today }; };
  const statHTML = w => { const c = calc(w), cover = c.daily ? c.stored / c.daily : 0;
    return `<div class="statrow"><div class="stat"><span class="stat-l">You need</span><span class="stat-n">${c.need} L</span><span class="stat-s">${num(w.people)} × ${c.per} L × ${num(w.days)} days</span></div>
     <div class="stat"><span class="stat-l">Stored</span><span class="stat-n">${c.stored} L</span><span class="stat-s">${c.daily ? `about ${cover.toFixed(cover < 10 ? 1 : 0)} days at ${c.daily} L a day` : ""}</span></div></div>
     <div class="bar"><i style="width:${c.need ? Math.min(100, 100 * c.stored / c.need) : 0}%"></i></div>
     <p class="small" style="margin:.6em 0 0">${c.stored >= c.need ? "You have enough stored for your plan." : `Store ${c.need - c.stored} L more: about ${Math.ceil((c.need - c.stored) / 20)} × 20 L containers or ${Math.ceil((c.need - c.stored) / 2)} × 2 L bottles.`}</p>`; };
  const outHTML = w => { const c = calc(w);
    if (!w.out) return `<p>When the water is off or unsafe to drink, start the outage log. It shows how many days your stored water will last at ${c.per} L per person per day.</p>
      <button type="button" data-act="start">${ico("drop")}Water's off: start the log</button>`;
    const days = c.daily ? c.left / c.daily : 0;
    return `<p class="lastcheck ${w.out.end ? "ok" : "help"}">${w.out.end ? `Water was off from ${fmtT(w.out.since)} to ${fmtT(w.out.end)} (${dur(new Date(w.out.end) - new Date(w.out.since))}).` : `Water off since ${fmtT(w.out.since)} (${dur(Date.now() - new Date(w.out.since))}).`}</p>
     ${fld("out.ref", "Boil-water notice or reference", w.out.ref)}
     <div class="statrow"><div class="stat"><span class="stat-l">Used so far</span><span class="stat-n">${c.used} L</span><span class="stat-s">${c.today} L today, need ${c.daily} L a day</span></div>
      <div class="stat"><span class="stat-l">Left</span><span class="stat-n">${c.left} L</span><span class="stat-s">${c.daily ? `about ${days.toFixed(1)} days for ${plural(num(w.people), "person", "people")}` : ""}</span></div></div>
     ${w.out.end ? `<div class="acts noprint"><button type="button" class="small ghost" data-act="clear">Clear this outage log</button></div>` : `<div class="logform noprint">
      <div class="fl"><label for="wl">Litres used</label><input id="wl" type="number" min="0" step="0.5" inputmode="decimal" placeholder="e.g. 2"></div>
      <div class="fl"><label for="wu">For</label><select id="wu">${USES.map(u => `<option>${u}</option>`).join("")}</select></div>
      <div class="fl grow"><label for="wn">Note</label><input id="wn" placeholder="Optional"></div>
      <button type="button" data-act="use">Add</button></div>
      <div class="acts noprint"><button type="button" class="small ghost" data-act="end">Water's back on</button></div>`}
     ${(w.use || []).length ? `<div class="tbl"><table><thead><tr><th>When</th><th>Litres</th><th>For</th><th>Note</th><th class="noprint"></th></tr></thead><tbody>
      ${w.use.map((u, i) => `<tr><td class="nw">${fmtT(u.t)}</td><td>${num(u.l)}</td><td>${esc(u.what || "")}</td><td>${esc(u.note || "")}</td><td class="noprint"><button type="button" class="ghost small x" data-act="del" data-list="use" data-i="${i}" aria-label="Remove">×</button></td></tr>`).join("")}</tbody></table></div>` : ""}`; };
  planPage({
    key: "waterlog", title: "Water", wb: "Form 7",
    lede: "Store at least 3 litres per person per day for drinking and food, and refresh stored tap water every 6 months.",
    tpl: { cont: () => ({ what: "", l: "", filled: isoDay(), refresh: addMonths(isoDay(), 6), where: "", treated: false }) },
    keepOnDel: { filled: 1, refresh: 1 },
    body: w => `<section class="panel"><h3>How much you need</h3>
      <div class="fgrid c3">${fld("people", "People", w.people, { type: "number", attrs: 'min="1"' })}${fld("days", "Days to cover", w.days, { type: "number", attrs: 'min="1"' })}${fld("per", "Litres per person per day", w.per, { type: "number", attrs: 'min="1" step="0.5"' })}</div>
      <div id="wstat" style="margin-top:1rem">${statHTML(w)}</div><p class="small" style="margin-top:.6em">Add more for washing, pets and hot weather. On a well, store more: the pump stops when the power does.</p></section>
     <h2>Stored water</h2>
     ${(w.cont || []).map((c, i) => { const d = daysTo(c.refresh); return `<section class="panel rec mini"><div class="fgrid c3">${fld(`cont.${i}.what`, "Container", c.what, { ph: "e.g. 20 L jerrycan" })}
      ${fld(`cont.${i}.l`, "Litres", c.l, { type: "number", attrs: 'min="0" step="0.5"' })}${fld(`cont.${i}.where`, "Where it's kept", c.where)}
      ${fld(`cont.${i}.filled`, "Filled", c.filled, { type: "date" })}${fld(`cont.${i}.refresh`, "Refresh by", c.refresh, { type: "date" })}</div>
      <div class="rec-f">${tickbox(`cont.${i}.treated`, "Treated", c.treated)}<span id="wb-${i}">${badge(dueCls(d), d == null ? "" : d < 0 ? "Refresh now" : d <= 30 ? dueTxt(d) : "")}</span>
       <button type="button" class="small ghost noprint" data-act="refill" data-i="${i}">Refilled today</button>${delBtn("cont", i, "container")}</div></section>`; }).join("") || `<p class="small">No containers yet.</p>`}
     <div class="addrow">${addBtn("cont", "cont", "Add a container")}</div>
     <h2>Outage log</h2><section class="panel" id="wout">${outHTML(w)}</section>`,
    live(ctx, t) { const w = ctx.st, p = t.dataset.p;
      const m = p.match(/^cont\.(\d+)\.filled$/);
      if (m && t.value) { const c = w.cont[+m[1]]; c.refresh = addMonths(t.value, 6); ctx.save(); const r = $(`[data-p="cont.${m[1]}.refresh"]`); if (r) r.value = c.refresh; }
      const m2 = p.match(/^cont\.(\d+)\.(refresh|filled)$/); if (m2) { const d = daysTo(w.cont[+m2[1]].refresh); $(`#wb-${m2[1]}`).innerHTML = badge(dueCls(d), d == null ? "" : d < 0 ? "Refresh now" : d <= 30 ? dueTxt(d) : ""); }
      if (/^(people|days|per|cont\.\d+\.l)$/.test(p)) { $("#wstat").innerHTML = statHTML(w); if (w.out && !/^out\./.test(p)) { /* totals in the outage panel too */ const a = document.activeElement; if (!$("#wout").contains(a)) $("#wout").innerHTML = outHTML(w); } } },
    act: {
      refill(ctx, b) { const c = ctx.st.cont[+b.dataset.i]; c.filled = isoDay(); c.refresh = addMonths(c.filled, 6); toast("Refill noted"); },
      start(ctx) { ctx.st.out = { since: new Date().toISOString(), ref: "" }; ctx.st.use = []; },
      end(ctx) { if (!confirm("Mark the water as back on?")) return "none"; ctx.st.out.end = new Date().toISOString(); },
      clear(ctx) { if (!confirm("Clear this outage and its usage log?")) return "none"; ctx.st.out = null; ctx.st.use = []; },
      use(ctx) { const l = +$("#wl").value; if (!l) { toast("Enter the litres used"); $("#wl").focus(); return "none"; }
        ctx.st.use = ctx.st.use || []; ctx.st.use.unshift({ t: Date.now(), l, what: $("#wu").value, note: $("#wn").value.trim() }); }
    },
    timer(ctx) { const w = ctx.st; if (w.out && !w.out.end && !$("#wout").contains(document.activeElement)) $("#wout").innerHTML = outHTML(w); }
  });
});

/* -------- home log: maintenance and incidents -------- */
route(/^plan\/home$/, async () => {
  const TYPES = ["Water leak / burst", "Flood", "Storm damage", "Fire / smoke", "Power / electrical", "Break-in", "Other"];
  const nextOf = j => j.next || addMonths(j.last, j.every);
  const jobBadge = j => { const n = daysTo(nextOf(j)); return badge(dueCls(n), n == null ? (j.last ? "" : "Not done yet") : n <= 30 ? dueTxt(n) : `Next ${fmtD(nextOf(j))}`); };
  planPage({
    key: "homelog", title: "Home log", wb: "Forms 9 and 10",
    lede: "Regular jobs with reminders, and a record of leaks, damage and repairs with the times and references insurers ask for.",
    tpl: { job: () => ({ what: "", every: 12, last: "", next: "", who: "" }) },
    keepOnDel: { every: 1 },
    body: s => { const jobs = s.jobs || [], due = jobs.filter(j => { const n = daysTo(nextOf(j)); return n != null && n <= 30; });
      return `<h2>Regular jobs</h2>
      <p class="pstats">${due.length ? `<b>${plural(due.length, "job")} due in the next 30 days:</b> ${due.map(j => esc(j.what)).join(", ")}` : "Nothing due in the next 30 days."}</p>
      ${jobs.map((j, i) => `<section class="panel rec mini"><div class="fgrid jobgrid">${fld(`jobs.${i}.what`, "Job", j.what, { cls: "wide" })}
        ${fld(`jobs.${i}.every`, "Every (months)", j.every, { type: "number", attrs: 'min="0" step="1"' })}${fld(`jobs.${i}.last`, "Last done", j.last, { type: "date" })}
        ${fld(`jobs.${i}.next`, "Next due", j.next, { type: "date", ph: addMonths(j.last, j.every) })}${fld(`jobs.${i}.who`, "Who does it (company, phone)", j.who, { cls: "wide" })}</div>
        <div class="rec-f"><span id="jb-${i}">${jobBadge(j)}</span><button type="button" class="small ghost noprint" data-act="done" data-i="${i}">Done today</button>${delBtn("jobs", i, "job")}</div></section>`).join("")}
      <div class="addrow">${addBtn("jobs", "job", "Add a job")}</div>
      <p class="small">Leave "Next due" empty and it's worked out from the last date. Read the meters on the same day each month (Workbook Form 9).</p>
      <h2>Leaks, damage and incidents</h2>
      <aside class="callout warn noprint"><strong>Safety first</strong><p>Make people safe, turn off water, power or gas if it's safe to, then take photos before you clean up.</p></aside>
      <div class="addrow"><button type="button" class="noprint" data-act="incident">+ Record an incident now</button></div>
      ${(s.inc || []).map((x, i) => `<section class="panel rec incident${x.closed ? " closed" : ""}">${recHead(`${esc(x.type || "Incident")}${x.where ? ` · ${esc(x.where)}` : ""}`, delBtn("inc", i, "incident"))}
        <div class="fgrid">${fld(`inc.${i}.when`, "Date and time found", x.when, { type: "datetime-local" })}${fld(`inc.${i}.type`, "Type", x.type || TYPES[0], { type: "select", opts: TYPES })}
        ${fld(`inc.${i}.where`, "Where in or around the home", x.where, { cls: "full" })}
        ${fld(`inc.${i}.what`, "What happened, and likely cause", x.what, { type: "area", cls: "full", rows: 3 })}
        ${fld(`inc.${i}.did`, "What we did straight away (and when)", x.did, { type: "area", cls: "full", ph: "e.g. 07:40 turned off the stopcock, moved rugs, buckets under the ceiling" })}
        ${fld(`inc.${i}.photos`, "Photos and video: what and where saved", x.photos, { type: "area", cls: "full", ph: "Wide shots, close-ups, the cause, damaged items, meter readings" })}
        ${fld(`inc.${i}.refs`, "Who we contacted: when, who we spoke to, reference", x.refs, { type: "area", cls: "full", rows: 3, ph: "e.g. 09:15 insurer claims line, spoke to Mary, ref 123456; plumber booked for 2pm" })}
        ${fld(`inc.${i}.costs`, "Costs and receipts", x.costs, { type: "area", cls: "full" })}
        ${fld(`inc.${i}.follow`, "Follow-up to do", x.follow, { type: "area", cls: "full" })}</div>
        <div class="rec-f">${tickbox(`inc.${i}.closed`, "Sorted and closed", x.closed)}<span class="small">Logged ${fmtT(x.t)}</span></div></section>`).join("") || `<p class="small">No incidents recorded.</p>`}`; },
    live(ctx, t) { const m = t.dataset.p.match(/^jobs\.(\d+)\.(every|last|next)$/); if (m) { const j = ctx.st.jobs[+m[1]]; $(`#jb-${m[1]}`).innerHTML = jobBadge(j);
        const nx = $(`[data-p="jobs.${m[1]}.next"]`); if (nx) nx.placeholder = addMonths(j.last, j.every); } },
    act: {
      done(ctx, b) { const j = ctx.st.jobs[+b.dataset.i]; j.last = isoDay(); j.next = ""; toast("Marked as done today"); },
      incident(ctx) { ctx.st.inc = ctx.st.inc || []; ctx.st.inc.unshift({ id: uid(), t: Date.now(), when: nowLocal(), type: TYPES[0], where: "", what: "", did: "", photos: "", refs: "", costs: "", follow: "", closed: false });
        setTimeout(() => { const f = $('[data-p="inc.0.where"]'); if (f) { f.focus(); f.scrollIntoView({ block: "center" }); } }, 0); }
    },
  });
});

/* -------- power outage log -------- */
route(/^plan\/outage$/, async () => {
  const cur = s => (s.outs || []).find(o => !o.stop);
  const KIND = { start: "Power went off", stop: "Power back on", temp: "Temperatures", genon: "Generator on", genoff: "Generator off", note: "Note" };
  const tempCls = (v, lim) => v === "" || v == null ? "" : +v > lim ? "over" : "ok";
  const evRows = o => (o.ev || []).slice().reverse().map(e => `<tr><td class="nw">${fmtT(e.t)}</td><td>${KIND[e.k] || ""}</td>
    <td>${e.k === "temp" ? `${e.fr !== "" && e.fr != null ? `<span class="badge ${tempCls(e.fr, 5)}">Fridge ${e.fr}°C</span> ` : ""}${e.fz !== "" && e.fz != null ? `<span class="badge ${tempCls(e.fz, -15)}">Freezer ${e.fz}°C</span> ` : ""}` : ""}${esc(e.txt || "")}</td></tr>`).join("");
  const nowHTML = s => { const o = cur(s);
    if (!o) return `<div class="powerstate on"><b>Power is on</b><span>Start the log when the power goes. It timestamps everything for you.</span></div>
      <button type="button" class="big" data-act="off">${ico("bolt")}Power went off now</button>`;
    const gen = (o.ev || []).filter(e => e.k === "genon" || e.k === "genoff").pop();
    return `<div class="powerstate off"><b>Power off since ${fmtT(o.start)}</b><span id="elapsed">${dur(Date.now() - new Date(o.start))} so far</span></div>
     <div class="fgrid">${fld(`outs.${s.outs.indexOf(o)}.ref`, "Reported to / reference", o.ref, { ph: "e.g. ESB Networks, ref 1234, restore est. 6pm" })}${fld(`outs.${s.outs.indexOf(o)}.area`, "Whole area or just us?", o.area)}</div>
     <h3>Fridge and freezer</h3><p class="small">Keep the doors shut. Fridge food is safe at 5°C or below; freezer food with ice crystals can be refrozen.</p>
     <div class="logform noprint"><div class="fl"><label for="ofr">Fridge °C</label><input id="ofr" type="number" step="0.5" inputmode="decimal"></div>
      <div class="fl"><label for="ofz">Freezer °C</label><input id="ofz" type="number" step="0.5" inputmode="decimal"></div><button type="button" data-act="temp">Log temperatures</button></div>
     <h3>Generator or power station</h3><p class="small">Outdoors only, well away from windows and doors.</p>
     <div class="acts noprint"><button type="button" class="small ${gen && gen.k === "genon" ? "ghost" : ""}" data-act="genon">Generator on</button><button type="button" class="small ${gen && gen.k === "genon" ? "" : "ghost"}" data-act="genoff">Generator off</button></div>
     <div class="logform noprint"><div class="fl grow"><label for="onote">Note</label><input id="onote" placeholder="e.g. fuel added 5 L, moved milk to cool box, checked on Mary"></div><button type="button" data-act="note">Add note</button></div>
     <div class="acts noprint" style="margin-top:1rem"><button type="button" class="big okbtn" data-act="on">Power is back on</button></div>
     <div class="tbl"><table><thead><tr><th>When</th><th>What</th><th>Details</th></tr></thead><tbody>${evRows(o)}</tbody></table></div>`; };
  planPage({
    key: "outage", title: "Power cut log", wb: "Form 11",
    lede: "Tap when the power goes and when it's back. Log fridge and freezer temperatures and generator runs as you go.",
    body: s => { const past = (s.outs || []).filter(o => o.stop);
      return `<section class="panel" id="onow">${nowHTML(s)}</section>
      <h2>Past power cuts</h2>${past.length ? past.slice().reverse().map(o => { const i = s.outs.indexOf(o); const gen = (o.ev || []).filter(e => e.k === "genon").length;
        return `<details class="panel rec past"><summary><b>${fmtT(o.start)}</b> · ${dur(new Date(o.stop) - new Date(o.start))}${o.ref ? ` · ${esc(o.ref)}` : ""}</summary>
        <div class="fgrid">${fld(`outs.${i}.ref`, "Reported to / reference", o.ref)}${fld(`outs.${i}.food`, "Food thrown out (item, quantity, value)", o.food, { type: "area", cls: "full" })}
        ${fld(`outs.${i}.lessons`, "What worked, what to buy before next time", o.lessons, { type: "area", cls: "full" })}</div>
        <p class="small">${plural((o.ev || []).filter(e => e.k === "temp").length, "temperature reading")} · ${plural(gen, "generator run")}</p>
        <div class="tbl"><table><thead><tr><th>When</th><th>What</th><th>Details</th></tr></thead><tbody>${evRows(o)}</tbody></table></div>
        <div class="rec-f">${delBtn("outs", i, "power cut")}</div></details>`; }).join("") : `<p class="small">Nothing logged yet.</p>`}`; },
    keepOnDel: { start: 1, stop: 1, ev: 1 },
    act: {
      off(ctx) { ctx.st.outs = ctx.st.outs || []; const t = new Date().toISOString(); ctx.st.outs.push({ id: uid(), start: t, stop: null, ref: "", area: "", ev: [{ t, k: "start" }], food: "" }); },
      on(ctx) { if (!confirm("Mark the power as back on?")) return "none"; const o = cur(ctx.st), t = new Date().toISOString(); o.stop = t; o.ev.push({ t, k: "stop" }); toast(`Logged: ${dur(new Date(t) - new Date(o.start))} without power`); },
      temp(ctx) { const fr = $("#ofr").value, fz = $("#ofz").value; if (fr === "" && fz === "") { toast("Enter a temperature"); return "none"; } cur(ctx.st).ev.push({ t: new Date().toISOString(), k: "temp", fr, fz }); },
      genon(ctx) { cur(ctx.st).ev.push({ t: new Date().toISOString(), k: "genon" }); },
      genoff(ctx) { cur(ctx.st).ev.push({ t: new Date().toISOString(), k: "genoff" }); },
      note(ctx) { const v = $("#onote").value.trim(); if (!v) return "none"; cur(ctx.st).ev.push({ t: new Date().toISOString(), k: "note", txt: v }); }
    },
    timer(ctx) { const o = cur(ctx.st), el = $("#elapsed"); if (o && el) el.textContent = `${dur(Date.now() - new Date(o.start))} so far`; }
  });
});

/* -------- kit dates -------- */
route(/^plan\/kit$/, async () => {
  const kb = k => { const d = daysTo(k.d); return badge(dueCls(d, 60), d == null ? "" : d < 0 ? `${plural(-d, "day")} overdue` : d <= 60 ? dueTxt(d) : `${fmtD(k.d)}`); };
  planPage({
    key: "kit", title: "Kit dates", wb: "Form 12",
    lede: "When each thing needs checking, charging or replacing. Dates within two months are highlighted.",
    tpl: { kit: () => ({ n: "", d: "", w: "", c: "" }) },
    body: kit => { const over = kit.filter(k => { const d = daysTo(k.d); return d != null && d < 0; }).length, soon = kit.filter(k => { const d = daysTo(k.d); return d != null && d >= 0 && d <= 60; }).length;
      const have = new Set(kit.map(k => k.n)), sugg = [...KIT, ...KIT_MORE].filter(n => !have.has(n));
      return `<p class="pstats" id="kstats">${over || soon ? `<b>${over} overdue · ${soon} due in the next two months</b>` : "Nothing due in the next two months."}</p>
      <div class="acts noprint" style="margin-bottom:.6rem"><button type="button" class="small ghost" data-act="sort">Sort by date</button></div>
      ${kit.map((k, i) => `<section class="panel rec mini kit ${dueCls(daysTo(k.d), 60)}" id="ki-${i}"><div class="fgrid kitgrid">${fld(`${i}.n`, "Item", k.n, { cls: "wide" })}${fld(`${i}.w`, "Kept where", k.w)}
        ${fld(`${i}.d`, "Check / replace by", k.d, { type: "date" })}${fld(`${i}.c`, "Last checked", k.c, { type: "date" })}</div>
        <div class="rec-f"><span id="kb-${i}">${kb(k)}</span><button type="button" class="small ghost noprint" data-act="checked" data-i="${i}">Checked today</button><button type="button" class="ghost small noprint del" data-act="kdel" data-i="${i}" aria-label="Remove ${esc(k.n)}">Remove</button></div></section>`).join("")}
      <div class="addrow"><button type="button" class="small ghost noprint" data-act="kadd">+ Add an item</button></div>
      ${sugg.length ? `<div class="noprint"><p class="sublabel">Ideas to add</p><div class="chips">${sugg.map(n => `<button type="button" class="chip" data-act="kadd" data-n="${esc(n)}">+ ${esc(n)}</button>`).join("")}</div></div>` : ""}
      <aside class="callout tip"><strong>A simple rhythm</strong><p>Monthly: test alarms and charge power banks. At the clock changes: refresh stored water, check grab bags and medicines, and practise the fire plan.</p></aside>`; },
    live(ctx, t) { const m = t.dataset.p.match(/^(\d+)\.d$/); if (m) { const k = ctx.st[+m[1]]; $(`#kb-${m[1]}`).innerHTML = kb(k); $(`#ki-${m[1]}`).className = `panel rec mini kit ${dueCls(daysTo(k.d), 60)}`; } },
    act: {
      checked(ctx, b) { ctx.st[+b.dataset.i].c = isoDay(); toast("Noted: checked today"); },
      sort(ctx) { ctx.st.sort((a, b) => (a.d || "9999") < (b.d || "9999") ? -1 : (a.d || "9999") > (b.d || "9999") ? 1 : 0); },
      kadd(ctx, b) { ctx.st.push({ n: b.dataset.n || "", d: "", w: "", c: "" }); setTimeout(() => { const f = $(`[data-p="${ctx.st.length - 1}.${b.dataset.n ? "d" : "n"}"]`); if (f) { f.focus(); f.scrollIntoView({ block: "center" }); } }, 0); },
      kdel(ctx, b) { const k = ctx.st[+b.dataset.i]; if ((k.n || k.d) && !confirm(`Remove "${k.n || "this item"}"?`)) return "none"; ctx.st.splice(+b.dataset.i, 1); }
    }
  });
});

addEventListener("beforeprint", () => main.querySelectorAll("details").forEach(d => { d.open = true; }));

/* ---------- about ---------- */
route(/^about$/, async (m, qs) => {
  const em = mainLine(await numbers().catch(() => null));
  let est = "";
  try { if (navigator.storage && navigator.storage.estimate) { const e = await navigator.storage.estimate(); est = `Using about ${(e.usage / 1048576).toFixed(0)} MB on this device.`; } } catch (e) {}
  const theme = store.get("theme", "auto");
  const thanks = qs.get("thanks") === "1" ? `<section class="panel thanks">${ico("heart")}<h3 style="margin:.3em 0">Thank you for your tip</h3><p>It really does help. It goes towards hosting and the next volumes, and keeps Ready at Home free for everyone.</p></section>` : "";
  setPage("About", `${thanks}<section class="panel"><h3>About Ready at Home</h3><p>A free household emergency handbook for ${esc(edition.name)}, written to be calm and practical. It isn't official advice: in an emergency, call ${esc(em.text)} and follow instructions from ${isIE() ? "the emergency services, HSE, Met Éireann and your county council" : "the emergency services and your local authorities"}.</p>
   <p>${LICENCE}.</p>
   <p class="small">Illustrations: generated for the series, plus knot photos from Wikimedia Commons (credited in Volume 12). Library items belong to their publishers.</p></section>
   <section class="panel"><h3>Country edition</h3><p>Edition: <b>${esc(edLabel())}</b>. Each edition has its own emergency numbers, organisations and local advice; the volumes, cards and PDFs follow the edition you choose.</p>
    <button type="button" class="small ghost" data-pick-country>Change country</button></section>
   <section class="panel"><h3>Privacy</h3><p>No accounts, no cookies, no ads. Your household plan, kit dates, settings and country choice stay on this device and are never sent anywhere.</p><a class="btn small ghost" href="/privacy">Read the privacy notice</a></section>
   ${CFG.contactEmail ? `<section class="panel"><h3>Contact &amp; feedback</h3><p>Questions, or found a mistake? Email <a href="mailto:${esc(CFG.contactEmail)}">${esc(CFG.contactEmail)}</a>. We'd love to hear from you.</p>${feedback("Report a mistake or suggest something", "btn small ghost")}</section>` : ""}
   <section class="panel"><h3>Offline</h3><p>The handbook, pictures and tools are saved the first time you open the app. ${navigator.serviceWorker && navigator.serviceWorker.controller ? "<b>This device is ready to work offline.</b>" : "Reload once while online to finish saving."}</p><p class="small">${est}</p>
   <a class="btn small ghost" href="#/pdf">Save the PDFs too</a></section>
   <section class="panel"><h3>Appearance</h3><div class="chips">${["auto", "light", "dark"].map(t => `<button class="small ${theme === t ? "" : "ghost"}" data-t="${t}">${t[0].toUpperCase() + t.slice(1)}</button>`).join("")}</div></section>
   ${TIP ? `<section class="panel"><h3>Tip jar</h3><p>${esc(CFG.tipText)}</p><a class="btn" href="${esc(TIP)}" target="_blank" rel="noopener">${ico("coffee")}Leave a tip</a></section>` : ""}
   <p class="small">${esc(CFG.edition || "")} · Edition: ${esc(edLabel())} · <a href="/">readyathome.info</a></p>`);
  main.querySelectorAll("[data-t]").forEach(b => b.onclick = () => { store.set("theme", b.dataset.t); applyTheme(); render(); });
});
function applyTheme() { const t = store.get("theme", "auto"); if (t === "auto") document.documentElement.removeAttribute("data-theme"); else document.documentElement.dataset.theme = t; }
applyTheme();

/* ---------- offline indicator & service worker ---------- */
const pill = $("#offline");
const net = () => { pill.hidden = navigator.onLine; };
addEventListener("online", net); addEventListener("offline", net); net();
if ("serviceWorker" in navigator) addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));

/* ---------- country edition: header control, note, switching ---------- */
const ccBtn = $("#cc"), sosBtn = $(".top .sos");
async function syncHeader() {
  if (ccBtn) {
    ccBtn.textContent = edCode().toUpperCase() + " \u25BE";
    ccBtn.setAttribute("aria-label", `Country edition: ${edLabel()}. Change country`);
    ccBtn.title = `Edition: ${edLabel()}`;
  }
  document.documentElement.dataset.edition = edCode();
  try { const em = mainLine(await numbers()); if (sosBtn) { sosBtn.textContent = em.call; sosBtn.setAttribute("aria-label", `Emergency numbers: call ${em.call}`); } } catch (e) {}
}
if (ccBtn) ccBtn.addEventListener("click", () => ED.openPicker(ccBtn));
document.addEventListener("click", e => { const b = e.target.closest("[data-pick-country]"); if (b) { e.preventDefault(); ED.openPicker(b); } });
/* Once an edition other than the precached Irish one is used, fetch its handbook data in the background so the
   service worker keeps it for offline use (PDFs are kept as they're opened, or with "Save all for offline"). */
async function warmEdition() {
  const cc = edCode();
  if (cc === "ie" || !navigator.onLine || !("caches" in window)) return;
  try { if (sessionStorage.getItem("rah-warm-" + cc)) return; } catch (e) {}
  try {
    const list = await vols();
    const urls = ["volumes.json", "numbers.json", ...list.filter(x => !x.pdfOnly).map(x => `vol/${pad(x.num)}.json`)].map(p => `/data/${cc}/${p}`);
    for (const u of urls) if (!(await caches.match(u))) await fetch(u).catch(() => null);
    try { sessionStorage.setItem("rah-warm-" + cc, "1"); } catch (e) {}
  } catch (e) {}
}
window.addEventListener("rah:edition", e => {
  edition = e.detail.edition;
  syncHeader(); render();
  toast(`Showing the ${edLabel()} edition`);
  setTimeout(warmEdition, 1500);
});

syncHeader();
render();
/* Detection never holds up the first render: if it settles on a different edition, render again. */
ED.resolve().then(r => {
  const changed = r.code !== edition.code || r.nation !== edition.nation || r.name !== edition.name;
  edition = r;
  if (changed) { syncHeader(); render(); }
  if (r.note) ED.mountNote(r.note, document.body, main);
  setTimeout(warmEdition, 3000);
});
})();
