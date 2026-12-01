/* Ready at Home – the hands-on tools: water calculator, whistle, compass, breathing, movement, calm practices,
   emergency numbers, location and light. Plain JS, no build step, no network. app.js calls window.RAH_EXT(api) once.
   The canvas instruments began as the "Motion & UX Lab" prototypes; here they are wired to real state, saved on the
   device, paused when off screen, and given sound from the Auralis engine (bells and generative ambience, all synthesised). */
window.RAH_EXT = api => {
"use strict";
const { route, setPage, store, $, ico, esc, tile, toast, wakeLock, render, setCleanup, numbers, mainLine, edLabel } = api;
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const motion = () => reduced() ? .25 : 1;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const ease = u => .5 - .5 * Math.cos(Math.PI * clamp(u, 0, 1));
const TAU = Math.PI * 2;
const hash1 = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123; return s - Math.floor(s); };
const mmss = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

/* ---------- colour for the canvas stages (always a dark "glass", whatever the page theme) ---------- */
const PAL = { sage: [107, 191, 150], seafoam: [148, 222, 189], sageDeep: [43, 61, 56], terra: [224, 120, 86], coral: [242, 121, 116], amber: [224, 170, 92],
  bone: [243, 245, 247], muted: [154, 165, 177], water: [96, 174, 222], waterDeep: [34, 72, 104] };
const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${clamp(a, 0, 1).toFixed(3)})`;
const mix = (a, b, u) => { u = clamp(u, 0, 1); return [0, 1, 2].map(i => Math.round(lerp(a[i], b[i], u))); };
const css = c => `rgb(${c[0]},${c[1]},${c[2]})`;

/* ---------- cues: vibration and bells. Remembered on this device. ---------- */
const cue = Object.assign({ vib: true, bell: true, beep: true, amb: "off" }, store.get("cue", {}));
const canVib = "vibrate" in navigator;
const buzz = p => { if (cue.vib && canVib) try { navigator.vibrate(p); } catch (e) {} };
const tap = () => { if (canVib) try { navigator.vibrate(8); } catch (e) {} };
let AC = null;
const audio = () => { try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === "suspended") AC.resume(); } catch (e) {} return AC; };

/* ---------- sound engine, ported from Auralis: struck bells through a reverb, and generative ambience ---------- */
const snd = (() => {
  let ctx = null, voiceBus, ambBus, layer = null, kind = "off"; const noise = {};
  const impulse = (dur, decay) => { const len = Math.floor(ctx.sampleRate * dur), buf = ctx.createBuffer(2, len, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = buf.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, decay); } return buf; };
  const ensure = () => { try {
      if (!ctx) { ctx = new (window.AudioContext || window.webkitAudioContext)();
        voiceBus = ctx.createGain(); ambBus = ctx.createGain(); ambBus.gain.value = .7;
        const dry = ctx.createGain(), wet = ctx.createGain(), conv = ctx.createConvolver(), comp = ctx.createDynamicsCompressor(), master = ctx.createGain();
        dry.gain.value = .85; wet.gain.value = .45; conv.buffer = impulse(4.2, 2.6); master.gain.value = .8;
        comp.threshold.value = -18; comp.ratio.value = 3.2; comp.attack.value = .006; comp.release.value = .28;
        voiceBus.connect(dry); voiceBus.connect(conv); ambBus.connect(dry); ambBus.connect(conv); conv.connect(wet); dry.connect(comp); wet.connect(comp); comp.connect(master); master.connect(ctx.destination); }
      if (ctx.state === "suspended") ctx.resume(); return true; } catch (e) { return false; } };
  const BELLS = {
    bowl: { partials: [[1, 1, 1], [2.76, .55, .78], [5.4, .34, .52], [8.93, .2, .38], [13.3, .11, .28]], detune: .9, noiseAmt: .34, attack: .01, decay: 6.2, bright: 5200, q: .9 },
    crystal: { partials: [[1, 1, 1], [2, .42, .92], [3, .16, .72], [4, .08, .55]], detune: .55, noiseAmt: .06, attack: .06, decay: 9.5, bright: 9000, q: .7 },
    temple: { partials: [[1, 1, 1], [1.5, .5, .7], [2, .7, .58], [2.4, .4, .46], [3, .24, .34], [4.5, .14, .24]], detune: 1.1, noiseAmt: .5, attack: .003, decay: 3.4, bright: 7800, q: 1.1 },
    chime: { partials: [[1, 1, .6], [2.4, .6, .42], [4.2, .34, .3], [6.5, .2, .2]], detune: 2.1, noiseAmt: .6, attack: .002, decay: 2.4, bright: 12000, q: 1.3 } };
  function bell(freq, type = "bowl", peak = .5) {
    if (!ensure()) return; const cfg = BELLS[type], t0 = ctx.currentTime;
    const lp = ctx.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = cfg.bright; lp.Q.value = cfg.q;
    const vg = ctx.createGain(); vg.gain.setValueAtTime(.0001, t0); vg.gain.linearRampToValueAtTime(Math.max(peak, .001), t0 + cfg.attack); vg.connect(lp); lp.connect(voiceBus);
    cfg.partials.forEach(([ratio, amp, ds], idx) => [-1, 1].forEach(sign => {
      const o = ctx.createOscillator(), g = ctx.createGain(), pan = ctx.createStereoPanner ? ctx.createStereoPanner() : null;
      o.frequency.value = freq * ratio + cfg.detune * .6 * sign * (.5 + idx * .16);
      g.gain.setValueAtTime(.0001, t0); g.gain.linearRampToValueAtTime(Math.max(amp / 2 * peak, .0001), t0 + cfg.attack + idx * .002);
      const dt = cfg.decay * ds; g.gain.setTargetAtTime(.0001, t0 + cfg.attack, dt / 4.2);
      if (pan) { pan.pan.value = clamp(sign * Math.min(.55, .12 + idx * .09), -1, 1); o.connect(g); g.connect(pan); pan.connect(vg); } else { o.connect(g); g.connect(vg); }
      o.start(t0); o.stop(t0 + cfg.attack + dt * 1.6 + .4); }));
    if (cfg.noiseAmt > 0) { const len = Math.floor(ctx.sampleRate * .18), buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0);
      for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.5);
      const s = ctx.createBufferSource(), bp = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = buf; bp.type = "bandpass"; bp.frequency.value = Math.min(freq * 2.2, 9000); bp.Q.value = .7; g.gain.value = cfg.noiseAmt * peak;
      s.connect(bp); bp.connect(g); g.connect(voiceBus); s.start(t0); s.stop(t0 + .2); }
    vg.gain.setTargetAtTime(.0001, t0 + cfg.attack, cfg.decay / 3.4);
    setTimeout(() => { try { lp.disconnect(); } catch (e) {} }, (cfg.attack + cfg.decay * 2.2) * 1000 + 800);
  }
  const noiseBuf = k => { if (noise[k]) return noise[k]; const rate = ctx.sampleRate, len = rate * 6, buf = ctx.createBuffer(2, len, rate);
    for (let ch = 0; ch < 2; ch++) { const d = buf.getChannelData(ch);
      if (k === "pink") { let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0; for (let i = 0; i < len; i++) { const w = Math.random() * 2 - 1;
          b0 = .99886 * b0 + w * .0555179; b1 = .99332 * b1 + w * .0750759; b2 = .969 * b2 + w * .153852; b3 = .8665 * b3 + w * .3104856; b4 = .55 * b4 + w * .5329522; b5 = -.7616 * b5 - w * .016898;
          d[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * .5362) * .11; b6 = w * .115926; } }
      else { let last = 0; for (let i = 0; i < len; i++) { last = (last + .02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.2; } }
      const f = Math.floor(rate * .08); for (let i = 0; i < f; i++) { const u = i / f; d[i] = d[i] * u + d[len - f + i] * (1 - u); } }
    return (noise[k] = buf); };
  const fadeStop = (src, g) => { const t0 = ctx.currentTime; g.gain.cancelScheduledValues(t0); g.gain.setValueAtTime(g.gain.value, t0); g.gain.linearRampToValueAtTime(.0001, t0 + .6); setTimeout(() => { try { src.stop(); } catch (e) {} }, 700); };
  const loopNoise = k => { const s = ctx.createBufferSource(); s.buffer = noiseBuf(k); s.loop = true; return s; };
  const grains = (lg, every, make) => { const c = { stopped: false, timer: null }; const tick = () => { if (c.stopped) return; make(); c.timer = setTimeout(tick, every()); }; tick(); return c; };
  const LAYERS = {
    rain() { const lg = ctx.createGain(); lg.gain.value = .0001; const src = loopNoise("pink"), hp = ctx.createBiquadFilter(), wash = ctx.createGain(); hp.type = "highpass"; hp.frequency.value = 850; wash.gain.value = .55;
      src.connect(hp); hp.connect(wash); wash.connect(lg); lg.connect(ambBus); src.start();
      const c = grains(lg, () => 18 + Math.random() * 70, () => { const t0 = ctx.currentTime, len = Math.floor(ctx.sampleRate * .05), buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0);
        for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 4);
        const s = ctx.createBufferSource(), bp = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = buf; bp.type = "bandpass"; bp.frequency.value = 4100 + (Math.random() * 2 - 1) * 1400; bp.Q.value = 3; g.gain.value = .09 + Math.random() * .1;
        s.connect(bp); bp.connect(g); g.connect(lg); s.start(t0); s.stop(t0 + .06); });
      return { g: lg, stop() { c.stopped = true; clearTimeout(c.timer); fadeStop(src, lg); } }; },
    ocean() { const lg = ctx.createGain(); lg.gain.value = .0001; const src = loopNoise("brown"), lp = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), lf = ctx.createGain(), la = ctx.createGain();
      lp.type = "lowpass"; lp.frequency.value = 650; lp.Q.value = .6; lfo.frequency.value = .09; lf.gain.value = 220; la.gain.value = .11;
      lfo.connect(lf); lf.connect(lp.frequency); lfo.connect(la); la.connect(lg.gain); src.connect(lp); lp.connect(lg); lg.connect(ambBus); src.start(); lfo.start();
      return { g: lg, stop() { fadeStop(src, lg); try { lfo.stop(ctx.currentTime + .7); } catch (e) {} } }; },
    wind() { const lg = ctx.createGain(); lg.gain.value = .0001; const src = loopNoise("pink"), bp = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), lf = ctx.createGain();
      bp.type = "bandpass"; bp.frequency.value = 650; bp.Q.value = .8; lfo.frequency.value = .045; lf.gain.value = 350; lfo.connect(lf); lf.connect(bp.frequency);
      src.connect(bp); bp.connect(lg); lg.connect(ambBus); src.start(); lfo.start();
      return { g: lg, stop() { fadeStop(src, lg); try { lfo.stop(ctx.currentTime + .7); } catch (e) {} } }; },
    fire() { const lg = ctx.createGain(); lg.gain.value = .0001; const src = loopNoise("brown"), lp = ctx.createBiquadFilter(), rum = ctx.createGain(); lp.type = "lowpass"; lp.frequency.value = 380; rum.gain.value = .45;
      src.connect(lp); lp.connect(rum); rum.connect(lg); lg.connect(ambBus); src.start();
      const c = grains(lg, () => 90 + Math.random() * 420, () => { const t0 = ctx.currentTime, len = Math.floor(ctx.sampleRate * .035), buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0);
        for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 2.5);
        const s = ctx.createBufferSource(), hp = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = buf; hp.type = "highpass"; hp.frequency.value = 2050 + Math.random() * 1400; g.gain.value = .12 + Math.random() * .28;
        s.connect(hp); hp.connect(g); g.connect(lg); s.start(t0); s.stop(t0 + .05); });
      return { g: lg, stop() { c.stopped = true; clearTimeout(c.timer); fadeStop(src, lg); } }; },
    forest() { const lg = ctx.createGain(); lg.gain.value = .0001; const src = loopNoise("pink"), bp = ctx.createBiquadFilter(), wash = ctx.createGain(); bp.type = "bandpass"; bp.frequency.value = 3000; bp.Q.value = .5; wash.gain.value = .3;
      src.connect(bp); bp.connect(wash); wash.connect(lg); lg.connect(ambBus); src.start();
      const c = grains(lg, () => 900 + Math.random() * 3200, () => { const notes = 1 + Math.floor(Math.random() * 3);
        for (let n = 0; n < notes; n++) setTimeout(() => { if (c.stopped) return; const t0 = ctx.currentTime, base = 3100 + Math.random() * 1000, o = ctx.createOscillator(), g = ctx.createGain();
          o.frequency.setValueAtTime(base, t0); o.frequency.linearRampToValueAtTime(base * (1.15 + Math.random() * .3), t0 + .06); o.frequency.linearRampToValueAtTime(base * .9, t0 + .16);
          g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(.35 + Math.random() * .35, t0 + .008); g.gain.exponentialRampToValueAtTime(.0005, t0 + .19);
          o.connect(g); g.connect(lg); o.start(t0); o.stop(t0 + .22); }, n * 90); });
      return { g: lg, stop() { c.stopped = true; clearTimeout(c.timer); fadeStop(src, lg); } }; } };
  function amb(k) { if (k === kind) return; if (layer) { layer.stop(); layer = null; } kind = "off";
    if (k && k !== "off" && LAYERS[k] && ensure()) { layer = LAYERS[k](); layer.g.gain.setTargetAtTime(.5, ctx.currentTime, .6); kind = k; } }
  return { bell, amb, ensure };
})();
const ring = (f, type, peak) => { if (cue.bell) snd.bell(f, type, peak); };

/* ---------- small controls ---------- */
const seg = (id, opts, val, label) => `<div class="seg" id="${id}" role="radiogroup" aria-label="${esc(label)}">${opts.map(([v, t, sub]) =>
  `<button type="button" role="radio" aria-checked="${String(v) === String(val)}" data-v="${v}"><b>${t}</b>${sub ? `<small>${sub}</small>` : ""}</button>`).join("")}</div>`;
function onSeg(id, fn) { const el = $("#" + id); el.addEventListener("click", e => { const b = e.target.closest("[data-v]"); if (!b) return; segSet(id, b.dataset.v); tap(); fn(b.dataset.v); }); }
const segSet = (id, v) => $$("[data-v]", $("#" + id)).forEach(x => x.setAttribute("aria-checked", String(x.dataset.v === String(v))));
const sw = (key, label) => `<button type="button" class="sw" role="switch" aria-checked="${!!cue[key]}" data-cue="${key}"><i></i><span>${label}</span></button>`;
const cueRow = keys => { const k = keys.filter(x => x !== "vib" || canVib); return k.length ? `<div class="cues">${k.map(x => sw(x, { vib: "Vibrate", bell: "Bells", beep: "Bells" }[x])).join("")}</div>` : ""; };
const AMB = [["off", "Off"], ["rain", "Rain"], ["ocean", "Ocean"], ["wind", "Wind"], ["fire", "Fire"], ["forest", "Forest"]];
const ambRow = () => `<div class="ambrow"><span>Background sound</span><div class="chips2" id="amb">${AMB.map(([k, t]) => `<button type="button" class="chip2${cue.amb === k ? " on" : ""}" data-amb="${k}">${t}</button>`).join("")}</div></div>`;
function wireCues(root = document) {
  $$("[data-cue]", root).forEach(b => b.onclick = () => { const k = b.dataset.cue; cue[k] = !cue[k]; store.set("cue", cue); b.setAttribute("aria-checked", String(cue[k])); if (cue[k]) { if (k === "vib") buzz(30); else snd.bell(264, "bowl", .45); } });
  const a = $("#amb", root); if (a) a.onclick = e => { const b = e.target.closest("[data-amb]"); if (!b) return; cue.amb = b.dataset.amb; store.set("cue", cue); $$("[data-amb]", a).forEach(x => x.classList.toggle("on", x === b)); snd.amb(cue.amb); };
}
const ambStart = () => snd.amb(cue.amb), ambStop = () => snd.amb("off");
/* one animation loop per page; stops itself when the page changes */
function loop(fn) { let id = 0, on = true, last = performance.now();
  const step = now => { if (!on) return; const dt = Math.min(.25, (now - last) / 1000); last = now; fn(dt, now); id = requestAnimationFrame(step); };
  id = requestAnimationFrame(step); return () => { on = false; cancelAnimationFrame(id); }; }
/* a canvas stage: keeps the bitmap sharp, clears each frame, hands draw() CSS-pixel sizes and running time */
function stage(canvas, draw) { const ctx = canvas.getContext("2d"); let t = 0;
  let stop = () => {}; return (stop = loop(dt => { if (!canvas.isConnected) return stop(); const r = canvas.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return; const dpr = Math.min(devicePixelRatio || 1, 2.5), W = Math.round(r.width * dpr), H = Math.round(r.height * dpr);
    if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; }
    t += dt; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, r.width, r.height); ctx.save(); draw(ctx, r.width, r.height, t, dt); ctx.restore(); })); }
const rr = (ctx, x, y, w, h, r) => { ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(x, y, w, h, r); else ctx.rect(x, y, w, h); };
const glass = (id, h, inner = "", cls = "") => `<div class="glass ${cls}" style="height:${h}px"><canvas id="${id}"></canvas>${inner}</div>`;
const backLink = (href, t) => `<p class="small"><a href="${href}">‹ ${t}</a></p>`;

/* =====================================================================================================
   WATER CALCULATOR – a reservoir that fills as the household's needs change. Every rate is the handbook's.
   ===================================================================================================== */
const VESSELS = { 2: "2-litre bottles", 5: "5-litre bottles", 10: "10-litre containers", 20: "20-litre drums" };
/* Volume 16 §2 "A daily water budget", litres per person a day [low, high]; drinking is Volume 3's 3 litres. */
const USES = [["cook", "Cooking", [3, 6], "treat it like drinking water"], ["wash", "Washing yourself", [2, 6], "rain or well water, warmed"], ["dish", "Dishes and laundry", [3, 5], "rain water; reuse the rinse water"]];
const FLUSH = [5, 8];
const person = '<svg viewBox="0 0 24 34" aria-hidden="true"><circle cx="12" cy="7" r="5.5"/><path d="M2.5 34v-9a9.5 9.5 0 0119 0v9z"/></svg>';
route(/^tools\/water$/, async () => {
  const s = Object.assign({ p: 2, d: 3, c: 20, cook: false, wash: false, dish: false, fl: 0 }, store.get("water", {}));
  s.p = clamp(+s.p || 2, 1, 12); s.d = clamp(+s.d || 3, 1, 30); if (!VESSELS[s.c]) s.c = 20; s.fl = clamp(+s.fl || 0, 0, 8);
  setPage("Water calculator", `<div class="ins water">
   ${glass("wcv", 250, `<div class="hud tl"><b id="wl">0</b> litres to drink</div><div class="hud tr" id="wx" hidden></div><div class="hud bl br" id="ws"></div>`)}
   <section class="ctl box">
    <div class="ctl-h"><h3>People in the house</h3><output id="wpn"></output></div>
    <div class="people" id="wp"></div>
    <div class="chips2" id="wpq">${[[1, "Just me"], [2, "Couple"], [4, "Family of 4"], [6, "Six of us"]].map(([n, t]) => `<button type="button" class="chip2" data-n="${n}">${t}</button>`).join("")}</div>
   </section>
   <section class="ctl box">
    <div class="ctl-h"><h3>Days to cover</h3><output id="wdn"></output></div>
    <div class="steprow"><button type="button" class="step" data-dd="-1" aria-label="One day fewer">−</button><div class="slidewrap"><input class="slide" id="wd" type="range" min="1" max="30" step="1" value="${s.d}" aria-label="Days to cover"><div class="ticks"><span>1</span><span>7</span><span>14</span><span>21</span><span>30</span></div></div><button type="button" class="step" data-dd="1" aria-label="One day more">+</button></div>
    <div class="chips2" id="wdq">${[[3, "3 days"], [7, "1 week"], [14, "2 weeks"], [30, "1 month"]].map(([n, t]) => `<button type="button" class="chip2" data-n="${n}">${t}</button>`).join("")}</div>
   </section>
   <section class="ctl box">
    <div class="ctl-h"><h3>Other water you'll want</h3><output id="won"></output></div>
    <p class="hint">These don't need to be drinking water. Rain, well or reused water does for most of it.</p>
    ${USES.map(([k, t, [a, b], src]) => `<button type="button" class="sw wide" role="switch" aria-checked="${!!s[k]}" data-use="${k}"><i></i><span>${t}<small>${a}–${b} litres a person a day · ${src}</small></span></button>`).join("")}
    <div class="flushrow"><span>Toilet flushes<small>${FLUSH[0]}–${FLUSH[1]} litres each, per person a day · grey or rain water</small></span><div class="mini"><button type="button" class="step" data-fl="-1" aria-label="Fewer flushes">−</button><output id="wfl">0</output><button type="button" class="step" data-fl="1" aria-label="More flushes">+</button></div></div>
   </section>
   <section class="ctl box"><div class="ctl-h"><h3>Drinking water stored in</h3></div>${seg("wc", [[2, "2 L"], [5, "5 L"], [10, "10 L"], [20, "20 L"]], s.c, "Container size")}</section>
   <p class="small">Drinking and food water is the handbook's <b>3 litres per person per day</b> (Volume 3). The other figures are the daily water budget in <a href="#/read/16/2-water-for-months">Volume 16</a>, from the Sphere humanitarian standards; flushing only works if the drains do. Store tap water in clean food-grade containers and replace it every six months. On a well? Store more: the pump stops when the power does. <a href="#/plan/water">Log what you have stored</a></p></div>`);
  let drink = 0, lo = 0, hi = 0, fillD = .05, fillO = 0, shown = 0;
  const people = () => { const n = Math.max(8, s.p);
    $("#wp").innerHTML = `<button type="button" class="step" data-d="-1" aria-label="One fewer">−</button><div class="figs">${[...Array(n)].map((_, i) =>
      `<button type="button" class="fig${i < s.p ? " on" : ""}" data-n="${i + 1}" aria-label="${i + 1} ${i ? "people" : "person"}">${person}</button>`).join("")}</div><button type="button" class="step" data-d="1" aria-label="One more">+</button>`; };
  const calc = () => { store.set("water", s); drink = s.p * s.d * 3; lo = hi = 0;
    USES.forEach(([k, , [a, b]]) => { if (s[k]) { lo += a; hi += b; } }); lo = (lo + s.fl * FLUSH[0]) * s.p * s.d; hi = (hi + s.fl * FLUSH[1]) * s.p * s.d;
    const n = Math.ceil(drink / s.c);
    $("#wpn").textContent = s.p; $("#wdn").textContent = s.d === 1 ? "1 day" : `${s.d} days`; $("#wd").value = s.d; $("#wfl").textContent = s.fl;
    $$("#wpq [data-n]").forEach(b => b.classList.toggle("on", +b.dataset.n === s.p)); $$("#wdq [data-n]").forEach(b => b.classList.toggle("on", +b.dataset.n === s.d));
    $("#ws").innerHTML = `<b>${n}</b> × ${VESSELS[s.c].replace(/s$/, n === 1 ? "" : "s")} for drinking`;
    $("#wx").hidden = !hi; $("#wx").innerHTML = `+ <b>${lo}–${hi}</b> litres for the rest`; $("#won").textContent = hi ? `${lo}–${hi} litres` : "None added"; };
  $("#wp").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; s.p = b.dataset.n ? +b.dataset.n : clamp(s.p + +b.dataset.d, 1, 12); tap(); people(); calc(); });
  $("#wpq").onclick = e => { const b = e.target.closest("[data-n]"); if (b) { s.p = +b.dataset.n; tap(); people(); calc(); } };
  $("#wdq").onclick = e => { const b = e.target.closest("[data-n]"); if (b) { s.d = +b.dataset.n; tap(); calc(); } };
  $("#wd").addEventListener("input", e => { s.d = +e.target.value; calc(); });
  $$("[data-dd]").forEach(b => b.onclick = () => { s.d = clamp(s.d + +b.dataset.dd, 1, 30); tap(); calc(); });
  $$("[data-use]").forEach(b => b.onclick = () => { s[b.dataset.use] = !s[b.dataset.use]; b.setAttribute("aria-checked", String(s[b.dataset.use])); tap(); calc(); });
  $$("[data-fl]").forEach(b => b.onclick = () => { s.fl = clamp(s.fl + +b.dataset.fl, 0, 8); tap(); calc(); });
  onSeg("wc", v => { s.c = +v; calc(); });
  const stop = stage($("#wcv"), (ctx, w, h, t, dt) => {
    const m = motion(), total = drink + hi, k = 1 - Math.exp(-dt * 5);
    const full = clamp(.1 + .82 * total / (total + 260), .1, .92);          // the tank never quite fills: more need, higher level
    const dShare = hi ? clamp(drink / total, .22, 1) : 1; fillD += (full * dShare - fillD) * k; fillO += (full * (1 - dShare) - fillO) * k;
    shown += (drink - shown) * k; const el = $("#wl"); if (el) el.textContent = Math.round(shown);
    const tw = Math.min(w * .5, 210), th = h - 86, tx = w * .07, ty = 44;
    ctx.save(); rr(ctx, tx, ty, tw, th, 14); ctx.fillStyle = "#10151a"; ctx.fill(); ctx.clip();
    const wave = (level, amp, sp, ph) => { const y0 = ty + th * (1 - level); ctx.beginPath(); ctx.moveTo(tx, ty + th);
      for (let i = 0; i <= 40; i++) { const u = i / 40; ctx.lineTo(tx + u * tw, y0 + Math.sin(u * 6 + t * sp + ph) * amp * m); } ctx.lineTo(tx + tw, ty + th); ctx.closePath(); return y0; };
    if (fillO > .004) { wave(fillD + fillO, 3, 2.1, 1.4); const g = ctx.createLinearGradient(0, ty, 0, ty + th); g.addColorStop(0, rgba(PAL.sage, .5)); g.addColorStop(1, rgba(PAL.sageDeep, .9)); ctx.fillStyle = g; ctx.fill(); }
    wave(fillD, 4.5, 1.7, 0); ctx.fillStyle = rgba(PAL.waterDeep, .75); ctx.fill();
    const yD = wave(fillD, 3.5, 2.5, .6); const g2 = ctx.createLinearGradient(0, yD, 0, ty + th); g2.addColorStop(0, rgba(PAL.water, .85)); g2.addColorStop(1, rgba(PAL.waterDeep, .95)); ctx.fillStyle = g2; ctx.fill();
    ctx.beginPath(); for (let i = 0; i <= 40; i++) { const u = i / 40, y = yD + Math.sin(u * 6 + t * 2.5 + .6) * 3.5 * m; i ? ctx.lineTo(tx + u * tw, y) : ctx.moveTo(tx + u * tw, y); } ctx.strokeStyle = rgba(PAL.bone, .55); ctx.lineWidth = 1.4; ctx.stroke();
    for (let b = 0; b < 7; b++) { const bx = tx + (.12 + hash1(b + 2.3) * .76) * tw, cyc = (t * (.22 + hash1(b) * .2) + hash1(b * 3)) % 1, by = lerp(ty + th - 5, yD + 6, cyc);
      if (by > yD + 5) { ctx.beginPath(); ctx.arc(bx, by, 1.4 + hash1(b * 7) * 1.4, 0, TAU); ctx.fillStyle = rgba(PAL.bone, (1 - cyc) * .35); ctx.fill(); } }
    ctx.font = "700 10px system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
    if (fillO > .08) { ctx.fillStyle = rgba(PAL.bone, .85); ctx.fillText("Cooking, washing, flushing", tx + 10, ty + th * (1 - fillD - fillO / 2)); }
    if (fillD > .07) { ctx.fillStyle = rgba(PAL.bone, .95); ctx.fillText("Drinking", tx + 10, ty + th * (1 - fillD / 2)); }
    ctx.restore();
    rr(ctx, tx, ty, tw, th, 14); ctx.strokeStyle = rgba(PAL.water, .6); ctx.lineWidth = 1.5; ctx.stroke();
    for (let i = 1; i < 4; i++) { const y = ty + th * i / 4; ctx.beginPath(); ctx.moveTo(tx + tw - 10, y); ctx.lineTo(tx + tw, y); ctx.strokeStyle = rgba(PAL.muted, .4); ctx.lineWidth = 1; ctx.stroke(); }
    // the drinking water as containers
    const n = Math.ceil(drink / s.c), px = tx + tw + 20, cols = 4, cw = Math.min(26, (w - px - 12 - (cols - 1) * 7) / cols), chh = cw * 1.3, maxRows = Math.max(1, Math.floor((th + 4) / (chh + 9))), cap = cols * maxRows, show = Math.min(n, cap);
    for (let c = 0; c < show; c++) { const col = c % cols, row = Math.floor(c / cols), x = px + col * (cw + 7), y = ty + 4 + row * (chh + 9), last = c === n - 1 ? ((drink % s.c) / s.c || 1) : 1, more = c === cap - 1 && n > cap;
      ctx.fillStyle = rgba(PAL.water, .9); ctx.fillRect(x + cw * .3, y - 3, cw * .4, 4);
      rr(ctx, x, y, cw, chh, 5); ctx.fillStyle = "#10151a"; ctx.fill();
      if (!more) { ctx.save(); rr(ctx, x, y, cw, chh, 5); ctx.clip(); ctx.fillStyle = rgba(PAL.water, .8); ctx.fillRect(x, y + chh * (1 - last), cw, chh); ctx.restore(); }
      rr(ctx, x, y, cw, chh, 5); ctx.strokeStyle = rgba(PAL.water, .85); ctx.lineWidth = 1.2; ctx.stroke();
      if (more) { ctx.fillStyle = css(PAL.bone); ctx.font = "700 10px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText("+" + (n - cap + 1), x + cw / 2, y + chh / 2); } }
  });
  setCleanup(stop); people(); calc();
});

