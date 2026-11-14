# Running Ready at Home on your own machine

## 1. This computer only

```bash
python scripts/serve.py                 # http://localhost:8080
```

`localhost` counts as a secure context, so the app can be **installed** (Chrome/Edge: install icon in the address bar)
and caches itself for offline use after the first visit.

## 2. Your phone or tablet on your home Wi-Fi

```bash
python scripts/serve.py --lan           # prints http://192.168.x.x:8080
```

Open that address on the phone. Plain `http://` on a network address lets you **read everything and open the PDFs**,
but browsers will not register the offline service worker or offer "Add to home screen" without HTTPS.
To get the full installable app on a phone, serve over HTTPS:

1. Install [mkcert](https://github.com/FiloSottile/mkcert) on the computer, run `mkcert -install`, then
   `mkcert 192.168.1.50` (use your computer's LAN address). That makes `192.168.1.50.pem` and `192.168.1.50-key.pem`.
2. Install mkcert's root certificate on the phone (see mkcert's README) so it trusts the certificate.
3. `python scripts/serve.py --lan --https 192.168.1.50.pem 192.168.1.50-key.pem`
4. Open `https://192.168.1.50:8080/` on the phone and add it to the home screen.

Keep the `.pem` files out of the repo (they are git-ignored).

## 3. A home server (Raspberry Pi, mini PC, old laptop)

The site is plain static files: any web server works (nginx, Caddy, `python scripts/serve.py --lan`).
Point it at the `site/` folder. For a fully offline household library, pair it with
[Kiwix-serve](https://github.com/kiwix/kiwix-tools) or [Project NOMAD](https://github.com/crosstalk-solutions/project-nomad)
(both are in the app's Library with sizes and install steps), and give the server a fixed address in your router.

Test it with the internet disconnected, and again after a power cut: a Pi that needs a screen to boot is not a plan.

## 4. No server at all

Copy `site/pdf/<cc>/` to a USB stick or SD card. Every volume, the four cards and the workbook are ordinary PDFs.

## Updating

```bash
git pull
```

If you rebuild the handbooks yourself, `export_web.py` bumps the service-worker version so installed copies refresh.

## Privacy

The server reads files from `site/` and nothing else. The app stores your household plan, kit dates and settings in
your own browser's local storage. There is no analytics code and no call to any external server. Only the links you tap
(for example to download Kiwix or Organic Maps) leave your device.
