#!/usr/bin/env python3
"""Inject the MetaGo SSO gate into the generated dashboard HTML.

The dashboard is regenerated wholesale by gen.py, which would otherwise wipe
the auth code on every data drop. Run this after each rebuild -- or import
inject() and call it at the end of gen.py.

    python3 auth/inject_sso.py index.html

Idempotent: re-running replaces the existing gate rather than stacking copies.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GATE_PATH = os.path.join(HERE, "sso-gate.html")

# This app's client id, as registered with the auth service at
# auth.metago.health. Override per-environment with METAGO_CLIENT_ID.
CLIENT_ID = os.environ.get("METAGO_CLIENT_ID", "metago-dashboard")

START = "<!-- ─── METAGO SSO GATE"
END = "<!-- ─── END METAGO SSO GATE ──────────────────────────────────────────── -->"
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.DOTALL)
BODY_RE = re.compile(r"(<body[^>]*>)", re.IGNORECASE)


def inject(html_path, client_id=CLIENT_ID):
    with open(GATE_PATH, encoding="utf-8") as fh:
        gate = fh.read().replace("__METAGO_CLIENT_ID__", client_id)

    with open(html_path, encoding="utf-8") as fh:
        html = fh.read()

    existing = bool(BLOCK_RE.search(html))
    if existing:
        html = BLOCK_RE.sub(lambda _: gate, html, count=1)
    else:
        if not BODY_RE.search(html):
            raise SystemExit("error: no <body> tag found in %s" % html_path)
        html = BODY_RE.sub(lambda m: m.group(1) + "\n" + gate, html, count=1)

    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(html)

    print("%s SSO gate in %s (client_id=%s)"
          % ("replaced" if existing else "injected", html_path, client_id))


if __name__ == "__main__":
    inject(sys.argv[1] if len(sys.argv) > 1 else "index.html")
