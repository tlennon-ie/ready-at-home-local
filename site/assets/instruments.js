/* Ready at Home – the hands-on tools: water calculator, whistle, compass, breathing, movement and calm practices.
   Plain JS, no build step, no network. app.js calls window.RAH_EXT(api) once, before the first render.
   Design rule for everything here: the picture is the control, and it only ever shows something true.
   Nothing animates unless it is running or answering a touch, so an idle screen costs no battery. */
window.RAH_EXT = api => {
"use strict";
const { route, setPage, store, $, ico, esc, tile, toast, wakeLock, render, setCleanup, numbers, mainLine, edLabel } = api;
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const ease = u => .5 - .5 * Math.cos(Math.PI * clamp(u, 0, 1));
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

/* ---------- cues: vibration, tones, voice. All optional, all remembered on this device. ---------- */
const cue = Object.assign({ vib: true, snd: false, voice: false, beep: true }, store.get("cue", {}));
const canVib = "vibrate" in navigator, canSay = "speechSynthesis" in window;
const buzz = p => { if (cue.vib && canVib) try { navigator.vibrate(p); } catch (e) {} };
const tap = () => { if (canVib) try { navigator.vibrate(8); } catch (e) {} };
let AC = null;
const audio = () => { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === "suspended") AC.resume(); } catch (e) {} return AC; };
function tone(f0, f1, dur, gain = .07) {
  const c = audio(); if (!c) return;
  const o = c.createOscillator(), g = c.createGain(), t = c.currentTime;
  o.type = "sine"; o.frequency.setValueAtTime(f0, t); o.frequency.linearRampToValueAtTime(f1, t + dur);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + Math.min(.4, dur / 3)); g.gain.linearRampToValueAtTime(0, t + dur);
  o.connect(g).connect(c.destination); o.start(t); o.stop(t + dur + .05);
}
const beep = (f = 880, d = .16) => tone(f, f, d, .22);
const say = text => { if (!cue.voice || !canSay) return; try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(text); u.rate = .95; speechSynthesis.speak(u); } catch (e) {} };
const hush = () => { if (canSay) try { speechSynthesis.cancel(); } catch (e) {} };

/* ---------- small controls ---------- */
const seg = (id, opts, val, label) => `<div class="seg" id="${id}" role="radiogroup" aria-label="${esc(label)}">${opts.map(([v, t, sub]) =>
  `<button type="button" role="radio" aria-checked="${String(v) === String(val)}" data-v="${v}"><b>${t}</b>${sub ? `<small>${sub}</small>` : ""}</button>`).join("")}</div>`;
function onSeg(id, fn) {
  const el = $("#" + id);
  el.addEventListener("click", e => { const b = e.target.closest("[data-v]"); if (!b) return; segSet(id, b.dataset.v); tap(); fn(b.dataset.v); });
}
const segSet = (id, v) => $$("[data-v]", $("#" + id)).forEach(x => x.setAttribute("aria-checked", String(x.dataset.v === String(v))));
const sw = (key, label) => `<button type="button" class="sw" role="switch" aria-checked="${!!cue[key]}" data-cue="${key}"><i></i><span>${label}</span></button>`;
const cueRow = keys => { const k = keys.filter(x => x === "snd" || x === "beep" || (x === "vib" && canVib) || (x === "voice" && canSay));
  return k.length ? `<div class="cues">${k.map(x => sw(x, { vib: "Vibrate", snd: "Sound", voice: "Voice", beep: "Beeps" }[x])).join("")}</div>` : ""; };
function wireCues(root = document) {
  $$("[data-cue]", root).forEach(b => b.onclick = () => { const k = b.dataset.cue; cue[k] = !cue[k]; store.set("cue", cue); b.setAttribute("aria-checked", String(cue[k]));
    if (cue[k]) { if (k === "vib") buzz(30); if (k === "snd") { audio(); tone(220, 330, .5); } if (k === "beep") { audio(); beep(); } if (k === "voice") say("Voice on"); } else if (k === "voice") hush(); });
}
/* one animation loop per page; stops itself when the page changes */
function loop(fn) {
  let id = 0, on = true, last = performance.now();
  const step = now => { if (!on) return; const dt = Math.min(.25, (now - last) / 1000); last = now; fn(dt, now); id = requestAnimationFrame(step); };
  id = requestAnimationFrame(step);
  return () => { on = false; cancelAnimationFrame(id); };
}
const backLink = (href, t) => `<p class="small"><a href="${href}">‹ ${t}</a></p>`;

/* =====================================================================================================
   WATER CALCULATOR – the answer is drawn as the containers you would actually have to fill
   ===================================================================================================== */
const VESSELS = { 2: ["bottle", "2-litre bottles"], 5: ["bottle5", "5-litre bottles"], 10: ["can", "10-litre containers"], 20: ["drum", "20-litre drums"] };
const person = '<svg viewBox="0 0 24 34" aria-hidden="true"><circle cx="12" cy="7" r="5.5"/><path d="M2.5 34v-9a9.5 9.5 0 0119 0v9z"/></svg>';
route(/^tools\/water$/, async () => {
  const s = Object.assign({ p: 2, d: 3, c: 20 }, store.get("water", {}));
  s.p = clamp(+s.p || 2, 1, 12); s.d = clamp(+s.d || 3, 1, 30); if (!VESSELS[s.c]) s.c = 20;
  setPage("Water calculator", `<div class="ins water">
   <section class="stage">
    <p class="readout" aria-live="polite"><b id="wl">0</b><span>litres</span></p>
    <p class="sub" id="ws"></p>
    <div class="vessels" id="wv" aria-hidden="true"></div>
   </section>
   <section class="ctl">
    <div class="ctl-h"><h3>People in the house</h3><output id="wpn"></output></div>
    <div class="people" id="wp"></div>
    <div class="ctl-h"><h3>Days to cover</h3><output id="wdn"></output></div>
    <input class="slide" id="wd" type="range" min="1" max="30" step="1" value="${s.d}" aria-label="Days to cover">
    ${seg("wdq", [[3, "3 days"], [7, "1 week"], [14, "2 weeks"], [30, "1 month"]], s.d, "Common lengths")}
    <div class="ctl-h"><h3>Stored in</h3></div>
    ${seg("wc", [[2, "2 L"], [5, "5 L"], [10, "10 L"], [20, "20 L"]], s.c, "Container size")}
   </section>
   <p class="small">This is drinking and food water only, at the handbook's <b>3 litres per person per day</b>. Keep more for washing and flushing. Store tap water in clean food-grade containers and replace it every six months. On a well? Store more: the pump stops when the power does. <a href="#/read/3">Volume 3</a> · <a href="#/plan/water">Log what you have stored</a></p></div>`);
  const wv = $("#wv"), wl = $("#wl");
  let shown = 0, stopNum = null;
  const people = () => { const n = Math.max(8, s.p);
    $("#wp").innerHTML = `<button type="button" class="step" data-d="-1" aria-label="One fewer">−</button><div class="figs">${[...Array(n)].map((_, i) =>
      `<button type="button" class="fig${i < s.p ? " on" : ""}" data-n="${i + 1}" aria-label="${i + 1} ${i ? "people" : "person"}"${i + 1 === s.p ? ' aria-current="true"' : ""}>${person}</button>`).join("")}</div><button type="button" class="step" data-d="1" aria-label="One more">+</button>`; };
  const draw = () => {
    const l = s.p * s.d * 3, n = Math.ceil(l / s.c), last = (l % s.c) / s.c || 1, [shape, name] = VESSELS[s.c];
    store.set("water", s);
    $("#wpn").textContent = s.p; $("#wdn").textContent = s.d === 1 ? "1 day" : `${s.d} days`; $("#wd").value = s.d; segSet("wdq", s.d);
    $("#ws").innerHTML = `<b>${n}</b> × ${name.replace(/s$/, n === 1 ? "" : "s")}${last < 1 ? ", the last one part-full" : ""}`;
    // number rolls to the new total
    if (stopNum) stopNum(); const from = shown, t0 = performance.now();
    if (reduced()) { shown = l; wl.textContent = l; } else stopNum = loop((dt, now) => { const u = clamp((now - t0) / 380, 0, 1); shown = Math.round(from + (l - from) * ease(u)); wl.textContent = shown; if (u >= 1) { stopNum(); stopNum = null; } });
    // containers: keep the ones already on screen, pour or drain only what changed
    const cap = 60, show = Math.min(n, cap);
    wv.className = `vessels ${shape} ${show <= 4 ? "xl" : show <= 12 ? "lg" : show <= 30 ? "md" : "sm"}`;
    $$(".more", wv).forEach(x => x.remove());
    while (wv.children.length > show) wv.lastElementChild.remove();
    while (wv.children.length < show) { const v = document.createElement("span"); v.className = "vessel"; v.innerHTML = "<i></i>"; wv.appendChild(v); }
    requestAnimationFrame(() => $$(".vessel", wv).forEach((v, i) => { const f = v.firstElementChild; f.style.transitionDelay = `${Math.min(i * 22, 500)}ms`; f.style.height = `${(i === n - 1 ? last : 1) * 100}%`; }));
    if (n > cap) { const m = document.createElement("span"); m.className = "more"; m.textContent = `+${n - cap} more`; wv.appendChild(m); }
  };
  $("#wp").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return;
    s.p = b.dataset.n ? +b.dataset.n : clamp(s.p + +b.dataset.d, 1, 12); tap(); people(); draw(); });
  $("#wd").addEventListener("input", e => { s.d = +e.target.value; draw(); });
  onSeg("wdq", v => { s.d = +v; draw(); });
  onSeg("wc", v => { s.c = +v; wv.innerHTML = ""; draw(); });
  setCleanup(() => stopNum && stopNum());
  people(); draw();
});