/* =====================================================================================================
   WHISTLE – shockwaves from a resonating core; six beacon segments count the distress blasts
   ===================================================================================================== */
route(/^tools\/whistle$/, async () => {
  const W = { mode: "hold", sounding: false, lit: 0, silent: false, running: false };
  setPage("Whistle", `<div class="ins whistle">
   ${glass("whc", 270, `<div class="hud tl" id="wstat">Standby</div><div class="hud bl br" id="wst">Six blasts, then a minute's pause. Three blasts is the reply.</div>`, "press")}
   <section class="ctl">${seg("wmode", [["hold", "Hold to sound"], ["distress", "Distress", "6 blasts"], ["reply", "Reply", "3 blasts"]], "hold", "Whistle mode")}
    <div class="btns" style="margin-top:10px"><button type="button" id="pad">Press and hold</button><button type="button" class="ghost" id="wstop" hidden>Stop</button></div>
    <div class="cues"><button type="button" class="sw" role="switch" aria-checked="false" id="wsil"><i></i><span>Silent, show the pattern only</span></button></div></section>
   <p class="small">Turn the volume right up first. A real whistle carries further and never runs out of battery: keep one in every grab bag.</p></div>`);
  let osc = null, timer = null, tick = null; const cv = $("#whc"), pad = $("#pad");
  const on = () => { W.sounding = true; if (W.silent) return; const c = audio(); if (!c || osc) return; const g = c.createGain(), o1 = c.createOscillator(), o2 = c.createOscillator(); o1.type = "square"; o1.frequency.value = 3150; o2.frequency.value = 3080; g.gain.value = .85; o1.connect(g); o2.connect(g); g.connect(c.destination); o1.start(); o2.start(); osc = [o1, o2]; };
  const off = () => { W.sounding = false; if (osc) { osc.forEach(o => { try { o.stop(); } catch (e) {} }); osc = null; } };
  const idle = () => { clearTimeout(timer); clearInterval(tick); off(); W.running = false; W.lit = 0; const p = $("#pad"); if (!p) return; $("#wstop").hidden = true; p.hidden = false;
    p.textContent = W.mode === "hold" ? "Press and hold" : W.mode === "distress" ? "Start distress signal" : "Sound the reply"; $("#wstat").textContent = "Standby"; $("#wst").textContent = "Six blasts, then a minute's pause. Three blasts is the reply."; };
  setCleanup(() => { idle(); stopStage(); });
  const run = n => { W.running = true; pad.hidden = true; $("#wstop").hidden = false;
    const round = () => { let i = 0; W.lit = 0; $("#wst").textContent = n === 6 ? "Six blasts…" : "Three blasts…";
      const blast = () => { if (i >= n) { if (n === 3) return idle(); let left = 60; $("#wstat").textContent = "Listening"; $("#wst").textContent = `Listen for a reply. Next signal in ${left} s`;
          tick = setInterval(() => { left--; if (left <= 0) { clearInterval(tick); round(); } else $("#wst").textContent = `Listen for a reply. Next signal in ${left} s`; }, 1000); return; }
        on(); W.lit = i + 1; $("#wstat").textContent = `Blast ${i + 1} of ${n}`; timer = setTimeout(() => { off(); i++; timer = setTimeout(blast, n === 6 ? 1500 : 1000); }, 1000); };
      blast(); };
    round(); };
  const down = e => { if (W.mode !== "hold" || W.running) return; e.preventDefault(); try { e.currentTarget.setPointerCapture(e.pointerId); } catch (x) {} W.lit = 6; on(); $("#wstat").textContent = "Sounding"; };
  const up = () => { if (W.mode === "hold" && !W.running) { off(); W.lit = 0; $("#wstat").textContent = "Standby"; } };
  [pad, cv].forEach(el => { el.addEventListener("pointerdown", down); ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => el.addEventListener(ev, up)); el.addEventListener("contextmenu", e => e.preventDefault()); });
  pad.addEventListener("click", () => { if (W.mode !== "hold" && !W.running) run(W.mode === "distress" ? 6 : 3); });
  pad.addEventListener("keydown", e => { if (W.mode === "hold" && (e.key === " " || e.key === "Enter") && !e.repeat) { e.preventDefault(); W.lit = 6; on(); } }); pad.addEventListener("keyup", up);
  $("#wstop").onclick = idle; onSeg("wmode", v => { W.mode = v; idle(); });
  $("#wsil").onclick = e => { W.silent = !W.silent; e.currentTarget.setAttribute("aria-checked", String(W.silent)); if (W.silent && osc) { osc.forEach(o => { try { o.stop(); } catch (x) {} }); osc = null; } };
  const stopStage = stage(cv, (ctx, w, h, t) => {
    const cx = w / 2, cy = h / 2, maxR = Math.min(w, h) * .43, coreR = maxR * .3, s = W.sounding, m = motion();
    for (let i = 0; i < 5; i++) { const u = (t * (s ? 1.4 : .25 * m) + i / 5) % 1; ctx.beginPath(); ctx.arc(cx, cy, lerp(coreR, maxR * 1.12, u), 0, TAU);
      ctx.strokeStyle = rgba(s ? PAL.terra : PAL.sage, (1 - u) * (s ? .6 : .16)); ctx.lineWidth = s ? 2.2 : 1.1; ctx.stroke(); }
    for (let k = 0; k < 6; k++) { const a = -Math.PI / 2 + k / 6 * TAU - .35; ctx.beginPath(); ctx.arc(cx, cy, maxR * .86, a, a + .7);
      ctx.strokeStyle = k < W.lit ? css(PAL.terra) : rgba(PAL.muted, .25); ctx.lineWidth = 5; ctx.lineCap = "round"; ctx.stroke(); }
    const wob = s ? 1 + Math.sin(t * 60) * .03 : 1;
    const g = ctx.createRadialGradient(cx - coreR * .3, cy - coreR * .3, 2, cx, cy, coreR * wob); g.addColorStop(0, s ? rgba(PAL.amber, 1) : rgba(PAL.sage, .5)); g.addColorStop(1, s ? css(PAL.terra) : rgba(PAL.sageDeep, .95));
    ctx.beginPath(); ctx.arc(cx, cy, coreR * wob, 0, TAU); ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = s ? css(PAL.bone) : css(PAL.sage); ctx.lineWidth = 1.6; ctx.stroke();
    ctx.fillStyle = css(PAL.bone); ctx.font = "700 12px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(s ? (W.silent ? "SILENT" : "SOUNDING") : W.mode === "hold" && !W.running ? "HOLD" : "", cx, cy);
  });
  idle();
});

/* =====================================================================================================
   COMPASS – a liquid-damped card under a fixed mark, a level bubble, hold-a-bearing and a calibration guide
   ===================================================================================================== */
route(/^tools\/compass$/, async () => {
  const C = { h: 0, target: null, vel: 0, bearing: null, tilt: [0, 0], bt: [0, 0], calib: -10, practice: false, drag: null };
  setPage("Compass", `<div class="ins compass2">
   <section class="stagehead"><p class="readout" aria-live="off"><b id="hd">–</b><span id="hc"></span></p><p class="sub" id="guide">Tap Start, then hold the phone flat.</p></section>
   ${glass("ccv", 330, `<div class="hud bl" id="cmode">Standby</div><div class="hud br" id="clock">No bearing held</div>`, "square")}
   <section class="ctl btns">
    <button type="button" id="start">${ico("compass")}Start compass</button>
    <button type="button" id="lock" hidden>Hold this bearing</button>
    <button type="button" class="ghost" id="rev" hidden>Turn back</button>
    <button type="button" class="ghost" id="free" hidden>Release</button>
    <button type="button" class="ghost" id="recal" hidden aria-label="Show how to recalibrate">∞</button>
   </section>
   <aside class="callout warn" id="cmsg" hidden></aside>
   <p class="small"><b>Hold this bearing</b> marks the direction you're facing and tells you which way to turn to stay on it. <b>Turn back</b> flips the mark to the opposite direction, for retracing your steps. <b>∞</b> shows the figure-of-eight to trace with the phone if the reading seems wrong.</p>
   <p class="small">Keep the phone flat (bubble in the middle) and away from metal and magnets. This shows magnetic north, which in Ireland is within a few degrees of true north. A real button compass doesn't need a battery.</p></div>`);
  const cv = $("#ccv"); let got = false, onCourse = false, lastTick = -1, sensor = null, timer = null;
  const diff = (a, b) => ((a - b + 540) % 360) - 180, p3 = n => String(Math.round(n) % 360).padStart(3, "0");
  const readout = () => { const h = Math.round((C.h % 360 + 360) % 360) % 360; if (C.target == null) return;
    $("#hd").textContent = p3(h) + "°"; $("#hc").textContent = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"][Math.round(h / 45) % 8];
    const tk = Math.floor(h / 30); if (lastTick >= 0 && tk !== lastTick) tap(); lastTick = tk;
    const tilted = Math.hypot(C.tilt[0], C.tilt[1]) > 15, g = $("#guide");
    if (C.bearing != null) { const d = Math.round(diff(C.bearing, C.h)), ok = Math.abs(d) <= 3;
      g.innerHTML = ok ? `<b class="ok">On course</b> · ${p3(C.bearing)}°` : `Turn <b>${d > 0 ? "right" : "left"} ${Math.abs(d)}°</b> to ${p3(C.bearing)}°`; $("#clock").textContent = `Held ${p3(C.bearing)}°`;
      if (ok && !onCourse) { buzz(40); ring(528, "chime", .3); } onCourse = ok; }
    else { g.textContent = C.practice ? "Practice mode: drag the dial. This is not a real reading." : tilted ? "Hold the phone flat." : "The mark at the top is the way you're facing."; $("#clock").textContent = "No bearing held"; } };
  const show = h => { if (h == null || isNaN(h)) return; C.target = (h + 360) % 360;
    if (!got) { got = true; C.h = C.target; $("#start").hidden = true; $("#lock").hidden = false; $("#recal").hidden = false; clearTimeout(timer); $("#cmsg").hidden = true; $("#cmode").textContent = C.practice ? "Practice" : "Live"; } };
  const stopStage = stage(cv, (ctx, w, h, t, dt) => {
    const m = motion(); C.now = t;
    if (C.target != null) { const d = diff(C.target, C.h); if (reduced()) { C.h = C.target; } else { C.vel += (d * 45 - C.vel * 11) * dt; C.h = ((C.h + C.vel * dt) % 360 + 360) % 360; } }   // needle floating in damping fluid
    const lim = v => clamp(v / 30, -1, 1) * 14, k = 1 - Math.exp(-dt * 9); C.bt[0] += (lim(C.tilt[0]) - C.bt[0]) * k; C.bt[1] += (lim(C.tilt[1]) - C.bt[1]) * k;
    readout();
    const cx = w / 2, cy = h / 2 - 6, r = Math.min(w, h) * .4, hr = -C.h * Math.PI / 180, calib = t - C.calib < 3.8;
    const bg = ctx.createRadialGradient(cx, cy - r * .3, r * .1, cx, cy, r); bg.addColorStop(0, "#1b232a"); bg.addColorStop(1, "#11161a");
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.fillStyle = bg; ctx.fill(); ctx.strokeStyle = calib ? css(PAL.terra) : rgba(PAL.sage, .55); ctx.lineWidth = 2; ctx.stroke();
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(hr);
    for (let i = -2; i <= 2; i++) { ctx.beginPath(); ctx.moveTo(i * 14, -r * .85); ctx.quadraticCurveTo(i * 18 + Math.sin(t + i) * 5 * m, 0, i * 14, r * .85); ctx.strokeStyle = rgba(PAL.sage, .13); ctx.lineWidth = 1; ctx.stroke(); }
    for (let d = 0; d < 360; d += 5) { const a = (d - 90) * Math.PI / 180, big = d % 90 === 0, mid = d % 30 === 0, inner = r - (big ? 14 : mid ? 10 : d % 10 ? 4 : 7);
      ctx.beginPath(); ctx.moveTo(Math.cos(a) * inner, Math.sin(a) * inner); ctx.lineTo(Math.cos(a) * (r - 2), Math.sin(a) * (r - 2));
      ctx.strokeStyle = d === 0 ? css(PAL.coral) : rgba(PAL.bone, big ? .9 : mid ? .6 : .28); ctx.lineWidth = big ? 2.2 : mid ? 1.5 : 1; ctx.stroke(); }
    const label = (txt, d, rad, font, col) => { const a = (d - 90) * Math.PI / 180; ctx.save(); ctx.translate(Math.cos(a) * rad, Math.sin(a) * rad); ctx.rotate(-hr); ctx.fillStyle = col; ctx.font = font; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(txt, 0, 0); ctx.restore(); };
    [["N", 0], ["E", 90], ["S", 180], ["W", 270]].forEach(([l, d]) => label(l, d, r - 30, "800 19px system-ui, sans-serif", d ? css(PAL.bone) : css(PAL.coral)));
    [["NE", 45], ["SE", 135], ["SW", 225], ["NW", 315]].forEach(([l, d]) => label(l, d, r - 28, "700 10px system-ui, sans-serif", rgba(PAL.muted, .9)));
    for (let d = 30; d < 360; d += 30) if (d % 90) label(String(d), d, r - 24, "600 9px system-ui, sans-serif", rgba(PAL.muted, .75));
    if (C.bearing != null) { const a = (C.bearing - 90) * Math.PI / 180; ctx.save(); ctx.rotate(a + Math.PI / 2); ctx.beginPath(); ctx.moveTo(0, -r - 2); ctx.lineTo(8, -r + 13); ctx.lineTo(-8, -r + 13); ctx.closePath(); ctx.fillStyle = css(PAL.sage); ctx.fill(); ctx.restore(); }
    const glow = ctx.createRadialGradient(0, -r * .4, 2, 0, -r * .4, r * .5); glow.addColorStop(0, rgba(PAL.coral, .22)); glow.addColorStop(1, rgba(PAL.coral, 0)); ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(0, -r * .4, r * .5, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, -(r - 46)); ctx.lineTo(9, 0); ctx.lineTo(-9, 0); ctx.closePath(); ctx.fillStyle = css(PAL.coral); ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, -(r - 46)); ctx.lineTo(0, 0); ctx.lineTo(-9, 0); ctx.closePath(); ctx.fillStyle = "rgba(255,255,255,.16)"; ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, r - 50); ctx.lineTo(8, 0); ctx.lineTo(-8, 0); ctx.closePath(); ctx.fillStyle = rgba(PAL.muted, .38); ctx.fill();
    ctx.restore();
    ctx.beginPath(); ctx.moveTo(cx, cy - r - 9); ctx.lineTo(cx + 9, cy - r + 6); ctx.lineTo(cx - 9, cy - r + 6); ctx.closePath(); ctx.fillStyle = css(PAL.bone); ctx.fill();        // lubber mark
    const tilted = Math.hypot(C.tilt[0], C.tilt[1]) > 15;
    ctx.beginPath(); ctx.arc(cx, cy, 20, 0, TAU); ctx.fillStyle = "#11161a"; ctx.fill(); ctx.strokeStyle = rgba(PAL.sage, .5); ctx.lineWidth = 1.3; ctx.stroke();
    ctx.beginPath(); ctx.arc(cx + C.bt[0], cy + C.bt[1], 7.5, 0, TAU); ctx.fillStyle = rgba(tilted ? PAL.terra : PAL.sage, .65); ctx.fill();
    if (calib) { const ce = t - C.calib; ctx.fillStyle = "rgba(10,13,16,.55)"; ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.fill();
      ctx.beginPath(); for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU, px = cx + Math.sin(a) * r * .65, py = cy + Math.sin(a * 2) * r * .25; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); } ctx.closePath(); ctx.strokeStyle = rgba(PAL.terra, .6); ctx.lineWidth = 2.5; ctx.stroke();
      const sa = ce * 2.8; ctx.beginPath(); ctx.arc(cx + Math.sin(sa) * r * .65, cy + Math.sin(sa * 2) * r * .25, 7, 0, TAU); ctx.fillStyle = css(PAL.sage); ctx.fill();
      ctx.fillStyle = css(PAL.bone); ctx.font = "600 12px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.fillText("Move the phone in this shape", cx, cy + r * .5); }
  });
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const help = ios
    ? "On iPhone: tap <b>Start compass</b> and choose <b>Allow</b>. If you said no before, close Safari fully (swipe it away), reopen this page and tap Start again. Check Settings › Privacy &amp; Security › Location Services › System Services › Compass Calibration is on."
    : "On Android: tap the icon to the left of the web address (or ⋮ › Settings › Site settings), open <b>Permissions</b> and set <b>Motion sensors</b> to <b>Allow</b>, then reload this page. In the installed app: long-press the app icon › App info › Permissions.";
  const msg = html => { const el = $("#cmsg"); if (el) { el.innerHTML = html; el.hidden = false; } };
  const handler = e => { if (e.gamma != null && e.beta != null) C.tilt = [e.gamma, e.beta];
    const h = e.webkitCompassHeading != null ? e.webkitCompassHeading : (e.absolute || e.type === "deviceorientationabsolute") && e.alpha != null ? 360 - e.alpha : null;
    if (h != null && !sensor) { C.practice = false; show(h); } };
  const tiltOnly = e => { if (e.gamma != null && e.beta != null) C.tilt = [e.gamma, e.beta]; };
  setCleanup(() => { removeEventListener("deviceorientationabsolute", handler); removeEventListener("deviceorientation", handler); removeEventListener("deviceorientation", tiltOnly);
    if (sensor) try { sensor.stop(); } catch (e) {} clearTimeout(timer); stopStage(); });
  (async () => { try { if (navigator.permissions) { const st = await Promise.all(["magnetometer", "accelerometer", "gyroscope"].map(n => navigator.permissions.query({ name: n }).then(r => r.state).catch(() => "unknown")));
    if (st.includes("denied")) msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); } } catch (e) {} })();
  const useEvents = () => { if ("ondeviceorientationabsolute" in window) addEventListener("deviceorientationabsolute", handler); else addEventListener("deviceorientation", handler); };
  $("#start").onclick = async () => {
    $("#cmsg").hidden = true;
    if (window.DeviceOrientationEvent && typeof DeviceOrientationEvent.requestPermission === "function") {   // iPhone/iPad: Safari only asks from a tap like this
      let r = "denied"; try { r = await DeviceOrientationEvent.requestPermission(); } catch (e) {}
      if (r !== "granted") { msg(`<b>Compass access wasn't allowed.</b> ${help} <button type="button" class="linkish" id="prac">Try the dial without a sensor</button>`); wirePrac(); return; }
      useEvents();
    } else if ("AbsoluteOrientationSensor" in window) {   // Chrome/Android: the sensor API asks for (or reports blocked) motion-sensor permission
      try { sensor = new AbsoluteOrientationSensor({ frequency: 20, referenceFrame: "device" });
        sensor.addEventListener("reading", () => { const [x, y, z, w] = sensor.quaternion; show(360 - Math.atan2(2 * (w * z + x * y), 1 - 2 * (y * y + z * z)) * 180 / Math.PI); });
        sensor.addEventListener("error", ev => { sensor = null; if (ev.error && ev.error.name === "NotAllowedError") msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); else useEvents(); });
        sensor.start(); addEventListener("deviceorientation", tiltOnly);
      } catch (e) { sensor = null; if (e && e.name === "SecurityError") msg(`<b>Motion sensors are blocked for this site.</b> ${help}`); else useEvents(); }
    } else useEvents();
    $("#start").textContent = "Starting…";
    timer = setTimeout(() => { const b = $("#start"); if (!b || got) return; b.innerHTML = `${ico("compass")}Try again`;
      if ($("#cmsg").hidden) { msg(`<b>No compass reading yet.</b> This needs a phone or tablet with a compass sensor (most have one; laptops don't). ${help} <button type="button" class="linkish" id="prac">Try the dial without a sensor</button>`); wirePrac(); } }, 3000);
  };
  const wirePrac = () => { const b = $("#prac"); if (b) b.onclick = () => { C.practice = true; show(24); cv.classList.add("grab"); }; };
  // practice mode only: drag the dial round
  const ang = e => { const r = cv.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2) * 180 / Math.PI; };
  cv.addEventListener("pointerdown", e => { if (!C.practice) return; cv.setPointerCapture(e.pointerId); C.drag = { a: ang(e), h: C.target }; });
  cv.addEventListener("pointermove", e => { if (C.drag) C.target = ((C.drag.h - (ang(e) - C.drag.a)) % 360 + 360) % 360; });
  ["pointerup", "pointercancel"].forEach(ev => cv.addEventListener(ev, () => { C.drag = null; }));
  const setBearing = b => { C.bearing = b; onCourse = false; $("#lock").hidden = b != null; $("#rev").hidden = $("#free").hidden = b == null; };
  $("#lock").onclick = () => { setBearing((C.h % 360 + 360) % 360); buzz(30); toast("Bearing held"); };
  $("#rev").onclick = () => { setBearing((C.bearing + 180) % 360); buzz([30, 60, 30]); toast("Mark flipped: turn until you're on course"); };
  $("#free").onclick = () => setBearing(null);
  $("#recal").onclick = () => { C.calib = C.now || 0; };
});

