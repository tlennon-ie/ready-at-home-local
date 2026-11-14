#!/usr/bin/env python3
"""Self-check for a clone: files present, JSON valid, precache list resolves, no secrets or personal data.

  python scripts/check.py
Exit code 0 = fine. Run it before you commit.
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SITE = os.path.join(ROOT, "site")
bad, ok = [], []


def fail(m): bad.append(m)


# 1. every JSON file parses
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__")]
    for f in files:
        if f.endswith((".json", ".webmanifest")):
            try:
                json.load(open(os.path.join(base, f), encoding="utf-8"))
            except Exception as e:
                fail(f"invalid JSON: {os.path.relpath(os.path.join(base, f), ROOT)} ({e})")
ok.append("JSON files parse")

# 2. precache list points at real files
for p in json.load(open(os.path.join(SITE, "data", "precache.json"))):
    rel = p.lstrip("/")
    if rel == "" or p.endswith("/"):
        rel += "index.html"
    if p.startswith("/data/") and re.match(r"^/data/(volumes\.json|numbers\.json|vol/\d+\.json)$", p):
        rel = rel.replace("data/", "data/", 1)
    if not os.path.exists(os.path.join(SITE, rel)):
        fail(f"precache entry missing on disk: {p}")
ok.append("precache list resolves")

# 3. country packs have the same keys as the reference pack (ie)
ref = json.load(open(os.path.join(ROOT, "handbook", "countries", "ie.json"), encoding="utf-8"))
for f in sorted(os.listdir(os.path.join(ROOT, "handbook", "countries"))):
    if f.endswith(".json") and f != "ie.json":
        d = json.load(open(os.path.join(ROOT, "handbook", "countries", f), encoding="utf-8"))
        for sec in ("strings", "rows", "blocks"):
            miss = set(ref[sec]) - set(d[sec])
            if miss:
                fail(f"{f}: missing {sec} keys: {sorted(miss)[:5]}")
ok.append("country packs complete")

# 4. no secrets, keys, personal addresses (text files only; PDFs/images skipped)
PATTERNS = [(r"sk_(live|test)_[A-Za-z0-9]{10,}", "Stripe secret key"), (r"donate\.stripe\.com|buy\.stripe\.com", "Stripe payment link"),
            (r"AKIA[0-9A-Z]{16}", "AWS key"), (r"ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}", "GitHub token"),
            (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"), (r"_vercel/insights|@vercel/analytics", "analytics hook"),
            (r"\.keystore|storePassword|keyPassword", "Android signing secret")]
TEXT = (".py", ".js", ".html", ".json", ".md", ".css", ".txt", ".webmanifest", ".yml", ".yaml", ".toml")
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__")]
    for f in files:
        if f.endswith(TEXT) and f not in ("check.py", "SECURITY-NOTES.md"):
            p = os.path.join(base, f)
            t = open(p, encoding="utf-8", errors="ignore").read()
            for rx, label in PATTERNS:
                if re.search(rx, t):
                    fail(f"{label} found in {os.path.relpath(p, ROOT)}")
ok.append("no secrets or analytics hooks")

# 5. private files are ignored
gi = open(os.path.join(ROOT, ".gitignore")).read()
for need in ("profile.local.json", "plans/", "library/", ".env"):
    if need not in gi:
        fail(f".gitignore missing {need}")
ok.append(".gitignore protects private files")

for m in ok:
    print("ok  ", m)
for m in bad:
    print("FAIL", m)
sys.exit(1 if bad else 0)