/* =====================================================================================================
   WHISTLE – one big pad; the distress pattern shows where you are in it
   ===================================================================================================== */
route(/^tools\/whistle$/, async () => {
  setPage("Whistle", `<div class="ins whistle">
   <section class="stage">
    <button type="button" class="pad" id="pad" aria-label="Hold to sound the whistle"><span class="rip"></span><span class="rip"></span><span class="rip"></span>${ico("sound")}<b id="padt">Hold to sound</b></button>
    <div class="blasts" id="bl" aria-hidden="true">${"<i></i>".repeat(6)}</div>
    <p class="sub" id="wst">Six blasts, then a minute's pause. Three blasts is the reply.</p>
   </section>
   <section class="ctl btns"><button type="button" id="dist">Start distress signal</button></section>
   <p class="small">Turn the volume right up first. A real whistle carries further and never runs out of battery: keep one in every grab bag.</p></div>`);
  let osc = null, timer = null, tick = null, running = false;
  const pad = $("#pad"), dots = $$("#bl i");
  const on = () => { const c = audio(); if (!c || osc) return; osc = c.createOscillator(); const g = c.createGain(); osc.type = "square"; osc.frequency.value = 3150; g.gain.value = .9; osc.connect(g).connect(c.destination); osc.start(); pad.classList.add("on"); };
  const off = () => { if (osc) { try { osc.stop(); } catch (e) {} osc = null; } pad.classList.remove("on"); };
  const stop = () => { clearTimeout(timer); clearInterval(tick); off(); running = false; dots.forEach(d => d.className = ""); const b = $("#dist"); if (b) { b.textContent = "Start distress signal"; b.classList.remove("ghost"); $("#padt").textContent = "Hold to sound"; $("#wst").textContent = "Six blasts, then a minute's pause. Three blasts is the reply."; } };
  setCleanup(stop);
  pad.addEventListener("pointerdown", e => { e.preventDefault(); if (running) return; pad.setPointerCapture(e.pointerId); on(); });
  ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => pad.addEventListener(ev, () => { if (!running) off(); }));
  pad.addEventListener("keydown", e => { if ((e.key === " " || e.key === "Enter") && !e.repeat && !running) { e.preventDefault(); on(); } });
  pad.addEventListener("keyup", () => { if (!running) off(); });
  pad.addEventListener("contextmenu", e => e.preventDefault());
  $("#dist").onclick = () => {
    if (running) return stop();
    running = true; $("#dist").textContent = "Stop"; $("#dist").classList.add("ghost"); $("#padt").textContent = "Signalling";
    const round = () => { let n = 0; dots.forEach(d => d.className = ""); $("#wst").textContent = "Six blasts…";
      const blast = () => { if (n >= 6) { let left = 60; $("#wst").textContent = `Listen for a reply. Next signal in ${left} s`;
          tick = setInterval(() => { left--; if (left <= 0) { clearInterval(tick); round(); } else $("#wst").textContent = `Listen for a reply. Next signal in ${left} s`; }, 1000); return; }
        on(); dots[n].className = "on"; timer = setTimeout(() => { off(); dots[n].className = "done"; n++; timer = setTimeout(blast, 1500); }, 1000); };
      blast(); };
    round();
  };
});

/* =====================================================================================================
   COMPASS – a card that turns under a fixed mark, a level bubble, and "hold this bearing"
   ===================================================================================================== */
route(/^tools\/compass$/, async () => {
  const C = 150, pt = (a, r) => [C + r * Math.sin(a * Math.PI / 180), C - r * Math.cos(a * Math.PI / 180)];
  const ticks = [...Array(72)].map((_, i) => { const a = i * 5, big = a % 30 === 0, [x1, y1] = pt(a, 140), [x2, y2] = pt(a, big ? 124 : a % 10 ? 134 : 130); return `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" class="${big ? "t big" : "t"}"/>`; }).join("");
  const labs = [...Array(12)].map((_, i) => { const a = i * 30; if (a % 90 === 0) return ""; const [x, y] = pt(a, 110); return `<g class="lab" data-x="${x.toFixed(1)}" data-y="${y.toFixed(1)}"><text class="deg">${a}</text></g>`; }).join("")
    + [["N", 0], ["E", 90], ["S", 180], ["W", 270]].map(([t, a]) => { const [x, y] = pt(a, 104); return `<g class="lab" data-x="${x.toFixed(1)}" data-y="${y.toFixed(1)}"><text class="card${t === "N" ? " n" : ""}">${t}</text></g>`; }).join("")
    + [["NE", 45], ["SE", 135], ["SW", 225], ["NW", 315]].map(([t, a]) => { const [x, y] = pt(a, 78); return `<g class="lab" data-x="${x.toFixed(1)}" data-y="${y.toFixed(1)}"><text class="inter">${t}</text></g>`; }).join("");
  setPage("Compass", `<div class="ins compass2">
   <section class="stage">
    <p class="readout" aria-live="off"><b id="hd">–</b><span id="hc"></span></p>
    <p class="sub" id="guide">Tap Start, then hold the phone flat.</p>
    <div class="rosewrap">
     <svg class="rose" viewBox="0 0 300 300" role="img" aria-label="Compass">
      <circle cx="150" cy="150" r="146" class="rim"/>
      <g id="rose"><path d="M150 64l8 86h-16z" class="north"/><path d="M150 236l8-86h-16z" class="south"/>${ticks}${labs}
       <g id="bug" hidden><path d="M150 2l11 18h-22z" class="bug"/></g></g>
      <circle cx="150" cy="150" r="27" class="lvl"/><path d="M150 119v12M150 169v12M119 150h12M169 150h12" class="lvl-x"/>
      <circle id="bub" cx="150" cy="150" r="10" class="bub"/>
      <path d="M150 0l10 15h-20z" class="lubber"/>
     </svg>
    </div>
   </section>
   <section class="ctl btns">
    <button type="button" id="start">${ico("compass")}Start compass</button>
    <button type="button" id="lock" hidden>Hold this bearing</button>
    <button type="button" class="ghost" id="rev" hidden>Turn back</button>
    <button type="button" class="ghost" id="free" hidden>Release</button>
   </section>
   <aside class="callout warn" id="cmsg" hidden></aside>
   <p class="small"><b>Hold this bearing</b> marks the direction you're facing and tells you which way to turn to stay on it. <b>Turn back</b> flips the mark to the opposite direction, for retracing your steps.</p>
   <p class="small">Keep the phone flat (bubble in the middle) and away from metal and magnets. If it seems wrong, move the phone in a figure-of-eight to recalibrate. This shows magnetic north, which in Ireland is within a few degrees of true north. A real button compass doesn't need a battery.</p></div>`);
  const rose = $("#rose"), labEls = $$(".lab", rose), bug = $("#bug"), bub = $("#bub");
  let target = null, cur = 0, got = false, bearing = null, onCourse = false, tilt = [0, 0], bt = [0, 0], lastTick = -1, sensor = null, timer = null, stopLoop = null;
  const diff = (a, b) => ((a - b + 540) % 360) - 180;
  const paint = () => {
    rose.setAttribute("transform", `rotate(${(-cur).toFixed(2)} 150 150)`);
    labEls.forEach(g => g.setAttribute("transform", `translate(${g.dataset.x} ${g.dataset.y}) rotate(${cur.toFixed(2)})`));
    const h = Math.round((cur % 360 + 360) % 360) % 360;
    $("#hd").textContent = String(h).padStart(3, "0") + "°"; $("#hc").textContent = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(h / 45) % 8];
    const t = Math.floor(h / 30); if (lastTick >= 0 && t !== lastTick) tap(); lastTick = t;   // a tick under the thumb every 30°
    bub.setAttribute("cx", (150 + bt[0]).toFixed(1)); bub.setAttribute("cy", (150 + bt[1]).toFixed(1));
    const tilted = Math.hypot(tilt[0], tilt[1]) > 15; bub.classList.toggle("off", tilted);
    const g = $("#guide");
    if (bearing != null) { const d = Math.round(diff(bearing, cur)), ok = Math.abs(d) <= 3;
      g.innerHTML = ok ? `<b class="ok">On course</b> · ${String(Math.round(bearing)).padStart(3, "0")}°` : `Turn <b>${d > 0 ? "right" : "left"} ${Math.abs(d)}°</b> to ${String(Math.round(bearing)).padStart(3, "0")}°`;
      if (ok && !onCourse) buzz(40); onCourse = ok; }
    else g.textContent = tilted ? "Hold the phone flat." : "The mark at the top is the way you're facing.";
  };
  const show = h => { if (h == null || isNaN(h)) return; target = (h + 360) % 360;
    if (!got) { got = true; cur = target; $("#start").hidden = true; $("#lock").hidden = false; clearTimeout(timer); $("#cmsg").hidden = true;
      stopLoop = loop(dt => { if (target == null) return; const k = reduced() ? 1 : 1 - Math.exp(-dt * 9);
        cur += diff(target, cur) * k; const lim = v => clamp(v / 30, -1, 1) * 17; bt[0] += (lim(tilt[0]) - bt[0]) * k; bt[1] += (lim(tilt[1]) - bt[1]) * k; paint(); }); } };
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const help = ios
    ? "On iPhone: tap <b>Start compass</b> and choose <b>Allow</b>. If you said no before, close Safari fully (swipe it away), reopen this page and tap Start again. Check Settings › Privacy &amp; Security › Location Services › System Services › Compass Calibration is on."
    : "On Android: tap the icon to the left of the web address (or ⋮ › Settings › Site settings), open <b>Permissions</b> and set <b>Motion sensors</b> to <b>Allow</b>, then reload this page. In the installed app: long-press the app icon › App info › Permissions.";
  const msg = html => { const m = $("#cmsg"); if (m) { m.innerHTML = html; m.hidden = false; } };
  const handler = e => {
    if (e.gamma != null && e.beta != null) tilt = [e.gamma, e.beta];
    const h = e.webkitCompassHeading != null ? e.webkitCompassHeading : (e.absolute || e.type === "deviceorientationabsolute") && e.alpha != null ? 360 - e.alpha : null;
    if (h != null && !sensor) show(h);
  };
  const tiltOnly = e => { if (e.gamma != null && e.beta != null) tilt = [e.gamma, e.beta]; };
  setCleanup(() => { removeEventListener("deviceorientationabsolute", handler); removeEventListener("deviceorientation", handler); removeEventListener("deviceorientation", tiltOnly);
    if (sensor) try { sensor.stop(); } catch (e) {} clearTimeout(timer); stopLoop && stopLoop(); });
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
        sensor.start(); addEventListener("deviceorientation", tiltOnly);
      } catch (e) { sensor = null; if (e && e.name === "SecurityError") msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); else useEvents(); }
    } else useEvents();
    $("#start").textContent = "Starting…";
    timer = setTimeout(() => { const b = $("#start"); if (!b || got) return;
      b.innerHTML = `${ico("compass")}Try again`;
      if ($("#cmsg").hidden) msg(`<b>No compass reading yet.</b> This needs a phone or tablet with a compass sensor (most have one; laptops don't). ${help}`);
    }, 3000);
  };
  const setBearing = b => { bearing = b; onCourse = false; bug.toggleAttribute("hidden", b == null); if (b != null) bug.setAttribute("transform", `rotate(${b.toFixed(1)} 150 150)`);
    $("#lock").hidden = b != null; $("#rev").hidden = $("#free").hidden = b == null; paint(); };
  $("#lock").onclick = () => { setBearing((cur % 360 + 360) % 360); buzz(30); toast("Bearing held"); };
  $("#rev").onclick = () => { setBearing((bearing + 180) % 360); buzz([30, 60, 30]); toast("Mark flipped: turn until you're on course"); };
  $("#free").onclick = () => setBearing(null);
  paint(); $("#hd").textContent = "–"; $("#hc").textContent = ""; $("#guide").textContent = "Tap Start, then hold the phone flat.";
});

