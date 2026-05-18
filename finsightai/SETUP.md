# FinsightAI — Deployment Guide

A production-ready, AdSense-compliant, SEO-optimized frontend for **finsightai.online**, designed to work with your existing Flask backend on AWS Elastic Beanstalk.

---

## 📦 What's in this archive

```
finsightai/
├── index.html              Homepage
├── analyzer.html           Main analyzer tool
├── markets.html            All-asset browser
├── crypto.html             Crypto landing page
├── about.html              About / E-E-A-T page
├── contact.html            Contact form
├── privacy.html            Privacy policy (AdSense-compliant)
├── disclaimer.html         Financial disclaimer (YMYL-compliant)
├── terms.html              Terms of use
├── robots.txt              Crawler directives
├── ads.txt                 AdSense verification
├── sitemap.xml             138 URLs for Google
│
├── assets/
│   ├── style.css           Complete design system
│   ├── app.js              API client + asset catalog
│   └── partials.js         Shared nav/footer
│
├── stocks/                 109 per-stock SEO landing pages
├── crypto-coins/           14 per-coin SEO landing pages
├── blog/                   6 long-form articles
│
├── app.py                  Your updated Flask backend
├── cloudflare-worker.js    The HTTPS proxy worker (CRITICAL)
└── generate_pages.py       Regenerate per-stock pages if needed
```

---

## 🚀 Deployment — 6 steps

### Step 1 — Deploy the Cloudflare Worker (fixes "Failed to fetch")

Your AWS backend runs on HTTP. Hostinger serves HTTPS. Browsers block this combination — that's the entire root cause of the "Failed to fetch" errors. The Cloudflare Worker is a free HTTPS proxy that fixes this.

1. Go to https://workers.cloudflare.com and sign up (free).
2. Dashboard → **Workers & Pages** → **Create** → **Hello World**.
3. Name it something like `finsightai-proxy`.
4. Click **Edit Code** → delete the boilerplate → paste the entire contents of `cloudflare-worker.js`.
5. Click **Save and Deploy**.
6. Copy the URL it gives you, for example:
   ```
   https://finsightai-proxy.your-name.workers.dev
   ```

**Test it works:** open `https://finsightai-proxy.your-name.workers.dev/api/health` in your browser. You should see `{"status":"ok"}` or similar JSON.

### Step 2 — Wire the Worker URL into the frontend

Open `assets/app.js`, find line ~12:
```js
const API_BASE = "https://finsightai-proxy.YOUR-CF-NAME.workers.dev";
```
Replace with your actual Worker URL from Step 1.

### Step 3 — Update the backend's CORS

Open `app.py`, find the CORS block (~line 19) and add your Worker URL:
```python
CORS(app, origins=[
    "https://finsightai.online",
    "https://www.finsightai.online",
    "https://finsightai-proxy.your-name.workers.dev",   # ← add this
    "http://localhost",
    "http://127.0.0.1",
])
```
Redeploy `app.py` to AWS Elastic Beanstalk (`eb deploy` or upload via the EB console).

### Step 4 — Add your AdSense publisher ID

The AdSense placeholder `ca-pub-XXXXXXXXXXXXXXXX` appears in every HTML page. Replace it with your actual publisher ID (found in your AdSense dashboard).

**Quick way** — from the `finsightai/` folder, run:
```bash
# Linux/macOS
find . -name "*.html" -exec sed -i 's/ca-pub-XXXXXXXXXXXXXXXX/ca-pub-YOUR-REAL-ID/g' {} +

# Or open each HTML file and Find&Replace ca-pub-XXXXXXXXXXXXXXXX → your real ID
```

Also update `ads.txt`:
```
google.com, pub-YOUR-REAL-ID, DIRECT, f08c47fec0942fa0
```

For individual ad slots (`data-ad-slot="XXXXXXXXXX"`), create them in your AdSense dashboard and paste the slot IDs in. You can also just leave them as auto-ads for now and AdSense will fill them.

