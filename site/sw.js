/* Ready at Home service worker. VERSION is rewritten by handbook/export_web.py on every export. */
const VERSION = "7cefcfbafa";
const CORE = "rah-core-" + VERSION;
const RUNTIME = "rah-runtime";
const PDF = "rah-pdf";
const GUIDES = "rah-guides";
/* The Irish edition is precached. export_web.py lists its handbook data at the legacy paths (/data/volumes.json,
   /data/vol/NN.json, /data/numbers.json); the app reads /data/ie/..., so those entries are precached at their
   /data/ie/ path instead. Other editions are cached at runtime, the first time they're used. */
const LEGACY_DATA = /^\/data\/(volumes\.json|numbers\.json|vol\/\d+\.json)$/;
const EXTRA = ["/data/countries.json", "/assets/edition.js"];

self.addEventListener("install", e => {
  e.waitUntil((async () => {
    const c = await caches.open(CORE);
    const list = await (await fetch("/data/precache.json", { cache: "no-store" })).json();
    const files = [...new Set(list.map(p => LEGACY_DATA.test(p) ? p.replace("/data/", "/data/ie/") : p).concat(EXTRA))];
    await c.addAll(files);
    self.skipWaiting();
  })());
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith("rah-core-") && k !== CORE) await caches.delete(k);
    await self.clients.claim();
  })());
});

/* The same Irish file at its other path (/data/ie/x <-> /data/x, /pdf/ie/x <-> /pdf/x), for offline fallbacks:
   copies saved before editions existed live at the legacy paths. */
const twin = p => {
  let m = p.match(/^\/(data|pdf)\/ie\/(.+)$/);
  if (m) return `/${m[1]}/${m[2]}`;
  m = p.match(/^\/data\/(volumes\.json|numbers\.json|vol\/\d+\.json)$/) || p.match(/^\/pdf\/([^/]+\.pdf)$/);
  return m ? p.replace(/^\/(data|pdf)\//, "/$1/ie/") : null;
};

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // pdf.js from cdnjs: cache first
  if (url.hostname === "cdnjs.cloudflare.com") {
    e.respondWith(caches.open(RUNTIME).then(async c => (await c.match(req)) || fetch(req).then(r => { if (r.ok) c.put(req, r.clone()); return r; })));
    return;
  }
  if (url.origin !== location.origin) return;
  if (url.pathname.startsWith("/api/")) return;     // country check etc.: network only, never cached
  // Animated guides (/guides/*.mp4): cache on first play, and answer Range requests from the cached file (Safari needs this)
  if (url.pathname.startsWith("/guides/") && url.pathname.endsWith(".mp4")) {
    e.respondWith((async () => {
      const c = await caches.open(GUIDES);
      let full = await c.match(url.pathname);
      if (!full) {
        try { const r = await fetch(url.pathname); if (!r.ok) return r; await c.put(url.pathname, r.clone()); full = r; }
        catch (err) { return new Response("Offline", { status: 503 }); }
      }
      const range = req.headers.get("range");
      if (!range) return full;
      const buf = await full.arrayBuffer(), m = /bytes=(\d*)-(\d*)/.exec(range);
      const start = m && m[1] ? +m[1] : 0, end = m && m[2] ? Math.min(+m[2], buf.byteLength - 1) : buf.byteLength - 1;
      return new Response(buf.slice(start, end + 1), { status: 206, headers: { "Content-Type": "video/mp4", "Content-Length": end - start + 1, "Content-Range": `bytes ${start}-${end}/${buf.byteLength}` } });
    })());
    return;
  }
  // PDFs (any edition): cache on first view or download, serve from cache after that
  if (url.pathname.startsWith("/pdf/")) {
    e.respondWith((async () => {
      const c = await caches.open(PDF);
      const hit = await c.match(url.pathname);
      if (hit) return hit;
      try {
        const r = await fetch(req);
        if (r.ok && r.status === 200) c.put(url.pathname, r.clone());
        return r;
      } catch (err) {
        const t = twin(url.pathname), alt = t && await c.match(t);
        if (alt) return alt;
        throw err;
      }
    })());
    return;
  }
  // Everything else (including each edition's /data/<cc>/ files): serve from cache, refresh in the background
  e.respondWith((async () => {
    const key = req.mode === "navigate" ? (url.pathname.startsWith("/app") ? "/app/" : url.pathname === "/privacy" ? "/privacy.html" : url.pathname) : req;
    const hit = await caches.match(key, { ignoreSearch: true });
    const net = fetch(req).then(async r => {
      if (r.ok && r.type === "basic") { const c = await caches.open(RUNTIME); c.put(key, r.clone()); }
      return r;
    }).catch(() => null);
    if (hit) { e.waitUntil(net); return hit; }
    const r = await net;
    if (r) return r;
    const t = twin(url.pathname), alt = t && await caches.match(t, { ignoreSearch: true });
    return alt || (req.mode === "navigate" && await caches.match("/app/")) || new Response("Offline", { status: 503 });
  })());
});