/* =====================================================================================================
   BREATHING – one ring shows the whole pattern, the shape in the middle is your lungs
   ===================================================================================================== */
const PAT = {
  box: { n: "Box", sig: "4 4 4 4", ph: [["in", 4], ["hold", 4], ["out", 4], ["rest", 4]], d: "In, hold, out, hold, four counts each. Steadies a racing heart before you deal with a problem." },
  calm: { n: "Calm", sig: "5 5", ph: [["in", 5], ["out", 5]], d: "Slow, even breaths with no holding. The easiest place to start, and a good one to do with a child." },
  long: { n: "Long exhale", sig: "4 6", ph: [["in", 4], ["out", 6]], d: "Breathe out for longer than you breathe in. A gentle way to wind down." },
  p478: { n: "4-7-8", sig: "4 7 8", ph: [["in", 4], ["hold", 7], ["out", 8]], rounds: 4, d: "In through the nose, hold, then a long slow breath out through the mouth. Often used at bedtime. Four rounds, then breathe normally." },
  power: { n: "Power rounds", sig: "30 + hold", d: "Wim Hof-style breathing: 30 fuller breaths, a hold with empty lungs, one recovery breath. Three rounds. This one wakes you up; it is not for calming down." }
};
const WORD = { in: "Breathe in", hold: "Hold", out: "Breathe out", rest: "Hold" }, SHORT = { in: "In", hold: "Hold", out: "Out", rest: "Hold" };
route(/^wellbeing\/breathe$/, async () => {
  const st = Object.assign({ pat: "box", min: 4 }, store.get("breath", {})); if (!PAT[st.pat]) st.pat = "box";
  const N = 72, R0 = 50, R1 = 104;
  setPage("Breathing", `<div class="ins breathe">
   <div class="pats" id="pats" role="radiogroup" aria-label="Breathing pattern">${Object.entries(PAT).map(([k, p]) => `<button type="button" role="radio" aria-checked="${k === st.pat}" data-v="${k}"><b>${p.n}</b><small>${p.sig}</small></button>`).join("")}</div>
   <section class="stage" id="bstage">
    <div class="lungwrap">
     <svg class="lung" viewBox="0 0 300 300" aria-hidden="true"><g id="arcs"></g><path id="halo" class="halo"/><path id="core" class="core"/><circle id="dot" r="7" class="dot" cx="150" cy="12"/></svg>
     <div class="say"><b id="bw">Ready</b><span id="bn"></span></div>
    </div>
    <div class="legend" id="legend"></div>
    <p class="sub" id="bsub"></p>
   </section>
   <section class="ctl">
    <div id="minwrap">${seg("bmin", [[2, "2 min"], [4, "4 min"], [6, "6 min"]], st.min, "How long")}</div>
    <div class="btns"><button type="button" id="go">Start</button><button type="button" class="ghost" id="rst" hidden>Reset</button></div>
    ${cueRow(["vib", "snd"])}
   </section>
   <p class="small" id="bnote"></p>
   <p class="small">If you feel light-headed, stop and breathe normally. With vibration on you can close your eyes: one buzz to breathe in, two to hold, a long one to breathe out.</p></div>`);
  wireCues();
  const core = $("#core"), halo = $("#halo"), dot = $("#dot"), arcs = $("#arcs"), bw = $("#bw"), bn = $("#bn"), stage = $("#bstage");
  let mode = "idle", el = 0, wob = 0, lock = null, stopLoop = null, lastKey = "", view = { exp: .12, word: "Ready", num: "", ang: 0, hold: false }, pw = null;
  const blob = (R, ph) => { let d = ""; const a = reduced() ? 0 : .035;
    for (let i = 0; i <= N; i++) { const t = i / N * 6.2832, r = R * (1 + a * (Math.sin(3 * t + wob * .7 + ph) * .5 + Math.sin(5 * t - wob * .5) * .3 + Math.sin(2 * t + wob * .3 + ph) * .2));
      d += `${i ? "L" : "M"}${(150 + r * Math.cos(t)).toFixed(1)} ${(150 + r * Math.sin(t)).toFixed(1)}`; } return d + "Z"; };
  const arc = (a0, a1, r = 138) => { const p = a => [150 + r * Math.sin(a), 150 - r * Math.cos(a)], [x0, y0] = p(a0), [x1, y1] = p(a1); return `M${x0.toFixed(1)} ${y0.toFixed(1)}A${r} ${r} 0 ${a1 - a0 > Math.PI ? 1 : 0} 1 ${x1.toFixed(1)} ${y1.toFixed(1)}`; };
  const paint = () => {
    const R = R0 + (R1 - R0) * clamp(view.exp, 0, 1);
    core.setAttribute("d", blob(R, 0)); halo.setAttribute("d", blob(R * 1.13 + 4, 1.7));
    dot.setAttribute("cx", (150 + 138 * Math.sin(view.ang)).toFixed(1)); dot.setAttribute("cy", (150 - 138 * Math.cos(view.ang)).toFixed(1));
    stage.classList.toggle("holding", !!view.hold);
    if (bw.textContent !== view.word) bw.textContent = view.word; if (bn.textContent !== String(view.num)) bn.textContent = view.num;
  };
  const cueFor = (k, d) => { if (k === "in") { buzz(60); cue.snd && tone(196, 294, d); } else if (k === "out") { buzz(260); cue.snd && tone(294, 196, d); } else buzz([40, 70, 40]); };
  const setArcs = (ph, active) => {
    const tot = ph.reduce((a, p) => a + p[1], 0), gap = ph.length > 1 ? .05 : 0; let a = 0;
    arcs.innerHTML = ph.map(([k, d], i) => { const a0 = a + gap / 2, a1 = a + d / tot * 6.2832 - gap / 2; a += d / tot * 6.2832; return `<path d="${arc(a0, Math.max(a1, a0 + .01))}" class="arc ${k}${i === active ? " on" : ""}"/>`; }).join("");
    $("#legend").innerHTML = ph.map(([k, d], i) => `<span class="${i === active ? "on" : ""}">${SHORT[k]} <b>${d}</b></span>`).join("");
  };
  const markArc = i => { $$(".arc", arcs).forEach((p, j) => p.classList.toggle("on", j === i)); $$("#legend span").forEach((p, j) => p.classList.toggle("on", j === i)); };
  const finish = (word, sub) => { mode = "done"; view = { exp: .12, word, num: "", ang: 0, hold: false }; markArc(-1); $("#bsub").textContent = sub || ""; $("#go").textContent = "Go again"; $("#rst").hidden = true; lock && lock.release && lock.release(); lock = null; buzz([60, 80, 60, 80, 200]); cue.snd && tone(294, 392, 1.2); };

  /* steady patterns: everything is a pure function of elapsed seconds, so pausing and resuming can't drift */
  const steady = dt => {
    const p = PAT[st.pat], cyc = p.ph.reduce((a, x) => a + x[1], 0), total = p.rounds ? p.rounds * cyc : Math.ceil(st.min * 60 / cyc) * cyc;
    el += dt; if (el >= total) return finish("Well done", `${Math.round(total / cyc)} rounds of ${p.n}.`);
    let c = el % cyc, i = 0, acc = 0; while (c >= p.ph[i][1]) { c -= p.ph[i][1]; acc += p.ph[i][1]; i++; }
    const [k, d] = p.ph[i], u = c / d, key = Math.floor(el / cyc) + ":" + i;
    if (key !== lastKey) { lastKey = key; markArc(i); cueFor(k, d); }
    view = { exp: k === "in" ? ease(u) : k === "hold" ? 1 : k === "out" ? 1 - ease(u) : 0, word: WORD[k], num: Math.ceil(d - c), ang: (acc + c) / cyc * 6.2832, hold: k === "hold" || k === "rest" };
    $("#bsub").textContent = p.rounds ? `Round ${Math.floor(el / cyc) + 1} of ${p.rounds}` : `${mmss(total - el)} left`;
  };
  /* power rounds: 30 fuller breaths → hold on empty until you choose to breathe → one full breath held 15 s. Three rounds. */
  const power = dt => {
    pw.t += dt; const B = 3.2, n = 30;
    if (pw.s === "breaths") { const i = Math.floor(pw.t / B), c = pw.t - i * B;
      if (i >= n) { pw.s = "empty"; pw.t = 0; buzz([40, 70, 40]); $("#go").textContent = "I need to breathe"; $("#bsub").textContent = "Let the air go and wait. Don't force it: breathe when your body asks."; return; }
      const inn = c < 1.7, key = "b" + pw.r + ":" + i + inn; if (key !== lastKey) { lastKey = key; buzz(inn ? 40 : 15); }
      view = { exp: inn ? ease(c / 1.7) : 1 - ease((c - 1.7) / 1.5), word: inn ? "In" : "Let go", num: `${i + 1} / ${n}`, ang: pw.t / (B * n) * 6.2832, hold: false };
      $("#bsub").textContent = `Round ${pw.r} of 3 · fuller breaths than normal, not forced`;
    } else if (pw.s === "empty") { view = { exp: 0, word: "Hold, lungs empty", num: mmss(pw.t), ang: 0, hold: true };
      if (pw.t > 180) pw.next();
    } else { const c = pw.t;
      if (c >= 20) { if (pw.r >= 3) return finish("Done", `Holds: ${pw.holds.map(mmss).join(", ")}. Breathe normally for a minute before you stand up.`); pw.r++; pw.s = "breaths"; pw.t = 0; $("#go").textContent = "Pause"; return; }
      const k = c < 2 ? "in" : c < 17 ? "hold" : "out", key = "r" + pw.r + k; if (key !== lastKey) { lastKey = key; cueFor(k, k === "in" ? 2 : 3); }
      view = { exp: k === "in" ? ease(c / 2) : k === "hold" ? 1 : 1 - ease((c - 17) / 3), word: k === "in" ? "One big breath in" : k === "hold" ? "Hold" : "Let go", num: k === "hold" ? Math.ceil(17 - c) : "", ang: 0, hold: k === "hold" };
      $("#bsub").textContent = `Round ${pw.r} of 3 · recovery breath`;
    }
  };
  const frame = dt => { wob += dt; if (mode === "run") (st.pat === "power" ? power : steady)(dt); else if (mode === "idle" || mode === "done") view.exp = .12 + (reduced() ? 0 : .03 * Math.sin(wob * 1.2)); paint(); };
  const reset = () => { mode = "idle"; el = 0; lastKey = ""; pw = null; view = { exp: .12, word: "Ready", num: "", ang: 0, hold: false }; lock && lock.release && lock.release(); lock = null;
    const p = PAT[st.pat], isP = st.pat === "power";
    setArcs(isP ? [["in", 30], ["rest", 6], ["hold", 4]] : p.ph, -1); if (isP) $("#legend").innerHTML = "<span>30 breaths</span><span>Hold empty</span><span>Hold full <b>15</b></span>";
    $("#bsub").textContent = p.d; $("#minwrap").hidden = isP || !!p.rounds; $("#go").textContent = isP ? "I'm sitting down, away from water. Start" : "Start"; $("#rst").hidden = true;
    $("#bnote").innerHTML = isP ? `<b>Before power rounds:</b> sit or lie down somewhere safe. This breathing can make you faint, so never do it in or near water, in the bath, while driving or standing. Tingling and light-headedness are common; stop if you feel unwell. It isn't recommended in pregnancy or with epilepsy, and with a heart or blood-pressure condition or any serious illness, ask your doctor first. Based on the published Wim Hof Method steps; not affiliated. <a href="https://www.wimhofmethod.com/safety-warnings" target="_blank" rel="noopener">Their safety guidance</a>.` : "";
    paint(); };
  $("#pats").addEventListener("click", e => { const b = e.target.closest("[data-v]"); if (!b) return; st.pat = b.dataset.v; store.set("breath", st); $$("#pats [data-v]").forEach(x => x.setAttribute("aria-checked", String(x === b))); tap(); reset(); });
  onSeg("bmin", v => { st.min = +v; store.set("breath", st); if (mode !== "run") reset(); });
  $("#go").onclick = async () => {
    audio();
    if (st.pat === "power" && mode === "run" && pw && pw.s === "empty") return pw.next();
    if (mode === "run") { mode = "pause"; $("#go").textContent = "Resume"; return; }
    if (mode === "pause") { mode = "run"; $("#go").textContent = pw && pw.s === "empty" ? "I need to breathe" : "Pause"; return; }
    reset(); $("#go").textContent = "Pause"; $("#rst").hidden = false;
    if (st.pat === "power") pw = { r: 1, s: "breaths", t: 0, holds: [], next() { this.holds.push(this.t); this.s = "recover"; this.t = 0; lastKey = ""; $("#go").textContent = "Pause"; } };
    mode = "run"; lock = await wakeLock();
  };
  $("#rst").onclick = reset;
  stopLoop = loop(frame);
  setCleanup(() => { stopLoop(); lock && lock.release && lock.release(); });
  reset();
});

