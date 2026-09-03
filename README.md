# MetaGO — End-to-End Analytics Dashboard (April 2026)

A single-file HTML analytics dashboard combining Microsoft Clarity (behavioural), Mixpanel (funnel), and CRM (payer & member profiles) for MetaGO's landing pages.

## Deploy

This is a static site. Push to a Vercel-linked git remote and it ships as-is — Vercel auto-detects `index.html`.

```bash
git push origin main
```

No build step, no dependencies. The dashboard is a single ~5.7 MB HTML file with all CSS, JavaScript, base64 screenshots, and Chart.js init inline (Chart.js itself is loaded from cdnjs).

## Updating the data

The HTML is generated from a Python build pipeline that lives outside this folder. To rebuild after a data drop:

1. Re-run `gen.py` in the build folder
2. Copy the fresh `metago-dashboard-april.html` over `deploy/index.html`
3. Re-inject the SSO gate: `python3 auth/inject_sso.py index.html`
4. Commit and push

## Structure

- `index.html` — the dashboard (single self-contained file)
- `auth/sso-gate.html` — the SSO gate injected into `index.html`
- `auth/inject_sso.py` — injects/refreshes that gate (idempotent)
- `.npmrc` — points npm at the private MetaGo registry
- `vercel.json` — caching and security headers
- `.gitignore` — standard exclusions

## SSO

The dashboard is gated by the MetaGo Central Auth Service (`auth.metago.health`).
On load it calls `POST /v1/auth/authorize` with the SSO cookie; a `401
login_required` bounces the user to `/login`, and a success mints a short-lived
access token that is kept in memory and silently refreshed at 80% of its
lifetime.

No npm dependency — it is plain `fetch` against the documented endpoints.
`@metago-health/auth-web` is the auth service itself and `@metago-health/auth-node`
is a backend token verifier; neither ships browser code.

**The gate lives in `auth/sso-gate.html`, not in `index.html`.** Edit it there and
re-run the injector — `gen.py` rewrites `index.html` from scratch and will drop
any changes made directly inside it.

```bash
python3 auth/inject_sso.py index.html            # uses client_id "metago-dashboard"
METAGO_CLIENT_ID=other python3 auth/inject_sso.py index.html   # override
```

### Limitation

This is a client-side gate: it controls what *renders*, not what is *served*.
Vercel still returns the full 5.7 MB `index.html` — CRM data included — to any
unauthenticated `curl`. Enforcing access properly requires checking the token
before the file is served, via Vercel middleware using
`@metago-health/auth-node` (`createTokenVerifier`, `audience` = this app's
client id).
