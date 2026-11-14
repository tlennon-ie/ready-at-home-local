/* Ready at Home – country editions. Shared by the landing page (/) and the app (/app/). Plain JS, no build step.

   Which edition a visitor sees, in order:
     1. the choice saved on this device (localStorage "rah-country", plus "rah-nation" for the UK nations)
     2. the country Vercel reports for this visit (/api/country, nothing stored or logged), if that edition is ready;
        if it isn't ready yet: Ireland, with a one-time "coming soon" note
     3. the browser's languages (navigator.languages)
     4. Ireland
   Offline, only 1 and 4 are used. Detection never holds up the page: it times out after 1.5 s.

   window.RAH_EDITION exposes: current(), resolve(), countries(), set(code, nation), openPicker(), label(e),
   data(code), pdf(code), mountNote(note, parent, before). Changing the edition fires a "rah:edition" event on window. */
(function () {
  "use strict";
  var DEF = "ie";
  var FALLBACK = [{ code: "ie", name: "Ireland", ready: true }];
  var TIMEOUT = 1500;
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var get = function (k) { try { var v = localStorage.getItem("rah-" + k); return v ? JSON.parse(v) : null; } catch (e) { return null; } };
  var put = function (k, v) { try { if (v == null) localStorage.removeItem("rah-" + k); else localStorage.setItem("rah-" + k, JSON.stringify(v)); } catch (e) {} };
  var ses = function (k, v) { try { if (arguments.length > 1) sessionStorage.setItem("rah-" + k, JSON.stringify(v)); else { var x = sessionStorage.getItem("rah-" + k); return x ? JSON.parse(x) : null; } } catch (e) { return null; } };
  var isCode = function (c) { return typeof c === "string" && /^[a-z]{2}$/.test(c); };

  /* ---------- the list of countries ---------- */
  var list = null, listP = null, listLive = false;
  function countries() {
    if (list) return Promise.resolve(list);
    if (listP) return listP;
    listP = fetch("/data/countries.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (a) {
        a = (Array.isArray(a) ? a : []).filter(function (x) { return x && isCode(x.code) && x.name; });
        if (!a.some(function (x) { return x.code === DEF; })) a.unshift(FALLBACK[0]);
        listLive = true;
        return (list = a);
      })
      .catch(function () { listP = null; return FALLBACK; });
    return listP;
  }
  var find = function (code) { return (list || FALLBACK).filter(function (x) { return x.code === code; })[0] || null; };
  var nameOf = function (code) { var e = find(code); return e ? e.name : code === DEF ? "Ireland" : code.toUpperCase(); };

  /* ---------- the current edition ---------- */
  var cur = null;
  function make(code, nation, extra) {
    var e = { code: code, name: nameOf(code), nation: null };
    var c = find(code);
    if (nation && c && c.nations && c.nations.indexOf(nation) >= 0) e.nation = nation;
    else if (nation && !list) e.nation = String(nation);
    for (var k in extra || {}) e[k] = extra[k];
    return e;
  }
  /* What to show right now, without waiting: the saved choice, else Ireland. */
  function current() {
    if (cur) return cur;
    var c = get("country");
    return make(isCode(c) ? c : DEF, isCode(c) ? get("nation") : null, { source: isCode(c) ? "saved" : "default" });
  }
  function label(e) { e = e || current(); return e.name + (e.nation ? " (" + e.nation + ")" : ""); }

  /* ---------- detection ---------- */
  /* Vercel's x-vercel-ip-country is ISO 3166-1; the UK is GB. */
  var fromIP = function (c) { c = String(c || "").toLowerCase(); return c === "uk" ? "gb" : isCode(c) ? c : null; };
  function fromLanguages() {
    var langs = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""]);
    for (var i = 0; i < langs.length; i++) {
      var l = String(langs[i] || "").toLowerCase(), p = l.split("-")[0], r = l.split("-")[1] || "", cc = null;
      if (l === "en-gb" || l === "en-uk") cc = "gb";
      else if (r === "ch" && (p === "de" || p === "fr" || p === "it")) cc = "ch";
      else if (l === "de-at") cc = "at";
      else if (p === "en") cc = "ie";
      else if (["fr", "de", "pl", "nl", "es", "pt"].indexOf(p) >= 0) cc = p;
      var e = cc && find(cc);
      if (e && e.ready) return cc;
    }
    return null;
  }
  function askServer() {
    if (!window.fetch) return Promise.resolve(null);
    var ctl = window.AbortController ? new AbortController() : null;
    var timer;
    var timeout = new Promise(function (res) { timer = setTimeout(function () { if (ctl) ctl.abort(); res(null); }, TIMEOUT); });
    var req = Promise.resolve(null) /* local edition: no server-side country lookup; falls back to browser language */
     ||fetch("/api/country", { cache: "no-store", credentials: "omit", signal: ctl ? ctl.signal : undefined })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { return j && typeof j.country === "string" ? j.country : null; })
      .catch(function () { return null; });
    return Promise.race([req, timeout]).then(function (v) { clearTimeout(timer); return v; });
  }

  var resolveP = null;
  /* Settle which edition to use. Resolves to the edition, with .note = {code, name} when the visitor's own
     country isn't ready yet (and they haven't dismissed that note before). */
  function resolve() {
    if (resolveP) return resolveP;
    resolveP = countries().then(function () {
      var saved = get("country");
      if (isCode(saved)) {
        var s = find(saved);
        // a saved edition that has been withdrawn falls back to Ireland (the choice is kept for when it returns)
        cur = (s && !s.ready && listLive) ? make(DEF, null, { source: "default" }) : make(saved, get("nation"), { source: "saved" });
        return cur;
      }
      if (navigator.onLine === false) return (cur = make(DEF, null, { source: "offline" }));
      var cached = ses("detected");
      var ask = cached && "country" in cached ? Promise.resolve(cached.country) : askServer().then(function (c) { ses("detected", { country: c }); return c; });
      return ask.then(function (raw) {
        var cc = fromIP(raw), e = cc && find(cc);
        if (e && e.ready) {
          put("country", cc);                      // keep it, so the same edition opens offline
          return (cur = make(cc, null, { source: "detected" }));
        }
        if (e && !e.ready) {
          var seen = get("country-note") || [];
          cur = make(DEF, null, { source: "detected-not-ready" });
          if (seen.indexOf(cc) < 0) cur.note = { code: cc, name: e.name };
          return cur;
        }
        var l = fromLanguages();
        return (cur = make(l || DEF, null, { source: l ? "language" : "default" }));
      });
    }).catch(function () { return (cur = make(DEF, null, { source: "default" })); });
    return resolveP;
  }

  function set(code, nation) {
    if (!isCode(code)) return;
    put("country", code);
    put("nation", nation || null);
    var old = current();
    cur = make(code, nation, { source: "saved" });
    resolveP = Promise.resolve(cur);
    document.querySelectorAll(".ednote").forEach(function (n) { n.remove(); });
    try { window.dispatchEvent(new CustomEvent("rah:edition", { detail: { edition: cur, previous: old } })); } catch (e) {}
  }

  /* ---------- "coming soon" note ---------- */
  function mountNote(note, parent, before) {
    if (!note || !parent || document.querySelector(".ednote")) return null;
    var el = document.createElement("div");
    el.className = "ednote";
    el.setAttribute("role", "status");
    el.innerHTML = '<p>The ' + esc(note.name) + ' edition is coming soon. You\'re seeing the Irish edition for now.</p>' +
      '<button type="button" class="ghost small" aria-label="Dismiss this note">&#10005;</button>';
    el.querySelector("button").onclick = function () {
      var seen = get("country-note") || [];
      if (seen.indexOf(note.code) < 0) seen.push(note.code);
      put("country-note", seen);
      el.remove();
    };
    parent.insertBefore(el, before || null);
    return el;
  }

  /* ---------- country picker ---------- */
  var dlg = null;
  function openPicker(opener) {
    return countries().then(function (all) {
      var e = current();
      if (!dlg) {
        dlg = document.createElement("dialog");
        dlg.className = "modal ccpick";
        dlg.setAttribute("aria-labelledby", "ccpick-t");
        document.body.appendChild(dlg);
        dlg.addEventListener("click", function (ev) { if (ev.target === dlg) dlg.close(); });
        dlg.addEventListener("close", function () { document.documentElement.classList.remove("modal-open"); if (dlg._opener && dlg._opener.focus) dlg._opener.focus(); });
      }
      dlg._opener = opener || document.activeElement;
      var opts = all.map(function (c) {
        var on = c.code === e.code;
        return '<li><label class="ccopt' + (c.ready ? "" : " soon") + '"><input type="radio" name="cc" value="' + esc(c.code) + '"' +
          (on ? " checked" : "") + (c.ready ? "" : " disabled") + '><span class="ccn">' + esc(c.name) + '</span>' +
          '<span class="ccc">' + (c.ready ? esc(c.code.toUpperCase()) : "Coming soon") + '</span></label></li>';
      }).join("");
      dlg.innerHTML = '<form method="dialog" class="modal-in">' +
        '<div class="modal-head"><h2 id="ccpick-t">Choose your country</h2><button type="button" class="ghost small" data-close aria-label="Close">&#10005;</button></div>' +
        '<p class="small">Each edition has its own emergency numbers, organisations and local advice. Your choice is saved on this device only.</p>' +
        '<fieldset class="cclist"><legend class="sr">Country edition</legend><ul>' + opts + '</ul></fieldset>' +
        '<fieldset class="ccnations" hidden><legend>Which nation?</legend><div class="chips"></div></fieldset>' +
        '<div class="chips ccacts"><button type="submit" value="save">Use this edition</button><button type="button" class="ghost" data-close>Cancel</button></div></form>';
      var form = dlg.querySelector("form"), nat = dlg.querySelector(".ccnations");
      function showNations() {
        var r = form.querySelector('input[name="cc"]:checked'), c = r && find(r.value);
        var ns = c && c.ready && c.nations && c.nations.length ? c.nations : null;
        nat.hidden = !ns;
        if (!ns) { nat.querySelector(".chips").innerHTML = ""; return; }
        var pick = c.code === e.code ? e.nation : null;
        nat.querySelector(".chips").innerHTML = ns.concat([""]).map(function (n) {
          return '<label class="ccopt nat"><input type="radio" name="nation" value="' + esc(n) + '"' + ((pick || "") === n ? " checked" : "") + '><span class="ccn">' + (n ? esc(n) : "Not sure") + '</span></label>';
        }).join("");
      }
      form.addEventListener("change", function (ev) { if (ev.target.name === "cc") showNations(); });
      showNations();
      dlg.querySelectorAll("[data-close]").forEach(function (b) { b.onclick = function () { dlg.close(); }; });
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var r = form.querySelector('input[name="cc"]:checked'), n = form.querySelector('input[name="nation"]:checked');
        dlg.close();
        if (!r) return;
        var nation = n && n.value ? n.value : null;
        if (r.value !== e.code || nation !== (e.nation || null)) set(r.value, nation);
      });
      if (!dlg.open) { dlg.showModal(); document.documentElement.classList.add("modal-open"); }
      var first = form.querySelector('input[name="cc"]:checked') || form.querySelector('input[name="cc"]:not([disabled])');
      if (first) first.focus();
    });
  }

  window.RAH_EDITION = {
    current: current, resolve: resolve, countries: countries, set: set, openPicker: openPicker, label: label,
    mountNote: mountNote, find: find,
    data: function (code) { return "/data/" + (code || current().code) + "/"; },
    pdf: function (code) { return "/pdf/" + (code || current().code) + "/"; }
  };
})();