/* =====================================================================================================
   10-MINUTE MOVEMENT – a player you can follow from across the room
   ===================================================================================================== */
const EX = [["ex-march", "March on the spot", "Lift knees, swing arms."], ["ex-squat", "Sit-to-stand", "Stand up from a chair and sit back down slowly."],
  ["ex-wallpush", "Wall press-ups", "Hands on the wall at shoulder height, bend elbows, push back."], ["ex-lunge", "Supported lunges", "Hold a chair, step forward and bend both knees a little. Swap sides halfway.", 1],
  ["ex-plank", "Plank", "On forearms and knees (or toes), body straight. Rest if you need to."], ["ex-hamstring", "Hamstring stretch", "Sit, one leg straight, reach towards your toes. Swap halfway.", 1],
  ["ex-catcow", "Cat-cow", "On hands and knees, slowly round then arch your back with each breath."], ["ex-chest", "Doorway chest stretch", "Forearms on the door frame, lean gently through."]];
route(/^wellbeing\/move$/, async () => {
  const WORK = 50, REST = 20, CIRC = 2 * Math.PI * 46;
  setPage("10-minute movement", `<div class="ins move">
   <section class="stage" id="mv">
    <div class="segs" id="segs" aria-hidden="true">${EX.map(() => "<i><u></u></i>").join("")}</div>
    <div class="pic"><img id="mi" src="/img/${EX[0][0]}.jpg" alt=""><span class="flag" id="mflag" hidden></span></div>
    <p class="kick" id="mk">Eight gentle exercises · ${WORK} seconds each, ${REST} seconds' rest</p>
    <h2 id="mt">${EX[0][1]}</h2><p class="sub" id="md">${EX[0][2]}</p>
    <div class="clock" id="mclock" hidden><svg viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="46" class="trk"/><circle cx="50" cy="50" r="46" class="prg" id="mring" stroke-dasharray="${CIRC.toFixed(1)}" stroke-dashoffset="0" transform="rotate(-90 50 50)"/></svg><b id="mc" aria-live="off">${WORK}</b></div>
   </section>
   <section class="ctl">
    <div class="btns three"><button type="button" class="ghost" id="mprev" aria-label="Previous exercise" hidden>Back</button><button type="button" id="mgo">${ico("run")}Start</button><button type="button" class="ghost" id="mskip" hidden>Skip</button></div>
    ${cueRow(["beep", "voice", "vib"])}
   </section>
   <ol class="exlist" id="mlist">${EX.map(([im, t, d], i) => `<li><button type="button" data-i="${i}"><img src="/img/${im}.jpg" alt="" loading="lazy"><span><b>${t}</b><small>${d}</small></span></button></li>`).join("")}</ol>
   <p class="small">Go at your own pace; it's fine to sit some out. Stop if anything hurts, and check with your GP before starting new exercise if you have a heart or joint condition.</p></div>`);
  wireCues();
  let i = 0, rest = false, left = WORK, mode = "idle", lock = null, half = false, lastSec = -1;
  const bip = (f, d) => { if (cue.beep) beep(f, d); };
  const paint = () => { const e = EX[i], dur = rest ? REST : WORK;
    $("#mi").src = `/img/${e[0]}.jpg`; $("#mt").textContent = e[1]; $("#md").textContent = e[2];
    $("#mk").textContent = rest ? "Rest · next up" : `Exercise ${i + 1} of ${EX.length}`; $("#mv").classList.toggle("resting", rest);
    $("#mc").textContent = Math.ceil(left); $("#mring").setAttribute("stroke-dashoffset", (CIRC * (1 - left / dur)).toFixed(1));
    $$("#segs i").forEach((s, j) => { s.className = j < i ? "done" : j === i ? "on" : ""; s.firstElementChild.style.width = j < i ? "100%" : j === i && !rest ? `${100 * (1 - left / WORK)}%` : "0"; });
    $$("#mlist button").forEach((b, j) => b.classList.toggle("on", j === i)); $("#mprev").disabled = i === 0;
  };
  const begin = (n, asRest) => { i = n; rest = !!asRest; left = rest ? REST : WORK; half = false; lastSec = -1; $("#mflag").hidden = true;
    if (rest) { bip(520, .25); buzz(120); say(`Rest. Next, ${EX[i][1]}.`); } else { bip(880, .18); buzz([60, 60, 60]); say(EX[i][1]); } paint(); };
  const done = () => { mode = "done"; stopL(); lock && lock.release && lock.release(); bip(660, .5); buzz([80, 80, 80, 80, 240]); say("All done. Well done.");
    $("#mv").innerHTML = `<div class="finish"><div class="segs">${EX.map(() => '<i class="done"><u style="width:100%"></u></i>').join("")}</div><h2>All done</h2><p class="sub">Eight exercises, about ten minutes of movement. Same time tomorrow?</p></div>`;
    $(".move .ctl").innerHTML = `<div class="btns"><button type="button" id="again">Go again</button><a class="btn ghost" href="#/wellbeing">Back to wellbeing</a></div>`; $("#again").onclick = () => render(); };
  let stopL = () => {};
  const tick = dt => { if (mode !== "run") return; left -= dt;
    if (!rest && EX[i][3] && !half && left <= WORK / 2) { half = true; const f = $("#mflag"); f.textContent = "Swap sides"; f.hidden = false; bip(700, .12); setTimeout(() => bip(700, .12), 220); buzz([50, 60, 50]); say("Swap sides"); setTimeout(() => { f.hidden = true; }, 5000); }
    const sec = Math.ceil(left); if (sec !== lastSec) { lastSec = sec; if (sec <= 3 && sec > 0) bip(440, .07); }
    if (left <= 0) { if (rest) begin(i, false); else if (i === EX.length - 1) return done(); else begin(i + 1, true); return; }
    paint(); };
  const start = async () => { audio(); mode = "run"; $("#mclock").hidden = false; $("#mprev").hidden = $("#mskip").hidden = false; $("#mgo").textContent = "Pause"; lock = await wakeLock(); stopL(); stopL = loop(tick); };
  $("#mgo").onclick = () => { if (mode === "idle") { begin(0, false); start(); } else if (mode === "run") { mode = "pause"; hush(); $("#mgo").textContent = "Resume"; } else if (mode === "pause") { mode = "run"; $("#mgo").textContent = "Pause"; } };
  $("#mskip").onclick = () => { if (rest) begin(i, false); else if (i === EX.length - 1) done(); else begin(i + 1, true); };
  $("#mprev").onclick = () => begin(Math.max(0, rest ? i - 1 : left > WORK - 3 ? i - 1 : i), false);
  $("#mlist").addEventListener("click", e => { const b = e.target.closest("[data-i]"); if (!b) return; begin(+b.dataset.i, false); if (mode === "idle") start(); else if (mode === "pause") { mode = "run"; $("#mgo").textContent = "Pause"; } $("#mv").scrollIntoView({ behavior: reduced() ? "auto" : "smooth", block: "start" }); });
  setCleanup(() => { stopL(); hush(); lock && lock.release && lock.release(); });
  paint();
});

