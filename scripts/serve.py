#!/usr/bin/env python3
"""Serve the Ready at Home site on your own machine. No dependencies, no build step.

  python scripts/serve.py              # http://localhost:8080  (this computer only)
  python scripts/serve.py --lan        # also reachable from phones/tablets on your home Wi-Fi
  python scripts/serve.py --port 9000
  python scripts/serve.py --https cert.pem key.pem --lan   # for installing the app on phones (see docs/RUNNING-LOCALLY.md)

Nothing is sent anywhere. The server only reads files from ./site.
"""
import argparse, http.server, os, socket, ssl, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site")


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".webmanifest": "application/manifest+json", ".json": "application/json",
                      ".js": "text/javascript", ".pdf": "application/pdf", ".svg": "image/svg+xml"}

    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def translate_path(self, path):
        if path.split("?")[0].rstrip("/") == "/privacy":      # same rewrite the hosted site uses
            path = "/privacy.html"
        return super().translate_path(path)

    def end_headers(self):
        p = self.path.split("?")[0]
        if p.endswith("sw.js") or p.startswith("/data/"):
            self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()

    def log_message(self, fmt, *args):
        if os.environ.get("RAH_QUIET") != "1":
            super().log_message(fmt, *args)


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))     # no packet is sent; this just picks the outgoing interface
        return s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--lan", action="store_true", help="listen on all interfaces so other devices on your network can open it")
    ap.add_argument("--https", nargs=2, metavar=("CERT", "KEY"), help="serve over HTTPS with your own certificate")
    a = ap.parse_args()
    if not os.path.isfile(os.path.join(ROOT, "index.html")):
        sys.exit("site/index.html not found. Run this from a full clone of the repository.")
    host = "0.0.0.0" if a.lan else "127.0.0.1"
    srv = http.server.ThreadingHTTPServer((host, a.port), Handler)
    scheme = "http"
    if a.https:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(*a.https)
        srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
        scheme = "https"
    print(f"Ready at Home (local edition)\n  This computer:  {scheme}://localhost:{a.port}/")
    if a.lan:
        ip = lan_ip()
        if ip:
            print(f"  Other devices:  {scheme}://{ip}:{a.port}/   (same Wi-Fi/router)")
        if scheme == "http":
            print("  Note: phones only allow 'install app' and offline caching on https:// or localhost.\n"
                  "        Over plain http you can still read everything and open the PDFs. See docs/RUNNING-LOCALLY.md.")
    print("  Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