### Step 5 — Upload to Hostinger

1. Log into your Hostinger account → **hPanel** → **File Manager**.
2. Open `public_html/`.
3. **Delete the existing site** (back it up first if you want).
4. Upload **everything in this `finsightai/` folder** EXCEPT:
   - `app.py` (this stays on AWS)
   - `cloudflare-worker.js` (this is on Cloudflare)
   - `generate_pages.py` and `SETUP.md` (these are local-only)
5. Make sure `index.html` is at the root of `public_html/`.

Or zip the contents and upload the zip — Hostinger File Manager has a built-in extractor.

### Step 6 — Submit to Google

1. Visit https://search.google.com/search-console.
2. Add `finsightai.online` as a property (verify via DNS or HTML file).
3. Submit your sitemap: `https://finsightai.online/sitemap.xml`.
4. Request indexing on a few key pages: homepage, analyzer, a couple of stock pages, a couple of blog posts.

Google typically takes 2-14 days to start indexing. The blog articles and per-stock pages will drive the long-tail traffic.

---

## ✅ AdSense Application Checklist

Before applying:

- [x] Multiple substantive pages (you have 138 URLs)
- [x] Privacy policy (`privacy.html`) — visible in footer
- [x] Terms of use (`terms.html`) — visible in footer
- [x] Disclaimer (`disclaimer.html`) — YMYL-compliant, visible in footer
- [x] About page (`about.html`) — E-E-A-T signals
- [x] Contact page (`contact.html`) — real email
- [x] `ads.txt` at the root
- [x] Original long-form content (5 blog articles, ~9k chars each)
- [x] Working navigation between pages
- [x] HTTPS (Hostinger provides this automatically)
- [ ] **Domain age** — AdSense usually wants 30+ days of indexed content. If finsightai.online is brand new, expect a wait.
- [ ] **Traffic** — AdSense doesn't have a hard traffic minimum, but apply once you have some organic visits (Search Console will show this).

When you apply, AdSense will give you a verification code. Paste it into the `<head>` of `index.html` (or all pages, depending on what it asks).

---

## 🔧 Regenerating per-stock pages

If you add new tickers to your backend's `ASSETS` dict, mirror the change in `generate_pages.py` and run:

```bash
cd finsightai
python generate_pages.py
```

This regenerates all per-stock/per-coin pages and a fresh `sitemap.xml`. Re-upload to Hostinger.

---

## 🔒 Security notes

- The Cloudflare Worker only proxies whitelisted paths (`/api/analyze`, `/api/health`, `/report/*`). Anything else returns 404.
- The Worker rate-limits to 60 requests per IP per minute.
- The AWS backend URL is no longer exposed in the frontend code.
- CORS is locked to your domain.

If you ever rotate the backend (new EB environment URL), only `cloudflare-worker.js` needs updating — the frontend stays the same.

---

## 🐛 Troubleshooting

**"Failed to fetch" still appears.**
Open browser DevTools → Console. If you see "Mixed Content" errors, the Worker URL isn't set in `assets/app.js`. If you see CORS errors, the Worker URL isn't in the Flask `CORS()` origins list.

**Analyzer hangs forever.**
Cloudflare Workers free tier has a 30-second wall-clock limit. If your `/api/analyze` regularly takes longer, either optimize the backend or move to a Worker paid tier.

**AdSense not showing ads.**
Newly approved accounts often take 24-48 hours to start serving. Also check that `ca-pub-XXXXXXXXXXXXXXXX` was replaced everywhere (use `grep -r "XXXXXXXXXXXXXXXX" .` to find leftovers).

**Per-stock pages aren't indexed.**
Make sure `sitemap.xml` is uploaded to the root and submitted in Search Console. Google typically indexes the first 10–20 pages within a week and the rest over the following month.

---

## 📞 Email

Make sure `hello@finsightai.online` exists as a real inbox (Hostinger provides email hosting in most plans, or set up a forward to your real Gmail).

---

Built for **Trend & Brand** · trendandbrands.com