/* =====================================================================================================
   WELLBEING HOME + CALM PRACTICES – each practice is something you do on the screen, not a paragraph
   ===================================================================================================== */
route(/^wellbeing$/, async () => {
  setPage("Wellbeing", `<p class="muted" style="margin-top:1rem">Small daily habits keep a household steady through a long outage, and through ordinary weeks too.</p>
   <div class="grid">${tile("#/wellbeing/breathe", "wind", "Breathing", "Five guided patterns, eyes open or closed")}${tile("#/wellbeing/move", "run", "10-minute movement", "Eight gentle exercises, timed for you")}${tile("#/wellbeing/calm", "leaf", "Calm practices", "Grounding, body scan, worry time, sleep")}</div>
   <section class="panel"><h3>Talk to someone</h3><div class="callrow"><div class="t"><b>Samaritans</b><span>Any time, free, confidential</span></div><a class="btn small ghost" href="tel:116123">116 123</a></div>
   <div class="callrow"><div class="t"><b>Text About It</b><span>Text HELLO, any time</span></div><a class="btn small ghost" href="sms:50808?&body=HELLO">50808</a></div>
   <div class="callrow"><div class="t"><b>Childline</b><span>For under-18s</span></div><a class="btn small ghost" href="tel:1800666666">1800 66 66 66</a></div></section>
   <p class="small">Games, routines and keeping children's spirits up: <a href="#/read/13">Volume 13</a>.</p>`);
});
const CALM = [
  ["ground", "leaf", "5-4-3-2-1 grounding", "When worry is running away with you", "2 min"],
  ["scan", "heart", "Three-minute body scan", "Toes to the top of your head", "3 min"],
  ["worry", "plan", "Worry time", "Park worries now, deal with them in one slot", "15 min a day"],
  ["cuppa", "coffee", "Mindful cuppa", "A small reset in a long day", "2 min"],
  ["good", "sparkle", "Three good things", "Each evening, everyone in the house", "Evenings"],
  ["sleep", "candle", "Sleep in a power cut", "Tonight's wind-down list", "Bedtime"],
  ["outside", "wind", "Get outside", "A short walk in daylight", "Daily"]];
const samaritans = `<p class="small">If you or someone at home is struggling, talk to your GP, or call Samaritans on <a href="tel:116123">116 123</a> any time.</p>`;
route(/^wellbeing\/calm$/, async () => {
  setPage("Calm practices", `<div class="ins calm"><ul class="menu">${CALM.map(([id, ic, t, s, when]) => `<li><a href="#/wellbeing/calm/${id}">${ico(ic)}<span><b>${t}</b><small>${s}</small></span><em>${when}</em></a></li>`).join("")}</ul>${samaritans}</div>`);
});
const calmPage = (id, body) => { const c = CALM.find(x => x[0] === id); setPage(c[2], `<div class="ins calm ${id}">${body}${backLink("#/wellbeing/calm", "All calm practices")}${samaritans}</div>`); };

/* 5-4-3-2-1: fifteen dots; name one thing, tap, a dot fills */
route(/^wellbeing\/calm\/ground$/, async () => {
  const S = [[5, "see"], [4, "touch"], [3, "hear"], [2, "smell"], [1, "taste"]];
  calmPage("ground", `<section class="stage"><p class="kick" id="gk"></p><h2 id="gh"></h2>
    <button type="button" class="tri" id="tri" aria-label="Tap each time you name one">${S.map(([n], r) => `<span class="r">${[...Array(n)].map((_, j) => `<i data-r="${r}"></i>`).join("")}</span>`).join("")}</button>
    <p class="sub" id="gs">Say each one out loud, or in your head, then tap.</p></section>
   <section class="ctl btns"><button type="button" id="gt">Named one</button><button type="button" class="ghost" id="gr">Start again</button></section>
   <p class="small">Works well with children: do it together and take turns.</p>`);
  let n = 0; const dots = $$("#tri i");
  const paint = () => { let acc = 0, row = S.findIndex(([c]) => (acc += c) > n); const done = n >= 15;
    dots.forEach((d, k) => { d.className = k < n ? "on" : !done && +d.dataset.r === row ? "now" : ""; });
    if (done) { $("#gk").textContent = "That's all five"; $("#gh").textContent = "You're here, now."; $("#gs").textContent = "Notice your feet on the floor and take one slow breath."; $("#gt").hidden = true; return; }
    $("#gt").hidden = false; const [c, w] = S[row], leftInRow = acc - n;
    $("#gk").textContent = `${leftInRow} to go`; $("#gh").textContent = `${c} thing${c > 1 ? "s" : ""} you can ${w}`; };
  const hit = () => { if (n >= 15) return; n++; buzz([5, 9, 12, 14, 15].includes(n) ? [40, 60, 40] : 25); paint(); };
  $("#tri").onclick = $("#gt").onclick = hit; $("#gr").onclick = () => { n = 0; paint(); }; paint();
});