/* =====================================================================================================
   BREATHING – five fluid looks, one ring that shows the whole pattern, bells instead of beeps
   ===================================================================================================== */
const PAT = {
  box: { n: "Box", sig: "4 4 4 4", ph: [["in", 4], ["hold", 4], ["out", 4], ["rest", 4]], d: "In, hold, out, hold, four counts each. Steadies a racing heart before you deal with a problem." },
  calm: { n: "Calm", sig: "5 5", ph: [["in", 5], ["out", 5]], d: "Slow, even breaths with no holding. The easiest place to start, and a good one to do with a child." },
  long: { n: "Long exhale", sig: "4 6", ph: [["in", 4], ["out", 6]], d: "Breathe out for longer than you breathe in. A gentle way to wind down." },
  p478: { n: "4-7-8", sig: "4 7 8", ph: [["in", 4], ["hold", 7], ["out", 8]], rounds: 4, d: "In through the nose, hold, then a long slow breath out through the mouth. Often used at bedtime. Four rounds, then breathe normally." },
  power: { n: "Power rounds", sig: "30 + hold", d: "Wim Hof-style breathing: 30 fuller breaths, a hold with empty lungs, one recovery breath. Three rounds. This one wakes you up; it is not for calming down." }
};
const WORD = { in: "Breathe in", hold: "Hold", out: "Breathe out", rest: "Hold" }, SHORT = { in: "In", hold: "Hold", out: "Out", rest: "Hold" };
const PHCOL = { in: PAL.sage, hold: PAL.amber, out: PAL.water, rest: PAL.muted };
/* the looks: each is drawn from two numbers only, how full the lungs are (0–1) and how much of a hold this is (0–1) */
const LOOKS = {
  liquid(ctx, w, h, t, exp, hi) { const cx = w / 2, cy = h / 2, md = Math.min(w, h), m = motion(), R = md * lerp(.15, .31, exp), lobe = R * lerp(.16, .045, exp) * m, cap = R * .024 * hi * m;
    const blob = (sc, ph, am) => { ctx.beginPath(); for (let i = 0; i <= 160; i++) { const a = i / 160 * TAU, r = R * sc + (Math.sin(a * 3 + t * 1.15 + ph) * .52 + Math.cos(a * 4 - t * .85 + ph * 1.4) * .33 + Math.sin(a * 5 + t * 1.65 - ph) * .15) * lobe * am + Math.sin(a * 11 + t * 5.2 + ph) * cap;
      i ? ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : ctx.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); } ctx.closePath(); };
    blob(1.16, .7, 1.15); let g = ctx.createRadialGradient(cx, cy, R * .2, cx, cy, R * 1.3); g.addColorStop(0, rgba(PAL.sageDeep, .5)); g.addColorStop(1, rgba(PAL.sage, 0)); ctx.fillStyle = g; ctx.fill();
    const rim = mix(PAL.sage, PAL.terra, hi * .55); blob(1, 0, 1); g = ctx.createRadialGradient(cx - R * .28, cy - R * .28, R * .08, cx, cy, R * 1.12);
    g.addColorStop(0, rgba(PAL.seafoam, .32 + exp * .18)); g.addColorStop(.55, rgba(PAL.sageDeep, .92)); g.addColorStop(.92, "rgba(24,38,35,.98)"); g.addColorStop(1, rgba(rim, .55)); ctx.fillStyle = g; ctx.fill();
    ctx.lineWidth = 2; ctx.strokeStyle = rgba(rim, .72 + exp * .24); ctx.stroke();
    blob(.66, 1.9, .75); g = ctx.createLinearGradient(cx - R * .5, cy - R * .5, cx + R * .5, cy + R * .5); g.addColorStop(0, rgba(PAL.bone, .14 + exp * .1)); g.addColorStop(.6, rgba(PAL.sage, .04)); g.addColorStop(1, rgba(PAL.terra, hi * .14)); ctx.fillStyle = g; ctx.fill(); },
  ribbon(ctx, w, h, t, exp, hi) { const cx = w / 2, cy = h / 2, md = Math.min(w, h), ax = md * lerp(.13, .33, exp), ay = md * lerp(.11, .31, exp), tt = t * (reduced() ? .3 : 1);
    ctx.save(); ctx.globalCompositeOperation = "lighter";
    for (let r = 0; r < 9; r++) { const n = r / 8, off = (n - .5) * lerp(.22, .85, exp), ph = tt * .55 + n * .65; ctx.beginPath();
      for (let i = 0; i <= 150; i++) { const s = i / 150 * TAU, x = cx + Math.sin(s + ph) * ax * Math.cos(s * .5 + off), y = cy + Math.sin(s * 2 + ph * 1.15 + off) * ay * .86; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      ctx.closePath(); ctx.lineWidth = lerp(2.6, 1.3, n); ctx.strokeStyle = rgba(mix(PAL.sage, PAL.terra, hi * (.35 + n * .45)), lerp(.18, .38, exp) * (1 - Math.abs(n - .5) * .7)); ctx.stroke(); }
    const g = ctx.createRadialGradient(cx, cy, 2, cx, cy, ax * .75); g.addColorStop(0, rgba(PAL.sage, .22 + exp * .14)); g.addColorStop(1, rgba(PAL.sage, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, ax * .75, 0, TAU); ctx.fill(); ctx.restore(); },
  aurora(ctx, w, h, t, exp, hi) { const hy = h * lerp(.74, .26, exp), ch = h * lerp(.24, .54, exp), tt = t * (reduced() ? .3 : 1); ctx.save(); ctx.globalCompositeOperation = "lighter";
    for (let c = 0; c < 4; c++) { const ln = c / 3, ly = hy + (ln - .5) * h * .14, ws = tt * (.75 + c * .18), pts = [];
      for (let i = 0; i <= 72; i++) { const u = i / 72, tp = Math.sin(u * Math.PI); pts.push([u * w, ly + (Math.sin(u * 5.2 + ws + c * 1.3) * 14 + Math.cos(u * 9.5 - ws * 1.2 + c) * 7 + Math.sin(u * 18 + tt * 3.8 + c) * 4.5 * hi) * tp, tp]); }
      ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); for (let i = pts.length - 1; i >= 0; i--) ctx.lineTo(pts[i][0], pts[i][1] + ch * (.65 + .35 * pts[i][2])); ctx.closePath();
      const col = mix(PAL.sage, PAL.terra, hi * .5 + ln * .18), g = ctx.createLinearGradient(0, ly - 12, 0, ly + ch); g.addColorStop(0, rgba(col, .02)); g.addColorStop(.14, rgba(col, .26 + exp * .2)); g.addColorStop(.55, rgba(PAL.sageDeep, .18 + exp * .1)); g.addColorStop(1, rgba(PAL.sage, 0)); ctx.fillStyle = g; ctx.fill();
      ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.lineWidth = 1.4; ctx.strokeStyle = rgba(col, .34 + exp * .3); ctx.stroke(); }
    ctx.restore(); },
  petals(ctx, w, h, t, exp, hi) { const cx = w / 2, cy = h / 2, md = Math.min(w, h), mr = md * lerp(.16, .33, exp), tt = t * (reduced() ? .3 : 1);
    for (let k = 0; k < 6; k++) { const rr0 = (k + 1) / 6, rb = mr * lerp(.36, 1, rr0), dir = k % 2 ? -1 : 1, rot = tt * .24 * dir + k * .35; ctx.beginPath();
      for (let i = 0; i <= 180; i++) { const a = i / 180 * TAU, r = rb + Math.cos(6 * (a + rot)) * rb * .13 * exp + (Math.sin(3 * a - tt * 1.3 + k) * .6 + Math.cos(4 * a + tt * .9 - k * 1.2) * .4) * rb * .11 * (1 - exp * .72) + Math.sin(12 * a + tt * 6 * dir) * rb * .025 * hi;
        i ? ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : ctx.moveTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); }
      ctx.closePath(); if (k === 5) { ctx.fillStyle = rgba(PAL.sageDeep, .35 + exp * .25); ctx.fill(); }
      ctx.lineWidth = k === 5 ? 1.8 : 1.25; ctx.strokeStyle = rgba(mix(PAL.sage, PAL.terra, hi * (k === 5 ? .85 : .35)), lerp(.22, .78, rr0) * (.55 + exp * .45)); ctx.stroke(); } },
  glass(ctx, w, h, t, exp, hi) { const cx = w / 2, cy = h / 2, md = Math.min(w, h), m = motion(), spread = md * lerp(.03, .1, exp) * m, R = md * lerp(.15, .27, exp), tt = t * (reduced() ? .3 : 1);
    [[0, .65, PAL.sage, PAL.seafoam, .09], [TAU / 3, -.52, PAL.seafoam, PAL.sage, .11], [TAU * 2 / 3, .44, PAL.terra, mix(PAL.terra, PAL.bone, .35), .08]].forEach(([off, sp, tint, rim, sq], idx) => {
      const oa = tt * sp + off, lx = cx + Math.cos(oa) * spread, ly = cy + Math.sin(oa) * spread; ctx.beginPath();
      for (let i = 0; i <= 120; i++) { const a = i / 120 * TAU, r = R * (1 + Math.sin(a * 2 + tt * .9 + idx * 2.1) * sq + Math.cos(a * 3 - tt * .7 + idx) * sq * .55); i ? ctx.lineTo(lx + Math.cos(a) * r, ly + Math.sin(a) * r) : ctx.moveTo(lx + Math.cos(a) * r, ly + Math.sin(a) * r); }
      ctx.closePath(); let g = ctx.createLinearGradient(lx - R, ly - R, lx + R, ly + R); g.addColorStop(0, rgba(PAL.bone, .12 + exp * .08)); g.addColorStop(.45, rgba(tint, idx === 2 ? .07 + hi * .14 + exp * .05 : .14 + exp * .12)); g.addColorStop(1, rgba(PAL.sageDeep, .25)); ctx.fillStyle = g; ctx.fill();
      g = ctx.createLinearGradient(lx - R, ly - R, lx + R, ly + R); g.addColorStop(0, rgba(PAL.bone, .55 + exp * .25)); g.addColorStop(.5, rgba(rim, .45 + hi * .3)); g.addColorStop(1, rgba(tint, .22)); ctx.lineWidth = 1.65; ctx.strokeStyle = g; ctx.stroke(); }); }
};
const LOOKN = [["liquid", "Liquid"], ["ribbon", "Ribbon"], ["aurora", "Aurora"], ["petals", "Petals"], ["glass", "Glass"]];
route(/^wellbeing\/breathe$/, async () => {
  const st = Object.assign({ pat: "box", min: 4, look: "liquid" }, store.get("breath", {})); if (!PAT[st.pat]) st.pat = "box"; if (!LOOKS[st.look]) st.look = "liquid";
  setPage("Breathing", `<div class="ins breathe">
   <div class="pats" id="pats" role="radiogroup" aria-label="Breathing pattern">${Object.entries(PAT).map(([k, p]) => `<button type="button" role="radio" aria-checked="${k === st.pat}" data-v="${k}"><b>${p.n}</b><small>${p.sig}</small></button>`).join("")}</div>
   ${glass("bcv", 360, `<div class="say"><b id="bw">Ready</b><span id="bn"></span></div><div class="hud bl br" id="bsub"></div>`, "lungs")}
   <div class="legend" id="legend"></div>
   <section class="ctl">
    <div class="chips2 looks" id="looks" role="radiogroup" aria-label="Look">${LOOKN.map(([k, t]) => `<button type="button" class="chip2${st.look === k ? " on" : ""}" role="radio" aria-checked="${st.look === k}" data-look="${k}">${t}</button>`).join("")}</div>
    <div id="minwrap">${seg("bmin", [[2, "2 min"], [4, "4 min"], [6, "6 min"]], st.min, "How long")}</div>
    <div class="btns"><button type="button" id="go">Start</button><button type="button" class="ghost" id="rst" hidden>Reset</button></div>
    ${cueRow(["vib", "bell"])}${ambRow()}
   </section>
   <p class="small" id="bdesc"></p><p class="small" id="bnote"></p>
   <p class="small">If you feel light-headed, stop and breathe normally. With bells or vibration on you can close your eyes: a low bowl (one buzz) to breathe in, a soft high note (two buzzes) to hold, a deeper bowl (a long buzz) to breathe out.</p></div>`);
  wireCues();
  const bw = $("#bw"), bn = $("#bn");
  let mode = "idle", el = 0, lock = null, lastKey = "", view = { exp: .1, word: "Ready", num: "", ang: 0, hold: false }, pw = null, exp = .1, hi = 0, ring = [], active = -1;
  const cueFor = k => { if (k === "in") { buzz(60); ringB(196, "bowl", .42); } else if (k === "out") { buzz(260); ringB(147, "bowl", .42); } else { buzz([40, 70, 40]); ringB(392, "crystal", .16); } };
  const ringB = (f, ty, pk) => { if (cue.bell) snd.bell(f, ty, pk); };
  const setRing = (ph, labels) => { ring = ph; active = -1; $("#legend").innerHTML = labels || ph.map(([k, d]) => `<span data-k="${k}">${SHORT[k]} <b>${d}</b></span>`).join(""); };
  const mark = i => { active = i; $$("#legend span").forEach((p, j) => p.classList.toggle("on", j === i)); };
  const sub = t => { const e = $("#bsub"); if (e && e.textContent !== t) e.textContent = t; };
  const finish = (word, s) => { mode = "done"; view = { exp: .1, word, num: "", ang: 0, hold: false }; mark(-1); sub(s || ""); $("#go").textContent = "Go again"; $("#rst").hidden = true; lock && lock.release && lock.release(); lock = null; buzz([60, 80, 60, 80, 200]); ringB(196, "temple", .4); setTimeout(() => ringB(294, "bowl", .3), 600); };
  const steady = dt => { const p = PAT[st.pat], cyc = p.ph.reduce((a, x) => a + x[1], 0), total = p.rounds ? p.rounds * cyc : Math.ceil(st.min * 60 / cyc) * cyc;
    el += dt; if (el >= total) return finish("Well done", `${Math.round(total / cyc)} rounds of ${p.n}.`);
    let c = el % cyc, i = 0, acc = 0; while (c >= p.ph[i][1]) { c -= p.ph[i][1]; acc += p.ph[i][1]; i++; }
    const [k, d] = p.ph[i], u = c / d, key = Math.floor(el / cyc) + ":" + i; if (key !== lastKey) { lastKey = key; mark(i); cueFor(k); }
    view = { exp: k === "in" ? ease(u) : k === "hold" ? 1 : k === "out" ? 1 - ease(u) : 0, word: WORD[k], num: Math.ceil(d - c), ang: (acc + c) / cyc * TAU, hold: k === "hold" || k === "rest" };
    sub(p.rounds ? `Round ${Math.floor(el / cyc) + 1} of ${p.rounds}` : `${mmss(total - el)} left`); };
  /* power rounds: 30 fuller breaths → hold on empty until you choose to breathe → one full breath held 15 s. Three rounds. */
  const power = dt => { pw.t += dt; const B = 3.2, n = 30;
    if (pw.s === "breaths") { const i = Math.floor(pw.t / B), c = pw.t - i * B;
      if (i >= n) { pw.s = "empty"; pw.t = 0; buzz([40, 70, 40]); ringB(392, "crystal", .2); mark(1); $("#go").textContent = "I need to breathe"; sub("Let the air go and wait. Don't force it: breathe when your body asks."); return; }
      const inn = c < 1.7, key = "b" + pw.r + ":" + i + inn; if (key !== lastKey) { lastKey = key; buzz(inn ? 40 : 15); if (inn && i % 10 === 0) ringB(196, "bowl", .3); mark(0); }
      view = { exp: inn ? ease(c / 1.7) : 1 - ease((c - 1.7) / 1.5), word: inn ? "In" : "Let go", num: `${i + 1} / ${n}`, ang: pw.t / (B * n) * TAU * .75, hold: false };
      sub(`Round ${pw.r} of 3 · fuller breaths than normal, not forced`);
    } else if (pw.s === "empty") { view = { exp: 0, word: "Hold, lungs empty", num: mmss(pw.t), ang: TAU * .8, hold: true }; if (pw.t > 180) pw.next();
    } else { const c = pw.t;
      if (c >= 20) { if (pw.r >= 3) return finish("Done", `Holds: ${pw.holds.map(mmss).join(", ")}. Breathe normally for a minute before you stand up.`); pw.r++; pw.s = "breaths"; pw.t = 0; $("#go").textContent = "Pause"; return; }
      const k = c < 2 ? "in" : c < 17 ? "hold" : "out", key = "r" + pw.r + k; if (key !== lastKey) { lastKey = key; cueFor(k); mark(2); }
      view = { exp: k === "in" ? ease(c / 2) : k === "hold" ? 1 : 1 - ease((c - 17) / 3), word: k === "in" ? "One big breath in" : k === "hold" ? "Hold" : "Let go", num: k === "hold" ? Math.ceil(17 - c) : "", ang: TAU * .92, hold: k === "hold" };
      sub(`Round ${pw.r} of 3 · recovery breath`); } };
  const stop = stage($("#bcv"), (ctx, w, h, t, dt) => {
    if (mode === "run") (st.pat === "power" ? power : steady)(dt); else if (mode !== "pause") view.exp = .1 + .05 * motion() * Math.sin(t * 1.1);
    exp = view.exp; hi += ((view.hold ? 1 : 0) - hi) * (1 - Math.exp(-dt * 5));
    if (bw.textContent !== view.word) bw.textContent = view.word; if (bn.textContent !== String(view.num)) bn.textContent = view.num;
    LOOKS[st.look](ctx, w, h, t, clamp(exp, 0, 1), hi);
    // the pattern ring: each phase is an arc sized to its seconds; the dot is where you are
    const cx = w / 2, cy = h / 2, R = Math.min(w, h) * .455, tot = ring.reduce((a, p) => a + p[1], 0), gap = ring.length > 1 ? .07 : 0; let a = -Math.PI / 2;
    ring.forEach(([k, d], i) => { const sweep = d / tot * TAU; ctx.beginPath(); ctx.arc(cx, cy, R, a + gap / 2, a + sweep - gap / 2); ctx.lineCap = "round"; ctx.lineWidth = i === active ? 5 : 3; ctx.strokeStyle = rgba(PHCOL[k], i === active ? .95 : .3); ctx.stroke(); a += sweep; });
    if (mode !== "idle" && mode !== "done") { const da = view.ang - Math.PI / 2, dx = cx + Math.cos(da) * R, dy = cy + Math.sin(da) * R; ctx.beginPath(); ctx.arc(dx, dy, 11, 0, TAU); ctx.fillStyle = rgba(PAL.bone, .16); ctx.fill(); ctx.beginPath(); ctx.arc(dx, dy, 5.5, 0, TAU); ctx.fillStyle = css(PAL.bone); ctx.fill(); }
  });
  const reset = () => { mode = "idle"; el = 0; lastKey = ""; pw = null; view = { exp: .1, word: "Ready", num: "", ang: 0, hold: false }; lock && lock.release && lock.release(); lock = null;
    const p = PAT[st.pat], isP = st.pat === "power";
    if (isP) setRing([["in", 30], ["rest", 6], ["hold", 4]], "<span>30 breaths</span><span>Hold empty</span><span>Hold full <b>15</b></span>"); else setRing(p.ph);
    sub(""); $("#bdesc").textContent = p.d; $("#minwrap").hidden = isP || !!p.rounds; $("#go").textContent = isP ? "I'm sitting down, away from water. Start" : "Start"; $("#rst").hidden = true;
    $("#bnote").innerHTML = isP ? `<b>Before power rounds:</b> sit or lie down somewhere safe. This breathing can make you faint, so never do it in or near water, in the bath, while driving or standing. Tingling and light-headedness are common; stop if you feel unwell. It isn't recommended in pregnancy or with epilepsy, and with a heart or blood-pressure condition or any serious illness, ask your doctor first. Based on the published Wim Hof Method steps; not affiliated. <a href="https://www.wimhofmethod.com/safety-warnings" target="_blank" rel="noopener">Their safety guidance</a>.` : ""; };
  $("#pats").addEventListener("click", e => { const b = e.target.closest("[data-v]"); if (!b) return; st.pat = b.dataset.v; store.set("breath", st); $$("#pats [data-v]").forEach(x => x.setAttribute("aria-checked", String(x === b))); tap(); reset(); });
  $("#looks").onclick = e => { const b = e.target.closest("[data-look]"); if (!b) return; st.look = b.dataset.look; store.set("breath", st); $$("#looks [data-look]").forEach(x => { x.classList.toggle("on", x === b); x.setAttribute("aria-checked", String(x === b)); }); tap(); };
  onSeg("bmin", v => { st.min = +v; store.set("breath", st); if (mode !== "run") reset(); });
  $("#go").onclick = async () => { snd.ensure();
    if (st.pat === "power" && mode === "run" && pw && pw.s === "empty") return pw.next();
    if (mode === "run") { mode = "pause"; $("#go").textContent = "Resume"; return; }
    if (mode === "pause") { mode = "run"; $("#go").textContent = pw && pw.s === "empty" ? "I need to breathe" : "Pause"; return; }
    reset(); $("#go").textContent = "Pause"; $("#rst").hidden = false; ambStart();
    if (st.pat === "power") pw = { r: 1, s: "breaths", t: 0, holds: [], next() { this.holds.push(this.t); this.s = "recover"; this.t = 0; lastKey = ""; $("#go").textContent = "Pause"; } };
    mode = "run"; lock = await wakeLock(); };
  $("#rst").onclick = reset;
  setCleanup(() => { stop(); ambStop(); lock && lock.release && lock.release(); });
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
    ${cueRow(["bell", "vib"])}
   </section>
   <ol class="exlist" id="mlist">${EX.map(([im, t, d], i) => `<li><button type="button" data-i="${i}"><img src="/img/${im}.jpg" alt="" loading="lazy"><span><b>${t}</b><small>${d}</small></span></button></li>`).join("")}</ol>
   <p class="small">Bells mark the changes: a bright one to start each exercise, a low bowl for rest, two quick notes to swap sides. Go at your own pace; it's fine to sit some out. Stop if anything hurts, and check with your GP before starting new exercise if you have a heart or joint condition.</p></div>`);
  wireCues();
  let i = 0, rest = false, left = WORK, mode = "idle", lock = null, half = false, lastSec = -1;
  const paint = () => { const e = EX[i], dur = rest ? REST : WORK;
    $("#mi").src = `/img/${e[0]}.jpg`; $("#mt").textContent = e[1]; $("#md").textContent = e[2];
    $("#mk").textContent = rest ? "Rest · next up" : `Exercise ${i + 1} of ${EX.length}`; $("#mv").classList.toggle("resting", rest);
    $("#mc").textContent = Math.ceil(left); $("#mring").setAttribute("stroke-dashoffset", (CIRC * (1 - left / dur)).toFixed(1));
    $$("#segs i").forEach((s, j) => { s.className = j < i ? "done" : j === i ? "on" : ""; s.firstElementChild.style.width = j < i ? "100%" : j === i && !rest ? `${100 * (1 - left / WORK)}%` : "0"; });
    $$("#mlist button").forEach((b, j) => b.classList.toggle("on", j === i)); $("#mprev").disabled = i === 0; };
  const begin = (n, asRest) => { i = n; rest = !!asRest; left = rest ? REST : WORK; half = false; lastSec = -1; $("#mflag").hidden = true;
    if (rest) { ring(147, "bowl", .45); buzz(120); } else { ring(523, "temple", .4); buzz([60, 60, 60]); } paint(); };
  let stopL = () => {};
  const done = () => { mode = "done"; stopL(); lock && lock.release && lock.release(); ring(196, "temple", .45); setTimeout(() => ring(294, "bowl", .35), 500); setTimeout(() => ring(392, "crystal", .25), 1000); buzz([80, 80, 80, 80, 240]);
    $("#mv").innerHTML = `<div class="finish"><div class="segs">${EX.map(() => '<i class="done"><u style="width:100%"></u></i>').join("")}</div><h2>All done</h2><p class="sub">Eight exercises, about ten minutes of movement. Same time tomorrow?</p></div>`;
    $(".move .ctl").innerHTML = `<div class="btns"><button type="button" id="again">Go again</button><a class="btn ghost" href="#/wellbeing">Back to wellbeing</a></div>`; $("#again").onclick = () => render(); };
  const tick = dt => { if (mode !== "run") return; left -= dt;
    if (!rest && EX[i][3] && !half && left <= WORK / 2) { half = true; const f = $("#mflag"); f.textContent = "Swap sides"; f.hidden = false; ring(659, "chime", .35); setTimeout(() => ring(784, "chime", .35), 240); buzz([50, 60, 50]); setTimeout(() => { f.hidden = true; }, 5000); }
    const sec = Math.ceil(left); if (sec !== lastSec) { lastSec = sec; if (sec <= 3 && sec > 0) ring(880, "chime", .16); }
    if (left <= 0) { if (rest) begin(i, false); else if (i === EX.length - 1) return done(); else begin(i + 1, true); return; }
    paint(); };
  const start = async () => { snd.ensure(); mode = "run"; $("#mclock").hidden = false; $("#mprev").hidden = $("#mskip").hidden = false; $("#mgo").textContent = "Pause"; lock = await wakeLock(); stopL(); stopL = loop(tick); };
  $("#mgo").onclick = () => { if (mode === "idle") { snd.ensure(); begin(0, false); start(); } else if (mode === "run") { mode = "pause"; $("#mgo").textContent = "Resume"; } else if (mode === "pause") { mode = "run"; $("#mgo").textContent = "Pause"; } };
  $("#mskip").onclick = () => { if (rest) begin(i, false); else if (i === EX.length - 1) done(); else begin(i + 1, true); };
  $("#mprev").onclick = () => begin(Math.max(0, rest ? i - 1 : left > WORK - 3 ? i - 1 : i), false);
  $("#mlist").addEventListener("click", e => { const b = e.target.closest("[data-i]"); if (!b) return; snd.ensure(); begin(+b.dataset.i, false); if (mode === "idle") start(); else if (mode === "pause") { mode = "run"; $("#mgo").textContent = "Pause"; } $("#mv").scrollIntoView({ behavior: reduced() ? "auto" : "smooth", block: "start" }); });
  setCleanup(() => { stopL(); lock && lock.release && lock.release(); });
  paint();
});