/* body scan: a band of attention climbs the figure over three minutes */
route(/^wellbeing\/calm\/scan$/, async () => {
  const REG = [["Toes and feet", 286], ["Ankles and calves", 248], ["Knees and thighs", 198], ["Hips and seat", 158], ["Belly and lower back", 128], ["Chest, arms and hands", 98], ["Shoulders and neck", 62], ["Jaw and face", 34], ["The top of your head", 12]], EACH = 20, TOTAL = REG.length * EACH;
  calmPage("scan", `<section class="stage"><div class="scanrow">
     <svg class="body" viewBox="0 0 120 300" aria-hidden="true"><defs><clipPath id="bodyclip"><circle cx="60" cy="26" r="20"/><rect x="50" y="42" width="20" height="18"/><rect x="33" y="54" width="54" height="104" rx="22"/><rect x="12" y="58" width="17" height="100" rx="8.5"/><rect x="91" y="58" width="17" height="100" rx="8.5"/><rect x="36" y="140" width="22" height="150" rx="11"/><rect x="62" y="140" width="22" height="150" rx="11"/><ellipse cx="44" cy="290" rx="14" ry="8"/><ellipse cx="76" cy="290" rx="14" ry="8"/></clipPath>
      <linearGradient id="bandg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity="0"/><stop offset=".5" stop-color="var(--accent)"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>
      <g clip-path="url(#bodyclip)"><rect width="120" height="300" class="skin"/><rect id="soft" x="0" y="300" width="120" height="0" class="soft"/><rect id="band" x="0" y="264" width="120" height="48" fill="url(#bandg)"/></g></svg>
     <div class="scantxt"><p class="kick" id="sk">Sit or lie down</p><h2 id="sh">Ready when you are</h2><p class="sub" id="ss">Move your attention slowly from your toes to the top of your head, noticing tension and letting each part soften as you breathe out.</p><b class="tm" id="st">${mmss(TOTAL)}</b></div></div></section>
   <section class="ctl"><div class="btns"><button type="button" id="sgo">Start</button><button type="button" class="ghost" id="srst" hidden>Start again</button></div>${cueRow(["voice", "vib"])}</section>
   <p class="small">With voice or vibration on you can close your eyes: each new part is announced.</p>`);
  wireCues();
  let el = 0, mode = "idle", idx = -1, y = 288, lock = null;
  const paint = () => { $("#band").setAttribute("y", (y - 24).toFixed(1)); $("#soft").setAttribute("y", y.toFixed(1)); $("#soft").setAttribute("height", (300 - y).toFixed(1)); $("#st").textContent = mmss(Math.max(0, TOTAL - el)); };
  const stopL = loop(dt => { if (mode !== "run") return; el += dt;
    if (el >= TOTAL) { mode = "done"; y = 0; paint(); $("#sk").textContent = "Finished"; $("#sh").textContent = "Take a moment"; $("#ss").textContent = "Notice how your whole body feels before you get up."; $("#sgo").hidden = true; buzz([60, 80, 200]); say("Finished. Take a moment before you get up."); lock && lock.release && lock.release(); return; }
    const i = Math.min(REG.length - 1, Math.floor(el / EACH));
    if (i !== idx) { idx = i; $("#sk").textContent = `${i + 1} of ${REG.length}`; $("#sh").textContent = REG[i][0]; $("#ss").textContent = "Notice any tension. Let it soften as you breathe out."; buzz(50); say(REG[i][0]); }
    y += (REG[i][1] - y) * (reduced() ? 1 : 1 - Math.exp(-dt * 1.6)); paint(); });
  $("#sgo").onclick = async () => { if (mode === "run") { mode = "pause"; hush(); $("#sgo").textContent = "Resume"; return; } mode = "run"; $("#sgo").textContent = "Pause"; $("#srst").hidden = false; lock = lock || await wakeLock(); };
  $("#srst").onclick = () => render();
  setCleanup(() => { stopL(); hush(); lock && lock.release && lock.release(); }); paint();
});

/* worry time: park them as they come; one 15-minute slot to go through the list */
route(/^wellbeing\/calm\/worry$/, async () => {
  const st = Object.assign({ items: [] }, store.get("worry", {})), SLOT = 15 * 60;
  calmPage("worry", `<section class="stage"><p class="kick" id="wk"></p><h2 id="wh"></h2>
    <form id="wf" class="addline"><input id="wi" type="text" maxlength="80" placeholder="What's on your mind?" aria-label="Add a worry" autocomplete="off" enterkeyhint="done"><button type="submit">Park it</button></form>
    <ul class="worries" id="wlist"></ul></section>
   <section class="ctl btns"><button type="button" id="wgo" class="ghost">Start my 15 minutes</button></section>
   <p class="small">Write worries down as they come, then deal with them all in one 15-minute slot each day. Outside that slot, tell yourself: it's on the list. Saved on this device only; nothing is sent anywhere.</p>`);
  let left = 0, t = null;
  const save = () => store.set("worry", st);
  const paint = () => { const n = st.items.length, on = left > 0;
    $("#wk").textContent = on ? `Worry time · ${mmss(left)} left` : n ? `${n} parked` : "Nothing parked";
    $("#wh").textContent = on ? "Take them one at a time" : n ? "It's on the list." : "Get it out of your head";
    $("#wlist").innerHTML = st.items.map((w, i) => `<li><span>${esc(w)}</span>${on ? `<button type="button" class="small" data-i="${i}">Dealt with</button>` : `<button type="button" class="small ghost" data-i="${i}" aria-label="Remove">✕</button>`}</li>`).join("") || `<li class="empty">Add the first one above. Then leave it here until your slot.</li>`;
    $("#wgo").hidden = !n && !on; $("#wgo").textContent = on ? "End for today" : "Start my 15 minutes"; };
  $("#wf").onsubmit = e => { e.preventDefault(); const v = $("#wi").value.trim(); if (!v) return; st.items.push(v); save(); $("#wi").value = ""; buzz(25); paint(); if (!left) toast("Parked. It's on the list."); };
  $("#wlist").onclick = e => { const b = e.target.closest("[data-i]"); if (!b) return; st.items.splice(+b.dataset.i, 1); save(); paint(); };
  $("#wgo").onclick = () => { clearInterval(t); if (left > 0) { left = 0; return paint(); } left = SLOT; paint();
    t = setInterval(() => { left--; if (left <= 0) { clearInterval(t); left = 0; buzz([80, 80, 200]); toast("Time's up. Whatever's left stays parked until tomorrow."); } paint(); }, 1000); };
  setCleanup(() => clearInterval(t)); paint();
});

/* mindful cuppa: three prompts, one sense each */
route(/^wellbeing\/calm\/cuppa$/, async () => {
  const STEPS = [["Warmth", "Hold the mug in both hands. Feel where it's warmest."], ["Smell", "Bring it close. Breathe in slowly through your nose before you sip."], ["Taste", "Take one small sip and let it sit for a moment. What do you notice?"], ["That's it", "A small reset in a long day. Finish your drink without your phone."]];
  calmPage("cuppa", `<section class="stage"><svg class="mug" viewBox="0 0 200 190" aria-hidden="true"><g class="steam"><path d="M72 62c-10-14 10-22 0-38"/><path d="M100 58c-10-16 10-26 0-44"/><path d="M128 62c-10-14 10-22 0-38"/></g><path class="cup" d="M44 78h112v58a40 40 0 01-40 40H84a40 40 0 01-40-40z"/><path class="tea" d="M52 86h96v8H52z"/><path class="handle" d="M156 94h10a22 22 0 010 44h-12"/></svg>
    <p class="kick" id="ck"></p><h2 id="ch"></h2><p class="sub" id="cs"></p><div class="pips" id="cp">${"<i></i>".repeat(3)}</div></section>
   <section class="ctl btns"><button type="button" id="cn">Next</button></section>
   <p class="small">Make a hot drink and give it your full attention: the warmth of the mug, the smell, the taste.</p>`);
  let i = 0; const paint = () => { const [h, s] = STEPS[i]; $("#ck").textContent = i < 3 ? `${i + 1} of 3` : ""; $("#ch").textContent = h; $("#cs").textContent = s; $$("#cp i").forEach((p, j) => p.className = j < i ? "on" : j === i ? "now" : ""); $("#cn").textContent = i === 3 ? "Again" : i === 2 ? "Finish" : "Next"; };
  $("#cn").onclick = () => { i = (i + 1) % 4; buzz(25); paint(); }; paint();
});