/* =====================================================================================================
   WELLBEING HOME + CALM PRACTICES – each practice is an instrument you play, with a bell for every step
   ===================================================================================================== */
route(/^wellbeing$/, async () => {
  setPage("Wellbeing", `<p class="muted" style="margin-top:1rem">Small daily habits keep a household steady through a long outage, and through ordinary weeks too.</p>
   <div class="grid">${tile("#/wellbeing/breathe", "wind", "Breathing", "Five patterns, five looks, bells to follow")}${tile("#/wellbeing/move", "run", "10-minute movement", "Eight gentle exercises, timed for you")}${tile("#/wellbeing/calm", "leaf", "Calm practices", "Grounding, body scan, worry time, sleep")}</div>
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
const calmPage = (id, body) => { const c = CALM.find(x => x[0] === id); setPage(c[2], `<div class="ins calm c-${id}">${body}${backLink("#/wellbeing/calm", "All calm practices")}${samaritans}</div>`); };
const head = (k = "", h = "", s = "") => `<div class="cap"><p class="kick" id="ck">${k}</p><h2 id="ch">${h}</h2><p class="sub" id="cs">${s}</p></div>`;
const cap = (k, h, s) => { const set = (id, v) => { const e = $(id); if (e && v != null && e.textContent !== v) e.textContent = v; }; set("#ck", k); set("#ch", h); set("#cs", s); };
const stars = (ctx, w, h, n, t, top = .6) => { for (let i = 0; i < n; i++) { const x = hash1(i * 3.1 + 1) * w, y = hash1(i * 7.7 + 2) * h * top, tw = .45 + .55 * Math.sin(t * (.6 + hash1(i) * 1.2) + i); ctx.beginPath(); ctx.arc(x, y, .7 + hash1(i * 5.3) * 1.1, 0, TAU); ctx.fillStyle = rgba(PAL.bone, .2 + .5 * tw * (reduced() ? .6 : 1)); ctx.fill(); } };

/* 5-4-3-2-1: fifteen points on five orbits; name one thing, tap, a point anchors and joins the constellation */
route(/^wellbeing\/calm\/ground$/, async () => {
  const T = [[5, "see", .9], [4, "touch", .72], [3, "hear", .54], [2, "smell", .36], [1, "taste", .18]], NOTES = [262, 294, 330, 392, 440, 523, 587, 659, 784, 880, 1047, 1175, 1319, 1568, 1760];
  calmPage("ground", `${glass("gcv", 330, `<div class="hud tl" id="gn">0 / 15</div><div class="hud bl br">Tap the circle each time you name one</div>`, "press")}
   ${head()}<section class="ctl btns"><button type="button" id="gt">Named one</button><button type="button" class="ghost" id="gr">Start again</button></section>${cueRow(["vib", "bell"])}
   <p class="small">Say each one out loud, or in your head. Works well with children: do it together and take turns.</p>`);
  wireCues();
  let n = 0, now = 0, next = [.5, .5], rip = [], doneAt = -1;
  const paint = () => { let acc = 0; const row = T.findIndex(([c]) => (acc += c) > n); $("#gn").textContent = `${n} / 15`;
    if (n >= 15) { cap("That's all five", "You're here, now.", "Notice your feet on the floor and take one slow breath."); $("#gt").hidden = true; return; }
    $("#gt").hidden = false; const [c, wd] = T[row]; cap(`${acc - n} to go`, `${c} thing${c > 1 ? "s" : ""} you can ${wd}`, ""); };
  const hit = pos => { if (n >= 15) return; rip.push({ p: pos || next, t: now }); if (rip.length > 6) rip.shift(); const last = [5, 9, 12, 14, 15].includes(n + 1);
    ring(NOTES[n] / 2, "chime", .3); if (last) setTimeout(() => ring(n >= 14 ? 131 : 196, "bowl", .4), 180); n++; buzz(last ? [40, 60, 40] : 25); if (n === 15) doneAt = now; paint(); };
  const cv = $("#gcv"); cv.addEventListener("pointerdown", e => { const r = cv.getBoundingClientRect(); hit([(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]); });
  $("#gt").onclick = () => hit(); $("#gr").onclick = () => { n = 0; rip = []; doneAt = -1; paint(); };
  const stop = stage(cv, (ctx, w, h, t) => { now = t; const cx = w / 2, cy = h / 2, R = Math.min(w, h) * .43, m = motion(), pts = []; let idx = 0, acc = 0;
    const row = T.findIndex(([c]) => (acc += c) > n);
    T.forEach(([count, wd, rf], ti) => { const r = R * rf, cur = ti === row; ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.strokeStyle = rgba(cur ? PAL.terra : PAL.sage, cur ? .5 : .2); ctx.lineWidth = cur ? 1.6 : 1.1; ctx.stroke();
      for (let k = 0; k < count; k++) { const a = -Math.PI / 2 + k / count * TAU + t * .12 * (ti % 2 ? -1 : 1) * m, x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
        if (idx < n) { pts.push([x, y]); const g = ctx.createRadialGradient(x, y, 0, x, y, 14); g.addColorStop(0, rgba(PAL.sage, .45)); g.addColorStop(1, rgba(PAL.sage, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 14, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(x, y, 4.6, 0, TAU); ctx.fillStyle = css(PAL.seafoam); ctx.fill(); }
        else if (idx === n) { next = [x / w, y / h]; ctx.beginPath(); ctx.arc(x, y, 11 + Math.sin(t * 4) * 2 * m, 0, TAU); ctx.strokeStyle = rgba(PAL.terra, .5); ctx.lineWidth = 1.2; ctx.stroke(); ctx.beginPath(); ctx.arc(x, y, 5.5, 0, TAU); ctx.fillStyle = css(PAL.terra); ctx.fill(); }
        else { ctx.beginPath(); ctx.arc(x, y, 2.6, 0, TAU); ctx.fillStyle = rgba(PAL.muted, .4); ctx.fill(); }
        idx++; } });
    if (pts.length > 1) { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.strokeStyle = rgba(PAL.sage, .4); ctx.lineWidth = 1.3; ctx.stroke(); }
    rip.forEach(rp => { const age = t - rp.t; if (age < 1.6) { const u = age / 1.6; ctx.beginPath(); ctx.arc(rp.p[0] * w, rp.p[1] * h, ease(u) * R * .9, 0, TAU); ctx.strokeStyle = rgba(PAL.sage, (1 - u) * .6); ctx.lineWidth = 1.7; ctx.stroke(); } });
    if (doneAt >= 0) { const u = clamp((t - doneAt) / 2, 0, 1), g = ctx.createRadialGradient(cx, cy, 0, cx, cy, R * (.3 + .7 * ease(u))); g.addColorStop(0, rgba(PAL.seafoam, .35 * ease(u))); g.addColorStop(1, rgba(PAL.sage, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fill(); } });
  setCleanup(stop); paint();
});

/* body scan: a warm band of attention climbs a soft figure over three minutes; what it has passed stays soft */
route(/^wellbeing\/calm\/scan$/, async () => {
  const REG = ["Toes and feet", "Ankles and calves", "Knees and thighs", "Hips and seat", "Belly and lower back", "Chest, arms and hands", "Shoulders and neck", "Jaw and face", "The top of your head"], EACH = 20, TOTAL = REG.length * EACH, BELL = [131, 147, 165, 175, 196, 220, 247, 262, 294];
  calmPage("scan", `${glass("scv", 340, `<div class="hud tl" id="stm">${mmss(TOTAL)}</div><div class="hud tr" id="sidx">Sit or lie down</div>`)}
   ${head("", "Ready when you are", "Move your attention slowly from your toes to the top of your head, letting each part soften as you breathe out.")}
   <section class="ctl"><input class="slide" id="ssl" type="range" min="0" max="${TOTAL}" step="1" value="0" aria-label="Where you are in the scan">
    <div class="btns"><button type="button" id="sgo">Start</button><button type="button" class="ghost" id="srst" hidden>Start again</button></div>${cueRow(["vib", "bell"])}${ambRow()}</section>
   <p class="small">With bells or vibration on you can close your eyes: a bowl sounds each time your attention moves up. Drag the slider to go back to a part that needs longer.</p>`);
  wireCues();
  let el = 0, mode = "idle", idx = -1, lock = null, yy = 0;
  const region = (quiet) => { const i = Math.min(REG.length - 1, Math.floor(el / EACH)); if (i !== idx) { idx = i; cap(`${i + 1} of ${REG.length}`, REG[i], "Notice any tension. Let it soften as you breathe out."); $("#sidx").textContent = `${i + 1} of ${REG.length}`; if (!quiet) { buzz(50); ring(BELL[i], "bowl", .38); } } };
  const stop = stage($("#scv"), (ctx, w, h, t, dt) => { const m = motion();
    if (mode === "run") { el += dt; if (el >= TOTAL) { el = TOTAL; mode = "done"; cap("Finished", "Take a moment", "Notice how your whole body feels before you get up."); $("#sgo").hidden = true; buzz([60, 80, 200]); ring(131, "temple", .4); setTimeout(() => ring(196, "bowl", .35), 700); ambStop(); lock && lock.release && lock.release(); } else region(); $("#ssl").value = Math.round(el); }
    $("#stm").textContent = mmss(Math.max(0, TOTAL - el)); const u = el / TOTAL; yy += (u - yy) * (1 - Math.exp(-dt * 3));
    const cx = w / 2, top = h * .08, bot = h * .93, bh = bot - top, sy = bot - yy * bh;
    const hw = v => Math.max(6, Math.exp(-Math.pow((v - .075) / .062, 2)) * 26 + Math.exp(-Math.pow((v - .27) / .095, 2)) * 54 + Math.exp(-Math.pow((v - .5) / .15, 2)) * 36 + Math.exp(-Math.pow((v - .8) / .2, 2)) * 26 + Math.sin(t * 1.3 - v * 4) * 1.6 * m) * (h / 340);
    ctx.beginPath(); for (let i = 0; i <= 60; i++) { const v = i / 60; i ? ctx.lineTo(cx + hw(v), top + v * bh) : ctx.moveTo(cx + hw(v), top + v * bh); } for (let i = 60; i >= 0; i--) { const v = i / 60; ctx.lineTo(cx - hw(v), top + v * bh); } ctx.closePath();
    const sp = clamp(1 - yy, .02, .97), g = ctx.createLinearGradient(0, top, 0, bot); g.addColorStop(0, rgba(PAL.muted, .14)); g.addColorStop(Math.max(0, sp - .06), rgba(PAL.muted, .16)); g.addColorStop(sp, rgba(PAL.terra, .62)); g.addColorStop(Math.min(1, sp + .1), rgba(PAL.sage, .42)); g.addColorStop(1, rgba(PAL.sageDeep, .6));
    ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = rgba(PAL.sage, .45); ctx.lineWidth = 1.2; ctx.stroke();
    const gl = ctx.createRadialGradient(cx, sy, 0, cx, sy, 95); gl.addColorStop(0, rgba(PAL.terra, .28)); gl.addColorStop(1, rgba(PAL.terra, 0)); ctx.fillStyle = gl; ctx.fillRect(cx - 100, sy - 100, 200, 200);
    ctx.beginPath(); for (let i = 0; i <= 36; i++) { const s = i / 36 * 2 - 1, x = cx + s * Math.min(w * .36, 120), y = sy + Math.sin(s * 6 + t * 3) * 3 * Math.cos(s * Math.PI / 2) * m; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.strokeStyle = css(PAL.terra); ctx.lineWidth = 2.2; ctx.lineCap = "round"; ctx.stroke();
    for (let i = 1; i < REG.length; i++) { const y = bot - i / REG.length * bh; ctx.beginPath(); ctx.moveTo(w - 16, y); ctx.lineTo(w - 9, y); ctx.strokeStyle = rgba(PAL.muted, i <= idx ? .7 : .28); ctx.lineWidth = 1; ctx.stroke(); } });
  $("#ssl").addEventListener("input", e => { el = +e.target.value; if (mode === "done") { mode = "pause"; $("#sgo").hidden = false; $("#sgo").textContent = "Resume"; } region(mode !== "run"); $("#srst").hidden = false; });
  $("#sgo").onclick = async () => { snd.ensure(); if (mode === "run") { mode = "pause"; $("#sgo").textContent = "Resume"; return; } mode = "run"; idx = -1; $("#sgo").textContent = "Pause"; $("#srst").hidden = false; ambStart(); lock = lock || await wakeLock(); };
  $("#srst").onclick = () => render();
  setCleanup(() => { stop(); ambStop(); lock && lock.release && lock.release(); });
});

/* worry time: each worry becomes a spark that spirals into the vault and stays there until your 15-minute slot */
route(/^wellbeing\/calm\/worry$/, async () => {
  const st = Object.assign({ items: [] }, store.get("worry", {})), SLOT = 15 * 60, QUICK = ["Money", "Health", "Family", "Work", "The house", "Food and water", "The news"];
  const sparks = st.items.map((_, i) => ({ s: hash1(i + 1) * TAU, born: -10 })); let fly = [], now = 0, left = 0, tm = null, pulse = -9;
  calmPage("worry", `${glass("wcv2", 300, `<div class="hud tl" id="wn"></div>`)}
   ${head()}
   <section class="ctl"><form id="wf" class="addline"><input id="wi" type="text" maxlength="80" placeholder="What's on your mind?" aria-label="Add a worry" autocomplete="off" enterkeyhint="done"><button type="submit">Park it</button></form>
    <div class="chips2" id="wq">${QUICK.map(q => `<button type="button" class="chip2" data-q="${q}">+ ${q}</button>`).join("")}</div>
    <ul class="worries" id="wlist"></ul>
    <div class="btns"><button type="button" id="wgo" class="ghost">Start my 15 minutes</button></div>${cueRow(["vib", "bell"])}</section>
   <p class="small">Park worries as they come, then deal with them all in one 15-minute slot each day. Outside that slot, tell yourself: it's on the list. Saved on this device only; nothing is sent anywhere.</p>`);
  wireCues();
  const save = () => store.set("worry", st);
  const paint = () => { const n = st.items.length, on = left > 0; $("#wn").textContent = n ? `${n} parked` : "Nothing parked";
    cap(on ? "Worry time" : "", on ? "Take them one at a time" : n ? "It's on the list." : "Get it out of your head", on ? "What, if anything, can you do about this one today? Do it, plan it, or let it go." : n ? "They'll keep until your slot." : "Type it, or tap a word below.");
    $("#wlist").innerHTML = st.items.map((x, i) => `<li><span>${esc(x)}</span>${on ? `<button type="button" class="small" data-i="${i}">Dealt with</button>` : `<button type="button" class="small ghost" data-i="${i}" aria-label="Remove ${esc(x)}">✕</button>`}</li>`).join("");
    $("#wgo").hidden = !n && !on; $("#wgo").textContent = on ? "End for today" : "Start my 15 minutes"; };
  const add = v => { v = v.trim(); if (!v) return; st.items.push(v); sparks.push({ s: Math.random() * TAU, born: now }); save(); buzz(25); ring(330, "chime", .25); setTimeout(() => { pulse = now; ring(165, "bowl", .3); }, 1700); paint(); };
  $("#wf").onsubmit = e => { e.preventDefault(); add($("#wi").value); $("#wi").value = ""; };
  $("#wq").onclick = e => { const b = e.target.closest("[data-q]"); if (b) add(b.dataset.q); };
  $("#wlist").onclick = e => { const b = e.target.closest("[data-i]"); if (!b) return; const i = +b.dataset.i; st.items.splice(i, 1); const sp = sparks.splice(i, 1)[0]; if (sp) fly.push({ a: sp.a || 0, t: now }); save(); ring(523, "chime", .25); buzz(20); paint(); };
  $("#wgo").onclick = () => { snd.ensure(); clearInterval(tm); if (left > 0) { left = 0; return paint(); } left = SLOT; ring(196, "temple", .35); paint();
    tm = setInterval(() => { left--; if (left <= 0) { clearInterval(tm); left = 0; buzz([80, 80, 200]); ring(131, "bowl", .45); toast("Time's up. Whatever's left stays parked until tomorrow."); paint(); } }, 1000); };
  const stop = stage($("#wcv2"), (ctx, w, h, t) => { now = t; const cx = w / 2, cy = h / 2, md = Math.min(w, h), vR = md * .27, m = motion(), on = left > 0, pu = clamp((t - pulse) / 1.2, 0, 1);
    ctx.beginPath(); ctx.arc(cx, cy, vR + 20, 0, TAU); ctx.setLineDash([4, 6]); ctx.lineDashOffset = -t * 6 * m; ctx.strokeStyle = rgba(on ? PAL.terra : PAL.sage, .28); ctx.lineWidth = 1; ctx.stroke(); ctx.setLineDash([]);
    if (pu < 1) { ctx.beginPath(); ctx.arc(cx, cy, vR + pu * 34, 0, TAU); ctx.strokeStyle = rgba(PAL.sage, (1 - pu) * .7); ctx.lineWidth = 2; ctx.stroke(); }
    const g = ctx.createRadialGradient(cx - vR * .3, cy - vR * .3, vR * .1, cx, cy, vR); g.addColorStop(0, rgba(mix(PAL.sageDeep, PAL.sage, .25), .95)); g.addColorStop(1, rgba(PAL.sageDeep, .92));
    ctx.beginPath(); ctx.arc(cx, cy, vR, 0, TAU); ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = css(on ? PAL.terra : PAL.sage); ctx.lineWidth = 1.8; ctx.stroke();
    if (on) { ctx.beginPath(); ctx.arc(cx, cy, vR + 8, -Math.PI / 2, -Math.PI / 2 + left / SLOT * TAU); ctx.strokeStyle = css(PAL.amber); ctx.lineWidth = 3; ctx.lineCap = "round"; ctx.stroke(); }
    sparks.forEach((sp, i) => { const c = ease((t - sp.born) / 1.8), rIn = vR * (.25 + .5 * hash1(i * 2.3 + sp.s)), r = on ? vR + 20 : lerp(md * .47, rIn, c), a = sp.s + t * lerp(2.1, .4, on ? .7 : c) * m + i; sp.a = a;
      const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r, col = mix(PAL.terra, PAL.seafoam, on ? 0 : c);
      const gg = ctx.createRadialGradient(x, y, 0, x, y, 11); gg.addColorStop(0, rgba(col, .5)); gg.addColorStop(1, rgba(col, 0)); ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(x, y, 11, 0, TAU); ctx.fill(); ctx.beginPath(); ctx.arc(x, y, 3.8, 0, TAU); ctx.fillStyle = css(col); ctx.fill(); });
    fly = fly.filter(f => t - f.t < 1.4); fly.forEach(f => { const u = (t - f.t) / 1.4, r = vR + 20 + ease(u) * md * .4, x = cx + Math.cos(f.a) * r, y = cy + Math.sin(f.a) * r - u * 20; ctx.beginPath(); ctx.arc(x, y, 4 * (1 - u) + 1, 0, TAU); ctx.fillStyle = rgba(PAL.amber, 1 - u); ctx.fill(); });
    ctx.fillStyle = css(PAL.bone); ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = `700 ${on ? 22 : 12}px system-ui, sans-serif`; ctx.fillText(on ? mmss(left) : st.items.length ? "It's on the list" : "Empty", cx, cy); });
  setCleanup(() => { clearInterval(tm); stop(); }); paint();
});

/* mindful cuppa: hold the mug; the tea stills and the steam rises as you move through warmth, smell and taste */
route(/^wellbeing\/calm\/cuppa$/, async () => {
  const STEPS = [["Warmth", "Hold the mug in both hands. Feel where it's warmest."], ["Smell", "Bring it close. Breathe in slowly through your nose before you sip."], ["Taste", "Take one small sip and let it sit for a moment. What do you notice?"], ["That's it", "A small reset in a long day. Finish your drink without your phone."]];
  calmPage("cuppa", `${glass("mcv", 320, `<div class="hud tl" id="mst">1 of 3</div><div class="hud tr"><b id="mpc">0</b>% still</div><div class="hud bl br" id="mhint">Press and hold the mug</div>`, "press")}
   ${head()}<section class="ctl btns"><button type="button" id="mhold">Hold here</button><button type="button" class="ghost" id="mrst" hidden>Again</button></section>${cueRow(["vib", "bell"])}
   <p class="small">Make a hot drink and give it your full attention. Keep a thumb on the mug on screen while you hold the real one: about 15 seconds each for the warmth, the smell and the taste.</p>`);
  wireCues();
  let prog = 0, holding = false, stg = -1, warm = 0;
  const setStage = i => { if (i === stg) return; stg = i; cap(i < 3 ? "" : "", STEPS[i][0], STEPS[i][1]); $("#mst").textContent = i < 3 ? `${i + 1} of 3` : "Done"; if (i > 0) { buzz(i === 3 ? [60, 80, 200] : [40, 60, 40]); ring(i === 3 ? 131 : [0, 220, 262][i], i === 3 ? "temple" : "bowl", .4); }
    if (i === 3) { $("#mhold").hidden = true; $("#mrst").hidden = false; $("#mhint").textContent = "Enjoy the rest of it"; } };
  const dn = e => { if (stg === 3) return; e.preventDefault(); snd.ensure(); holding = true; tap(); try { e.currentTarget.setPointerCapture(e.pointerId); } catch (x) {} }, upp = () => { holding = false; };
  [$("#mcv"), $("#mhold")].forEach(el => { el.addEventListener("pointerdown", dn); ["pointerup", "pointercancel", "lostpointercapture"].forEach(ev => el.addEventListener(ev, upp)); el.addEventListener("contextmenu", e => e.preventDefault()); });
  $("#mhold").addEventListener("keydown", e => { if ((e.key === " " || e.key === "Enter") && stg < 3) { e.preventDefault(); holding = true; } }); $("#mhold").addEventListener("keyup", upp);
  $("#mrst").onclick = () => render();
  const stop = stage($("#mcv"), (ctx, w, h, t, dt) => { const m = motion();
    if (stg < 3) { const floor = Math.floor(prog * 3 + 1e-6) / 3; prog = clamp(prog + (holding ? dt / 45 : -dt / 120), floor, 1); setStage(Math.min(3, Math.floor(prog * 3 + 1e-6))); $("#mhint").textContent = holding ? "Stay with it…" : prog > 0 ? "Keep holding" : "Press and hold the mug"; }
    warm += ((holding || stg === 3 ? 1 : .25) - warm) * (1 - Math.exp(-dt * 2)); $("#mpc").textContent = Math.round(prog * 100);
    const cx = w / 2, cy = h * .54, R = Math.min(w, h) * .3, turb = 1 - prog * .85;
    let g = ctx.createRadialGradient(cx, cy, R * .8, cx, cy, R * 1.7); g.addColorStop(0, rgba(PAL.terra, .12 + warm * .3)); g.addColorStop(1, rgba(PAL.terra, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R * 1.7, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.32, 0, TAU); ctx.fillStyle = "rgba(30,37,43,.9)"; ctx.fill(); ctx.strokeStyle = rgba(PAL.muted, .22); ctx.lineWidth = 1; ctx.stroke();
    ctx.beginPath(); ctx.arc(cx + R * 1.02, cy, R * .3, -1.25, 1.25); ctx.strokeStyle = "#3a444e"; ctx.lineWidth = R * .14; ctx.lineCap = "round"; ctx.stroke();
    g = ctx.createRadialGradient(cx - R * .4, cy - R * .4, R * .2, cx, cy, R); g.addColorStop(0, "#39434d"); g.addColorStop(1, "#232a31"); ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = rgba(PAL.bone, .5); ctx.lineWidth = 2.2; ctx.stroke();
    g = ctx.createRadialGradient(cx - R * .25, cy - R * .3, R * .05, cx, cy, R * .86); g.addColorStop(0, "#8a5a3c"); g.addColorStop(.6, "#5a3a2a"); g.addColorStop(1, "#3d271d"); ctx.beginPath(); ctx.arc(cx, cy, R * .86, 0, TAU); ctx.fillStyle = g; ctx.fill();
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R * .86, 0, TAU); ctx.clip();
    for (let k = 1; k <= 3; k++) { const ph = (t * (.25 + turb * .8) + k / 3) % 1; ctx.beginPath(); ctx.arc(cx + Math.sin(t * .7 + k) * R * .08 * turb, cy, ph * R * .86, 0, TAU); ctx.strokeStyle = rgba(PAL.amber, (1 - ph) * (.1 + turb * .32)); ctx.lineWidth = 1.3; ctx.stroke(); }
    ctx.beginPath(); ctx.arc(cx - R * .1, cy - R * .12, R * .6, Math.PI * 1.05 + t * .15 * m, Math.PI * 1.5 + t * .15 * m); ctx.strokeStyle = rgba(PAL.bone, .16); ctx.lineWidth = R * .07; ctx.lineCap = "round"; ctx.stroke(); ctx.restore();
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.16, -Math.PI / 2, -Math.PI / 2 + TAU); ctx.strokeStyle = rgba(PAL.muted, .22); ctx.lineWidth = 4; ctx.stroke();
    for (let k = 0; k < 3; k++) { const a0 = -Math.PI / 2 + k / 3 * TAU + .05, f = clamp(prog * 3 - k, 0, 1); if (f > 0) { ctx.beginPath(); ctx.arc(cx, cy, R * 1.16, a0, a0 + (TAU / 3 - .1) * f); ctx.strokeStyle = css(mix(PAL.amber, PAL.sage, k / 2)); ctx.lineWidth = 4; ctx.lineCap = "round"; ctx.stroke(); } }
    for (let s = -1; s <= 1; s++) { ctx.beginPath(); for (let i = 0; i <= 24; i++) { const u = i / 24, y = cy - R * .2 - u * R * 1.5, x = cx + s * R * .22 + Math.sin(u * 4.5 - t * 1.6 + s * 1.7) * (6 + u * 12) * m; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      const sg = ctx.createLinearGradient(0, cy - R * .2, 0, cy - R * 1.7); sg.addColorStop(0, rgba(PAL.bone, 0)); sg.addColorStop(.35, rgba(PAL.bone, .1 + warm * .3)); sg.addColorStop(1, rgba(PAL.bone, 0)); ctx.strokeStyle = sg; ctx.lineWidth = 2.4; ctx.lineCap = "round"; ctx.stroke(); } });
  setCleanup(stop); setStage(0);
});

/* three good things: each one lights a lantern in tonight's sky */
route(/^wellbeing\/calm\/good$/, async () => {
  const st = store.get("good", {}), d = today(), mine = (st[d] || ["", "", ""]).slice(0, 3); while (mine.length < 3) mine.push("");
  const days = Object.keys(st).filter(k => k !== d && st[k].some(Boolean)).sort().reverse(), QUICK = ["A warm drink", "A good chat", "Everyone safe", "A laugh", "Fresh air", "A hot meal", "A kind neighbour"];
  calmPage("good", `${glass("lcv", 290, `<div class="hud tl" id="ln"></div>`)}
   ${head("", "What went well today?", "")}
   <section class="ctl"><div class="goods">${[0, 1, 2].map(i => `<label class="gline"><i>${i + 1}</i><input type="text" maxlength="60" data-i="${i}" value="${esc(mine[i] || "")}" placeholder="${["Something small counts", "Someone who helped", "Something you're grateful for"][i]}" autocomplete="off" enterkeyhint="done"></label>`).join("")}</div>
    <div class="chips2" id="lq">${QUICK.map(q => `<button type="button" class="chip2" data-q="${q}">+ ${q}</button>`).join("")}</div>${cueRow(["vib", "bell"])}</section>
   <p class="small">Each evening, everyone in the house names three things that went well or that they're grateful for. Keeps morale up in a long outage. Say them out loud round the table; write them here if you'd like to look back. Saved on this device only.</p>
   ${days.length ? `<section class="panel"><h3>Earlier evenings</h3>${days.slice(0, 14).map(k => `<div class="eve"><b>${new Date(k + "T00:00").toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" })}</b><span>${st[k].filter(Boolean).map(esc).join(" · ")}</span></div>`).join("")}</section>` : ""}`);
  wireCues();
  const lift = [0, 0, 0], lit = mine.map(x => !!x.trim());
  const paint = sound => { const n = mine.filter(x => x.trim()).length; $("#ln").textContent = `${n} of 3`; cap(n === 3 ? "Three of three. Lovely." : "", null, null); $$(".gline").forEach((l, i) => l.classList.toggle("on", !!mine[i].trim()));
    mine.forEach((x, i) => { const on = !!x.trim(); if (on && !lit[i] && sound) { ring([392, 494, 587][i], "crystal", .3); buzz(25); if (n === 3) setTimeout(() => ring(196, "bowl", .4), 500); } lit[i] = on; }); };
  const keep = () => { st[d] = mine; store.set("good", st); };
  $(".goods").addEventListener("input", e => { mine[+e.target.dataset.i] = e.target.value; keep(); paint(false); $("#ln").textContent = `${mine.filter(x => x.trim()).length} of 3`; });
  $(".goods").addEventListener("change", () => { $$(".gline").forEach((l, i) => { if (mine[i].trim() && !l.dataset.rung) { l.dataset.rung = 1; ring([392, 494, 587][i], "crystal", .3); } }); });
  $("#lq").onclick = e => { const b = e.target.closest("[data-q]"); if (!b) return; const i = mine.findIndex(x => !x.trim()); if (i < 0) return toast("That's three. Change one above if you like."); mine[i] = b.dataset.q; $$(".gline input")[i].value = mine[i]; $$(".gline")[i].dataset.rung = 1; keep(); paint(true); };
  $$(".gline").forEach((l, i) => { if (mine[i].trim()) l.dataset.rung = 1; });
  const stop = stage($("#lcv"), (ctx, w, h, t, dt) => { const m = motion(); stars(ctx, w, h, 46, t, .8);
    ctx.beginPath(); ctx.moveTo(0, h); for (let i = 0; i <= 40; i++) { const u = i / 40; ctx.lineTo(u * w, h * .86 + Math.sin(u * 5 + 1) * 8 + Math.sin(u * 13) * 3); } ctx.lineTo(w, h); ctx.closePath(); ctx.fillStyle = "#11171b"; ctx.fill();
    const pts = [];
    for (let i = 0; i < 3; i++) { const on = !!mine[i].trim(); lift[i] += ((on ? 1 : 0) - lift[i]) * (1 - Math.exp(-dt * 1.6)); const L = lift[i], sx = w * (.2 + i * .3), x = sx + Math.sin(t * .8 + i * 2.1) * 6 * m * L, y = lerp(h * .76, h * (.4 - (i === 1 ? .08 : 0)), ease(L)) + Math.cos(t * 1.05 + i) * 5 * m * L, s = Math.min(1.25, w / 330);
      if (L > .03) { pts.push([x, y]); const g = ctx.createRadialGradient(x, y, 2, x, y, 62 * s); g.addColorStop(0, rgba(PAL.amber, .45 * L)); g.addColorStop(1, rgba(PAL.amber, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, 62 * s, 0, TAU); ctx.fill(); }
      const bw = 26 * s, bh = 36 * s; ctx.beginPath(); ctx.moveTo(x - bw * .38, y - bh / 2); ctx.lineTo(x + bw * .38, y - bh / 2); ctx.quadraticCurveTo(x + bw * .62, y, x + bw * .34, y + bh / 2); ctx.lineTo(x - bw * .34, y + bh / 2); ctx.quadraticCurveTo(x - bw * .62, y, x - bw * .38, y - bh / 2); ctx.closePath();
      if (L > .03) { const lg = ctx.createLinearGradient(0, y - bh / 2, 0, y + bh / 2); lg.addColorStop(0, rgba(PAL.terra, .9)); lg.addColorStop(1, rgba(PAL.amber, .95)); ctx.fillStyle = lg; ctx.globalAlpha = .35 + .65 * L; ctx.fill(); ctx.globalAlpha = 1; ctx.strokeStyle = rgba(PAL.bone, .75); ctx.lineWidth = 1.2; ctx.stroke();
        ctx.beginPath(); ctx.ellipse(x, y + bh * .22, 3 * s, (5 + Math.sin(t * 9 + i) * 1.2 * m) * s, 0, 0, TAU); ctx.fillStyle = rgba(PAL.bone, .9 * L); ctx.fill();
        const tx = mine[i].trim(), lab = tx.length > 16 ? tx.slice(0, 15) + "…" : tx; ctx.fillStyle = rgba(PAL.bone, L); ctx.font = "600 11px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.fillText(lab, clamp(x, 52, w - 52), y + bh / 2 + 18); }
      else { ctx.setLineDash([3, 4]); ctx.strokeStyle = rgba(PAL.muted, .45); ctx.lineWidth = 1; ctx.stroke(); ctx.setLineDash([]); ctx.fillStyle = rgba(PAL.muted, .6); ctx.font = "700 11px system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillText(String(i + 1), x, y); ctx.textBaseline = "alphabetic"; } }
    if (pts.length > 1) { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.strokeStyle = rgba(PAL.amber, .3); ctx.lineWidth = 1.2; ctx.stroke(); } });
  setCleanup(stop); paint(false);
});

/* sleep in a power cut: each thing you tick banks the fire a little and brings out more of the night sky */
route(/^wellbeing\/calm\/sleep$/, async () => {
  const ITEMS = ["Same bedtime as usual", "Warm layers on", "A hat, if the room is cold", "Phone charging outside the bedroom", "Curtains ready to open for morning daylight"];
  const st = store.get("sleep", {}), d = today(); let on = st.d === d ? st.on.slice() : [], warm = on.length / ITEMS.length;
  calmPage("sleep", `${glass("zcv", 260, `<div class="hud tl" id="zn"></div>`)}
   ${head("", "Tonight's wind-down", "")}
   <section class="ctl"><div class="checks" id="zc">${ITEMS.map((t, i) => `<button type="button" class="sw wide" role="switch" aria-checked="${on.includes(i)}" data-i="${i}"><i></i><span>${t}</span></button>`).join("")}</div>${cueRow(["vib", "bell"])}${ambRow()}</section>
   <p class="small">Keep a routine: same bedtime, warm layers, a hat in a cold room. Get daylight in the morning, and keep screens out of the bedroom so phones stay charged. The list clears itself each day.</p>`);
  wireCues();
  const paint = () => { $("#zn").textContent = `${on.length} of ${ITEMS.length}`; cap("", on.length === ITEMS.length ? "All set. Sleep well." : "Tonight's wind-down", null); };
  $("#zc").onclick = e => { const b = e.target.closest("[data-i]"); if (!b) return; const i = +b.dataset.i, v = !on.includes(i); b.setAttribute("aria-checked", String(v)); on = v ? [...on, i] : on.filter(x => x !== i); buzz(20);
    if (v) ring([220, 196, 175, 165, 147][Math.min(4, on.length - 1)], "bowl", .32); if (on.length === ITEMS.length) setTimeout(() => ring(98, "temple", .4), 500); store.set("sleep", { d, on }); paint(); };
  const stop = stage($("#zcv"), (ctx, w, h, t, dt) => { const m = motion(); warm += (on.length / ITEMS.length - warm) * (1 - Math.exp(-dt * 1.5));
    const sky = ctx.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, css(mix([14, 19, 24], [16, 22, 36], warm))); sky.addColorStop(1, css(mix([24, 30, 36], [44, 36, 40], warm))); ctx.fillStyle = sky; ctx.fillRect(0, 0, w, h);
    ctx.globalAlpha = .25 + .75 * warm; stars(ctx, w, h, Math.round(8 + warm * 60), t, .62); ctx.globalAlpha = 1;
    const mx = w * .8, my = h * .22, mr = 15; ctx.beginPath(); ctx.arc(mx, my, mr, 0, TAU); ctx.fillStyle = rgba(PAL.bone, .25 + .65 * warm); ctx.fill(); ctx.beginPath(); ctx.arc(mx - 6, my - 3, mr * .95, 0, TAU); ctx.fillStyle = css(mix([14, 19, 24], [16, 22, 36], warm)); ctx.fill();
    const hx = w * .5, hy = h * .74, hr = Math.min(w, h) * lerp(.2, .7, warm) * (1 + Math.sin(t * 2.3) * .03 * m), g = ctx.createRadialGradient(hx, hy, 4, hx, hy, hr); g.addColorStop(0, rgba(PAL.terra, .28 + warm * .42)); g.addColorStop(.5, rgba(PAL.amber, .08 + warm * .12)); g.addColorStop(1, rgba(PAL.terra, 0)); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
    for (let L = 0; L < 3; L++) { const by = h * (.64 + L * .12); ctx.beginPath(); ctx.moveTo(0, h); for (let i = 0; i <= 40; i++) { const u = i / 40; ctx.lineTo(u * w, by + Math.sin(u * 4 + t * .35 * m + L * 1.7) * 7 + Math.sin(u * 9 + L) * 3); } ctx.lineTo(w, h); ctx.closePath(); ctx.fillStyle = rgba(mix([22, 29, 35], [52, 40, 36], warm * (1 - L * .25)), .9); ctx.fill(); }
    const cx = w * .5, cyy = h * .7; ctx.fillStyle = "#12181c"; ctx.fillRect(cx - 16, cyy - 12, 32, 18); ctx.beginPath(); ctx.moveTo(cx - 20, cyy - 12); ctx.lineTo(cx, cyy - 27); ctx.lineTo(cx + 20, cyy - 12); ctx.closePath(); ctx.fill();
    ctx.fillStyle = rgba(PAL.amber, .25 + warm * .75); ctx.fillRect(cx - 5, cyy - 7, 10, 9); });
  setCleanup(() => { stop(); ambStop(); }); paint();
});

/* get outside: tick the walk and the day breaks over the ridge; check on a neighbour and their window lights */
route(/^wellbeing\/calm\/outside$/, async () => {
  const st = store.get("outside", {}), now = new Date(), d = today();
  const week = [...Array(7)].map((_, i) => { const x = new Date(now); x.setDate(now.getDate() - 6 + i); return [`${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, "0")}-${String(x.getDate()).padStart(2, "0")}`, x.toLocaleDateString(undefined, { weekday: "short" })]; });
  calmPage("outside", `${glass("ocv", 250, `<div class="hud tl" id="on"></div>`)}
   ${head()}
   <section class="ctl"><div class="week" id="ow">${week.map(([k, n]) => `<span class="${k === d ? "today" : ""}" data-k="${k}"><i></i><small>${k === d ? "Today" : n}</small></span>`).join("")}</div>
    <div class="checks"><button type="button" class="sw wide" role="switch" id="o1" data-f="w"><i></i><span>I got outside in daylight today</span></button><button type="button" class="sw wide" role="switch" id="o2" data-f="n"><i></i><span>I checked on a neighbour</span></button></div>${cueRow(["vib", "bell"])}</section>
   <p class="small">A short walk in daylight lifts mood and helps sleep. Check on a neighbour on the way. <a href="#/plan/neighbours">Your neighbours list</a></p>`);
  wireCues();
  let p = (st[d] || {}).w ? 1 : 0, nb = (st[d] || {}).n ? 1 : 0;
  const paint = () => { const t = st[d] || {}; $("#o1").setAttribute("aria-checked", String(!!t.w)); $("#o2").setAttribute("aria-checked", String(!!t.n));
    $$("#ow span").forEach(s => { const x = st[s.dataset.k] || {}; s.classList.toggle("on", !!x.w); s.classList.toggle("nb", !!x.n); });
    const n = week.filter(([k]) => (st[k] || {}).w).length; $("#on").textContent = `${n} of the last 7 days`; cap("", t.w ? "Done for today." : "Ten minutes is enough", t.w && !t.n ? "Pass a neighbour's door on the way back?" : ""); };
  $(".c-outside .checks").onclick = e => { const b = e.target.closest("[data-f]"); if (!b) return; st[d] = st[d] || {}; const v = st[d][b.dataset.f] = !st[d][b.dataset.f]; buzz(20); if (v) ring(b.dataset.f === "w" ? 294 : 392, b.dataset.f === "w" ? "bowl" : "crystal", .32);
    Object.keys(st).sort().slice(0, -60).forEach(k => delete st[k]); store.set("outside", st); paint(); };
  const stop = stage($("#ocv"), (ctx, w, h, t, dt) => { const m = motion(), T = st[d] || {}; p += ((T.w ? 1 : 0) - p) * (1 - Math.exp(-dt * .9)); nb += ((T.n ? 1 : 0) - nb) * (1 - Math.exp(-dt * 2));
    const sky = ctx.createLinearGradient(0, 0, 0, h); sky.addColorStop(0, css(mix([20, 28, 34], [46, 86, 104], p))); sky.addColorStop(1, css(mix([34, 44, 50], [150, 176, 150], p))); ctx.fillStyle = sky; ctx.fillRect(0, 0, w, h);
    ctx.globalAlpha = 1 - p; stars(ctx, w, h, 26, t, .5); ctx.globalAlpha = 1;
    const sx = w * lerp(.16, .7, p), sy = h * lerp(.62, .2, ease(p)), sg = ctx.createRadialGradient(sx, sy, 2, sx, sy, 70 + p * 40); sg.addColorStop(0, rgba(PAL.amber, .55)); sg.addColorStop(1, rgba(PAL.amber, 0)); ctx.fillStyle = sg; ctx.beginPath(); ctx.arc(sx, sy, 110, 0, TAU); ctx.fill();
    ctx.beginPath(); ctx.arc(sx, sy, 13 + p * 6, 0, TAU); ctx.fillStyle = css(mix(PAL.amber, PAL.bone, p * .4)); ctx.fill();
    for (let c = 0; c < 2; c++) { const cxx = ((t * 5 * m * (c + 1) + c * w * .55) % (w + 120)) - 60, cyy = h * (.2 + c * .14); ctx.fillStyle = rgba(PAL.bone, .06 + p * .2); ctx.beginPath(); ctx.ellipse(cxx, cyy, 34, 9, 0, 0, TAU); ctx.ellipse(cxx + 20, cyy - 6, 22, 9, 0, 0, TAU); ctx.fill(); }
    const far = u => h * .6 - Math.sin(u * Math.PI * 2.1 + 1.2) * h * .06; ctx.beginPath(); ctx.moveTo(0, h); for (let i = 0; i <= 50; i++) ctx.lineTo(i / 50 * w, far(i / 50)); ctx.lineTo(w, h); ctx.closePath(); ctx.fillStyle = css(mix([26, 35, 40], [70, 108, 96], p)); ctx.fill();
    const ridge = u => h * .72 - Math.sin(u * Math.PI * 1.3 + .3) * h * .13; ctx.beginPath(); ctx.moveTo(0, h); for (let i = 0; i <= 50; i++) ctx.lineTo(i / 50 * w, ridge(i / 50)); ctx.lineTo(w, h); ctx.closePath(); ctx.fillStyle = css(mix([18, 25, 29], [38, 66, 54], p)); ctx.fill();
    ctx.beginPath(); for (let i = 0; i <= 50; i++) { const u = lerp(.1, .76, i / 50); i ? ctx.lineTo(u * w, ridge(u) + 3) : ctx.moveTo(u * w, ridge(u) + 3); } ctx.setLineDash([2, 5]); ctx.strokeStyle = rgba(PAL.bone, .22 + p * .2); ctx.lineWidth = 1.2; ctx.stroke(); ctx.setLineDash([]);
    const hx = w * .78, hy = ridge(.78); if (nb > .05) { const bg = ctx.createRadialGradient(hx, hy - 8, 1, hx, hy - 8, 34 * nb); bg.addColorStop(0, rgba(PAL.terra, .6 * nb)); bg.addColorStop(1, rgba(PAL.terra, 0)); ctx.fillStyle = bg; ctx.beginPath(); ctx.arc(hx, hy - 8, 34, 0, TAU); ctx.fill(); }
    ctx.fillStyle = "#141b20"; ctx.fillRect(hx - 13, hy - 14, 26, 15); ctx.beginPath(); ctx.moveTo(hx - 17, hy - 14); ctx.lineTo(hx, hy - 27); ctx.lineTo(hx + 17, hy - 14); ctx.closePath(); ctx.fill(); ctx.fillRect(hx + 6, hy - 27, 4, 8);
    ctx.fillStyle = rgba(mix(PAL.muted, PAL.amber, nb), .3 + nb * .7); ctx.fillRect(hx - 4, hy - 10, 7, 7);
    if (nb > .3) for (let k = 0; k < 3; k++) { const u = (t * .25 + k / 3) % 1; ctx.beginPath(); ctx.arc(hx + 8 + Math.sin(u * 5 + k) * 4 * m, hy - 28 - u * 24, 2 + u * 4, 0, TAU); ctx.fillStyle = rgba(PAL.bone, (1 - u) * .25 * nb); ctx.fill(); }
    const wu = lerp(.12, .72, ease(p)), wx = wu * w, wy = ridge(wu), bob = Math.abs(Math.sin(t * 6)) * 2 * (p > .02 && p < .98 ? 1 : 0) * m;
    ctx.strokeStyle = css(PAL.bone); ctx.lineWidth = 2; ctx.lineCap = "round"; ctx.beginPath(); ctx.moveTo(wx, wy - 4); ctx.lineTo(wx, wy - 13 - bob); ctx.stroke(); ctx.beginPath(); ctx.arc(wx, wy - 17 - bob, 3.4, 0, TAU); ctx.fillStyle = css(PAL.bone); ctx.fill(); });
  setCleanup(stop); paint();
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

/* =====================================================================================================
   KIT DATES – the orbit at the top of the kit page: everything you look after, by how soon it's due
   ===================================================================================================== */
let kitStop = null, kitPulse = -9, kitNow = 0, kitSeen = "";
window.RAH_KIT = (canvas, items) => { if (kitStop) kitStop(); if (!canvas) return;
  const sig = items.map(k => k.c || "").join("|"); if (kitSeen && sig !== kitSeen) kitPulse = kitNow; kitSeen = sig;
  const t0 = new Date(today() + "T00:00").getTime(), days = k => k.d ? Math.round((new Date(k.d + "T00:00").getTime() - t0) / 864e5) : null;
  kitStop = stage(canvas, (ctx, w, h, t) => { kitNow = t; const cx = w / 2, cy = h / 2, R = Math.min(w * .44, h * .36), m = motion(), sweep = t * .5 * m, pu = clamp((t - kitPulse) / 1.3, 0, 1);
    [[.5, PAL.terra, .3], [1, PAL.sage, .22]].forEach(([f, c, a]) => { ctx.beginPath(); ctx.arc(cx, cy, R * f, 0, TAU); ctx.strokeStyle = rgba(c, a); ctx.lineWidth = 1.1; ctx.setLineDash(f === 1 ? [] : [3, 5]); ctx.stroke(); ctx.setLineDash([]); });
    const sg = ctx.createConicGradient ? ctx.createConicGradient(sweep, cx, cy) : null; if (sg) { sg.addColorStop(0, rgba(PAL.sage, 0)); sg.addColorStop(.85, rgba(PAL.sage, 0)); sg.addColorStop(1, rgba(PAL.sage, .2)); ctx.fillStyle = sg; ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fill(); }
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(sweep) * R, cy + Math.sin(sweep) * R); ctx.strokeStyle = rgba(PAL.sage, .55); ctx.lineWidth = 1.3; ctx.stroke();
    if (pu < 1) { ctx.beginPath(); ctx.arc(cx, cy, R * ease(pu), 0, TAU); ctx.strokeStyle = rgba(PAL.seafoam, (1 - pu) * .8); ctx.lineWidth = 2.2; ctx.stroke(); }
    let over = 0, soon = 0;
    items.forEach((k, i) => { const d = days(k), a = hash1(i * 1.7 + (k.n || "").length) * TAU + t * .05 * m * (i % 2 ? 1 : -1), isOver = d != null && d < 0, isSoon = d != null && d >= 0 && d <= 60; if (isOver) over++; else if (isSoon) soon++;
      const r = R * (d == null ? 1 : isOver ? .22 + hash1(i) * .12 : isSoon ? lerp(.38, .62, d / 60) : lerp(.78, 1, clamp((d - 60) / 300, 0, 1))), x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r, col = d == null ? PAL.muted : isOver ? PAL.coral : isSoon ? PAL.amber : PAL.sage;
      if (isOver) { ctx.beginPath(); ctx.arc(x, y, 8 + Math.sin(t * 4 + i) * 2 * m, 0, TAU); ctx.strokeStyle = rgba(PAL.coral, .55); ctx.lineWidth = 1.2; ctx.stroke(); }
      const da = ((sweep - a) % TAU + TAU) % TAU, hot = da < .5 ? 1 - da / .5 : 0; ctx.beginPath(); ctx.arc(x, y, 3.6 + hot * 2, 0, TAU); ctx.fillStyle = rgba(col, d == null ? .5 : .95); ctx.fill(); });
    ctx.fillStyle = css(over ? PAL.coral : soon ? PAL.amber : PAL.seafoam); ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.font = "800 22px system-ui, sans-serif"; ctx.fillText(String(over || soon || items.length), cx, cy - 4);
    ctx.fillStyle = rgba(PAL.bone, .8); ctx.font = "600 10px system-ui, sans-serif"; ctx.fillText(over ? "overdue" : soon ? "due soon" : items.length ? "all in date" : "no items", cx, cy + 14); });
};
};