/* three good things: tonight's three, and the evenings before */
route(/^wellbeing\/calm\/good$/, async () => {
  const st = store.get("good", {}), d = today(), mine = st[d] || ["", "", ""];
  const days = Object.keys(st).filter(k => k !== d && st[k].some(Boolean)).sort().reverse();
  calmPage("good", `<section class="stage"><p class="kick" id="gk"></p><h2>What went well today?</h2>
    <div class="goods">${[0, 1, 2].map(i => `<label class="gline"><i>${i + 1}</i><input type="text" maxlength="90" data-i="${i}" value="${esc(mine[i] || "")}" placeholder="${["Something small counts", "Someone who helped", "Something you're grateful for"][i]}" autocomplete="off"></label>`).join("")}</div></section>
   <p class="small">Each evening, everyone in the house names three things that went well or that they're grateful for. Keeps morale up in a long outage. Say them out loud round the table; write them here if you'd like to look back. Saved on this device only.</p>
   ${days.length ? `<section class="panel"><h3>Earlier evenings</h3>${days.slice(0, 14).map(k => `<div class="eve"><b>${new Date(k + "T00:00").toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" })}</b><span>${st[k].filter(Boolean).map(esc).join(" · ")}</span></div>`).join("")}</section>` : ""}`);
  const paint = () => { const n = mine.filter(x => x.trim()).length; $("#gk").textContent = n === 3 ? "Three of three. Lovely." : `${n} of 3 this evening`; $$(".gline").forEach((l, i) => l.classList.toggle("on", !!mine[i].trim())); };
  $(".goods").addEventListener("input", e => { mine[+e.target.dataset.i] = e.target.value; st[d] = mine; store.set("good", st); paint(); }); paint();
});

/* sleep in a power cut: tonight's list */
route(/^wellbeing\/calm\/sleep$/, async () => {
  const ITEMS = ["Same bedtime as usual", "Warm layers on", "A hat, if the room is cold", "Phone charging outside the bedroom", "Curtains ready to open for morning daylight"];
  const st = store.get("sleep", {}), d = today(), on = st.d === d ? st.on : [];
  calmPage("sleep", `<section class="stage"><div class="stars" id="stars" aria-hidden="true">${ITEMS.map(() => `<svg viewBox="0 0 24 24"><path d="M12 2l2.6 6.6L21 9.3l-5 4.4 1.6 6.8L12 17l-5.6 3.5L8 13.7 3 9.3l6.4-.7z"/></svg>`).join("")}</div><p class="kick" id="zk"></p><h2 id="zh">Tonight's wind-down</h2>
    <div class="checks" id="zc">${ITEMS.map((t, i) => `<button type="button" class="sw wide" role="switch" aria-checked="${on.includes(i)}" data-i="${i}"><i></i><span>${t}</span></button>`).join("")}</div></section>
   <p class="small">Keep a routine: same bedtime, warm layers, a hat in a cold room. Get daylight in the morning, and keep screens out of the bedroom so phones stay charged. The list clears itself each day.</p>`);
  const paint = () => { const n = $$('#zc [aria-checked="true"]').length; $("#zk").textContent = `${n} of ${ITEMS.length}`; $("#zh").textContent = n === ITEMS.length ? "All set. Sleep well." : "Tonight's wind-down"; $$("#stars svg").forEach((s, i) => s.classList.toggle("on", i < n)); };
  $("#zc").onclick = e => { const b = e.target.closest("[data-i]"); if (!b) return; const v = b.getAttribute("aria-checked") !== "true"; b.setAttribute("aria-checked", String(v)); buzz(20);
    store.set("sleep", { d, on: $$('#zc [aria-checked="true"]').map(x => +x.dataset.i) }); paint(); }; paint();
});

/* get outside: this week at a glance */
route(/^wellbeing\/calm\/outside$/, async () => {
  const st = store.get("outside", {}), now = new Date(), d = today();
  const week = [...Array(7)].map((_, i) => { const x = new Date(now); x.setDate(now.getDate() - 6 + i); return [`${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`, x.toLocaleDateString(undefined, { weekday: "short" })]; });
  calmPage("outside", `<section class="stage"><p class="kick" id="ok"></p><h2 id="oh"></h2>
    <div class="week" id="ow">${week.map(([k, n]) => `<span class="${k === d ? "today" : ""}" data-k="${k}"><i></i><small>${k === d ? "Today" : n}</small></span>`).join("")}</div></section>
   <section class="ctl"><div class="checks"><button type="button" class="sw wide" role="switch" id="o1" data-f="w"><i></i><span>I got outside in daylight today</span></button><button type="button" class="sw wide" role="switch" id="o2" data-f="n"><i></i><span>I checked on a neighbour</span></button></div></section>
   <p class="small">A short walk in daylight lifts mood and helps sleep. Check on a neighbour on the way. <a href="#/plan/neighbours">Your neighbours list</a></p>`);
  const paint = () => { const t = st[d] || {}; $("#o1").setAttribute("aria-checked", String(!!t.w)); $("#o2").setAttribute("aria-checked", String(!!t.n));
    $$("#ow span").forEach(s => { const x = st[s.dataset.k] || {}; s.classList.toggle("on", !!x.w); s.classList.toggle("nb", !!x.n); });
    const n = week.filter(([k]) => (st[k] || {}).w).length; $("#ok").textContent = `${n} of the last 7 days`; $("#oh").textContent = t.w ? "Done for today." : "Ten minutes is enough"; };
  $(".outside .checks").onclick = e => { const b = e.target.closest("[data-f]"); if (!b) return; st[d] = st[d] || {}; st[d][b.dataset.f] = !st[d][b.dataset.f]; buzz(20);
    Object.keys(st).sort().slice(0, -60).forEach(k => delete st[k]); store.set("outside", st); paint(); }; paint();
});

/* =====================================================================================================
   EMERGENCY NUMBERS – one big call button, your coordinates on the same screen, every row a tap target
   ===================================================================================================== */
const hemi = (v, p, n) => `${Math.abs(v).toFixed(5)}° ${v >= 0 ? p : n}`;
const dms = (v, p, n) => { const a = Math.abs(v), d = Math.floor(a), m = Math.floor((a - d) * 60), s = ((a - d - m / 60) * 3600).toFixed(1); return `${d}° ${m}′ ${s}″ ${v >= 0 ? p : n}`; };
const geoHelp = e => {
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
  const how = ios ? "On iPhone: Settings › Privacy &amp; Security › Location Services › turn it on, then Safari Websites › <b>While Using the App</b>. Then reload this page."
    : "On Android: tap the icon to the left of the web address (or ⋮ › Settings › Site settings), open <b>Permissions</b> › <b>Location</b> › <b>Allow</b>, and make sure Location is on in the phone's quick settings. Then reload this page.";
  const why = e.code === 1 ? "<b>Location isn't allowed for this site.</b>" : e.code === 3 ? "<b>No GPS fix yet.</b> Move outside or near a window and try again." : "<b>Location isn't available right now.</b> Check that Location is switched on.";
  return `<aside class="callout warn" style="text-align:left"><p>${why}</p><p>${how}</p></aside>`;
};
route(/^tools\/numbers$/, async () => {
  const rows = await numbers(), em = mainLine(rows);
  const link = num => {
    if (/text/i.test(num)) { const m = num.match(/(\w+) to (\d+)/i); return m ? `sms:${m[2]}?&body=${m[1]}` : null; }
    const m = num.match(/\d[\d ]{2,}\d/); return m ? "tel:" + m[0].replace(/\s/g, "") : null;
  };
  setPage("Emergency numbers", `<div class="ins nums">
   <a class="callbig" href="tel:${esc(em.call)}"><span class="ring">${ico("phone")}</span><span><b>Call ${esc(em.text)}</b><small>${esc(em.who || "Emergency services")}</small></span></a>
   <section class="stage tight" id="nloc"><p class="sub">Works from any phone, on any network, even without credit. Say which service, then your location.</p>
    <button type="button" class="ghost" id="nfind">${ico("pin")}Show my coordinates to read out</button></section>
   <div class="numlist">${rows.slice(1).map(r => { const l = link(r[1]), txt = /text/i.test(r[1]);
     // rows without a number (e.g. "Your county council") are local: point to the household plan
     if (!String(r[1] || "").trim()) return `<a class="numrow" href="#/plan/household"><span class="ni">${ico("plan")}</span><span class="nt"><b>${esc(r[0])}</b><small>${esc(r[2] || "")}. Add the number in your plan.</small></span></a>`;
     return l ? `<a class="numrow" href="${l}"><span class="ni">${ico(txt ? "sound" : "phone")}</span><span class="nt"><b>${esc(r[0])}</b><small>${esc(r[2] || "")}</small></span><em>${esc(r[1])}</em></a>`
       : `<div class="numrow"><span class="ni">${ico("ext")}</span><span class="nt"><b>${esc(r[0])}</b><small>${esc(r[2] || "")}</small></span><em>${esc(r[1])}</em></div>`; }).join("")}</div>
   <p class="small">${esc(edLabel())} edition · <button type="button" class="linkish" data-pick-country>Change country</button></p></div>`);
  let watch = null; setCleanup(() => watch !== null && navigator.geolocation.clearWatch(watch));
  $("#nfind").onclick = () => { const box = $("#nloc");
    if (!navigator.geolocation) { box.innerHTML = '<p class="sub">This device doesn\'t offer location.</p>'; return; }
    box.innerHTML = '<p class="sub">Getting a fix… this can take a minute outdoors.</p>';
    watch = navigator.geolocation.watchPosition(p => { const { latitude: la, longitude: lo, accuracy: ac } = p.coords;
      box.innerHTML = `<p class="kick">Read both lines to the call-taker</p><p class="coord">${hemi(la, "North", "South")}<br>${hemi(lo, "East", "West")}</p><p class="sub">Accurate to about ${Math.round(ac)} m · <a href="#/tools/where">More</a></p>`;
    }, e => { box.innerHTML = geoHelp(e) + '<p class="sub"><a href="#/tools/where">Open My location</a></p>'; }, { enableHighAccuracy: true, maximumAge: 5000, timeout: 120000 }); };
});

/* =====================================================================================================
   MY LOCATION – coordinates you can read aloud, and a picture of how sure the fix is
   ===================================================================================================== */
route(/^tools\/where$/, async () => {
  setPage("My location", `<div class="ins where">
   <section class="stage" id="loc">
    <svg class="fix" viewBox="0 0 200 200" aria-hidden="true"><circle cx="100" cy="100" r="92" class="f0"/><circle cx="100" cy="100" r="62" class="f0"/><circle cx="100" cy="100" r="32" class="f0"/><circle id="facc" cx="100" cy="100" r="0" class="facc"/><circle cx="100" cy="100" r="7" class="fdot"/></svg>
    <p class="kick" id="lk">Uses your phone's GPS, which works without mobile signal</p>
    <p class="coord" id="lc">–</p><p class="sub" id="ls">Stand outside or by a window for the best fix.</p>
   </section>
   <section class="ctl btns" id="lbtns"><button type="button" id="go">${ico("pin")}Find my location</button></section>
   <div id="lerr"></div>
   <p class="small">On a 112 or 999 call, read both lines slowly, with North or South and East or West. The shaded circle shows how sure the fix is: it shrinks as the phone locks on.</p></div>`);
  let watch = null, last = null; setCleanup(() => watch !== null && navigator.geolocation.clearWatch(watch));
  const text = () => `${last.la.toFixed(5)}, ${last.lo.toFixed(5)}`;
  const start = () => {
    if (!navigator.geolocation) { $("#ls").textContent = "This device doesn't offer location."; return; }
    $("#lerr").innerHTML = ""; $("#lk").textContent = "Getting a fix…"; $("#ls").textContent = "This can take a minute outdoors."; $("#loc").classList.add("seeking");
    if (watch !== null) navigator.geolocation.clearWatch(watch);
    watch = navigator.geolocation.watchPosition(p => {
      const { latitude: la, longitude: lo, accuracy: ac } = p.coords; const first = !last; last = { la, lo, ac };
      $("#loc").classList.remove("seeking"); $("#lk").textContent = "Read both lines aloud";
      $("#lc").innerHTML = `${hemi(la, "North", "South")}<br>${hemi(lo, "East", "West")}`;
      $("#ls").innerHTML = `Accurate to about <b>${Math.round(ac)} m</b> · updated ${new Date().toLocaleTimeString()}<br>${dms(la, "N", "S")} &nbsp; ${dms(lo, "E", "W")}`;
      // 5 m → small circle, 500 m and worse → fills the dial (log scale)
      $("#facc").setAttribute("r", (12 + 80 * clamp(Math.log10(Math.max(5, ac) / 5) / 2, 0, 1)).toFixed(1));
      if (first) { buzz(40); $("#lbtns").innerHTML = `<button type="button" id="cp">Copy</button><a class="btn ghost" id="sms" href="#">Text it</a>${navigator.share ? '<button type="button" class="ghost" id="sh">Share</button>' : ""}`;
        $("#cp").onclick = () => navigator.clipboard && navigator.clipboard.writeText(text()).then(() => toast("Copied"));
        $("#sms").onclick = e => { e.currentTarget.href = `sms:?&body=${encodeURIComponent("My location: " + text())}`; };
        if ($("#sh")) $("#sh").onclick = () => navigator.share({ text: "My location: " + text() }).catch(() => {}); }
    }, e => { $("#loc").classList.remove("seeking"); $("#lk").textContent = "No location yet"; $("#ls").textContent = ""; $("#lerr").innerHTML = geoHelp(e); $("#lbtns").innerHTML = `<button type="button" id="go">${ico("pin")}Try again</button>`; $("#go").onclick = start; },
    { enableHighAccuracy: true, maximumAge: 5000, timeout: 120000 });
  };
  $("#go").onclick = start;
  // if this site is already allowed to use location, don't make the person tap again
  try { navigator.permissions && navigator.permissions.query({ name: "geolocation" }).then(r => { if (r.state === "granted" && watch === null) start(); }).catch(() => {}); } catch (e) {}
});

/* =====================================================================================================
   LIGHT & SOS – whole-screen light in white or red, a visible SOS pattern, and the camera light where allowed
   ===================================================================================================== */
route(/^tools\/flash$/, async () => {
  const st = Object.assign({ col: "white", led: false }, store.get("torch", {}));
  const canLed = !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
  setPage("Light & SOS", `<div class="ins torch">
   <section class="stage">
    <button type="button" class="lamp" id="steady" aria-label="Turn the screen light on">${ico("light")}<b>Light on</b></button>
    <p class="sub">Turns the whole screen into a light. Turn your screen brightness up first.</p>
    ${seg("tcol", [["white", "White", "brightest"], ["red", "Red", "keeps your night vision"]], st.col, "Light colour")}
   </section>
   <section class="ctl"><div class="btns"><button type="button" class="ghost" id="sos">SOS signal</button></div>
    ${canLed ? `<div class="cues"><button type="button" class="sw" role="switch" aria-checked="${!!st.led}" id="led"><i></i><span>Also use the camera light</span></button></div>` : ""}</section>
   <p class="small">SOS is three short, three long, three short flashes, repeated. It's understood worldwide. ${canLed ? "The camera light is much brighter than the screen; your browser will ask to use the camera, and nothing is recorded. If it doesn't come on, use the torch in your phone's quick settings." : "Your phone's own torch is brighter: use it too if you can."}</p></div>`);
  let timer = null, lock = null, track = null;
  const ov = document.createElement("div"); ov.className = "beam";
  ov.innerHTML = `<div class="morse" hidden>${[0, 0, 0, 1, 1, 1, 0, 0, 0].map((l, i) => `<i class="${l ? "dah" : "dit"}${i === 3 || i === 6 ? " gap" : ""}"></i>`).join("")}</div><button type="button">Tap anywhere to stop</button>`;
  const led = async on => { if (!st.led || !canLed) return;
    try { if (on && !track) { const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment" } }); track = s.getVideoTracks()[0];
        if (!(track.getCapabilities && track.getCapabilities().torch)) { track.stop(); track = null; st.led = false; store.set("torch", st); $("#led") && $("#led").setAttribute("aria-checked", "false"); toast("This browser can't switch the camera light"); return; } }
      if (track) await track.applyConstraints({ advanced: [{ torch: !!on }] }); } catch (e) { if (on) toast("Couldn't use the camera light"); }
  };
  const stop = () => { clearTimeout(timer); ov.remove(); if (track) { try { track.stop(); } catch (e) {} track = null; } lock && lock.release && lock.release(); lock = null; };
  const show = on => { ov.classList.toggle("on", on); led(on); };
  ov.addEventListener("click", stop); setCleanup(stop);
  const open = async sos => { ov.className = `beam ${st.col}`; ov.querySelector(".morse").hidden = !sos; document.body.appendChild(ov); lock = await wakeLock(); };
  onSeg("tcol", v => { st.col = v; store.set("torch", st); });
  if ($("#led")) $("#led").onclick = e => { st.led = !st.led; store.set("torch", st); e.currentTarget.setAttribute("aria-checked", String(st.led)); };
  $("#steady").onclick = async () => { await open(false); show(true); };
  $("#sos").onclick = async () => {
    await open(true); const u = 250, marks = [...ov.querySelectorAll(".morse i")];
    // each entry: [on?, ms, which mark is lit]
    const seq = []; [1, 1, 1, 3, 3, 3, 1, 1, 1].forEach((len, k) => { seq.push([1, len * u, k]); seq.push([0, k === 8 ? 7 * u : k === 2 || k === 5 ? 3 * u : u, -1]); });
    let i = 0; const step = () => { const [on, d, k] = seq[i++ % seq.length]; show(!!on); marks.forEach((m, j) => m.classList.toggle("lit", j === k)); timer = setTimeout(step, d); }; step();
  };
});
};
