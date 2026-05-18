/* ============================================================
   FinsightAI — Cloudflare Worker (HTTPS Proxy)
   ============================================================
   PURPOSE
   -------
   Your AWS Elastic Beanstalk backend runs on plain HTTP. Hostinger
   serves your domain on HTTPS. Browsers block HTTP fetches from
   HTTPS pages ("mixed content") — that's the source of every
   "Failed to fetch" error you've been hitting.

   This Worker sits in the middle:
       Browser (HTTPS) ──► Cloudflare Worker (HTTPS)
                              │
                              ▼
                       AWS EB backend (HTTP)

   It also:
     • Hides your raw AWS URL from the public
     • Adds proper CORS headers
     • Whitelists only the routes you actually expose
     • Rate-limits per-IP to slow down abuse
     • Forwards the real client IP to your Flask app

   DEPLOY (5 minutes, free tier)
   -----------------------------
   1.  Sign up at https://workers.cloudflare.com (free)
   2.  Dashboard → Workers & Pages → Create → Hello World
   3.  Edit Code → paste this entire file → Save and Deploy
   4.  Copy the URL it gives you, e.g.
         https://finsightai-proxy.your-name.workers.dev
   5.  Open assets/app.js and replace API_BASE with that URL
   6.  Open app.py and add your Worker URL to CORS origins
   ============================================================ */

// ──────────────── CONFIG ────────────────
const BACKEND   = "http://psx-prod.eba-z9bipthi.ap-south-1.elasticbeanstalk.com";

const ALLOWED_ORIGINS = [
  "https://finsightai.online",
  "https://www.finsightai.online",
  // Add localhost during development if you need it:
  // "http://localhost:5500",
  // "http://127.0.0.1:5500",
];

// Only these paths are proxied. Anything else returns 404.
const ALLOWED_PATHS = [
  /^\/api\/analyze\/?$/,
  /^\/api\/health\/?$/,
  /^\/report\/[A-Za-z0-9._\-^=]+\/?$/,
];

// Rate limit: requests per IP per window (uses Cloudflare's free in-memory cache)
const RATE_LIMIT  = 60;          // requests
const RATE_WINDOW = 60;          // seconds

// ──────────────── ENTRY ────────────────
addEventListener("fetch", (event) => {
  event.respondWith(handle(event.request));
});

async function handle(request) {
  const url    = new URL(request.url);
  const origin = request.headers.get("Origin") || "";
  const cors   = corsHeaders(origin);

  // 1) CORS preflight
  if (request.method === "OPTIONS") {
    return new Response(null, { status: 204, headers: cors });
  }

  // 2) Path whitelist
  if (!ALLOWED_PATHS.some((re) => re.test(url.pathname))) {
    return json({ error: "not_found", path: url.pathname }, 404, cors);
  }

  // 3) Method whitelist
  const method = request.method.toUpperCase();
  if (!["GET", "POST", "HEAD"].includes(method)) {
    return json({ error: "method_not_allowed" }, 405, cors);
  }

  // 4) Rate limiting (best-effort; uses Cache API as a cheap counter)
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const limited = await rateLimit(ip);
  if (limited) {
    return json({ error: "rate_limited", retry_after: RATE_WINDOW }, 429, cors);
  }

  // 5) Forward to AWS backend
  const upstream = BACKEND + url.pathname + url.search;

  // Clean headers — strip Cloudflare/host-specific ones, keep Content-Type
  const fwdHeaders = new Headers();
  const ct = request.headers.get("Content-Type");
  if (ct) fwdHeaders.set("Content-Type", ct);
  fwdHeaders.set("X-Forwarded-For", ip);
  fwdHeaders.set("X-Forwarded-Proto", "https");
  fwdHeaders.set("X-Forwarded-Host", url.host);
  fwdHeaders.set("User-Agent", "FinsightAI-Worker/1.0");

  let upstreamResp;
  try {
    upstreamResp = await fetch(upstream, {
      method,
      headers: fwdHeaders,
      body: ["GET", "HEAD"].includes(method) ? undefined : await request.text(),
      // Allow long analyses — Cloudflare Worker max is ~30s on free tier
      cf: { cacheTtl: 0 },
    });
  } catch (err) {
    return json(
      { error: "upstream_unreachable", detail: String(err).slice(0, 200) },
      502,
      cors
    );
  }

  // 6) Mirror upstream response, but with our CORS headers
  const respHeaders = new Headers(cors);
  const upstreamCt = upstreamResp.headers.get("Content-Type");
  if (upstreamCt) respHeaders.set("Content-Type", upstreamCt);
  respHeaders.set("X-Proxied-By", "FinsightAI-Worker");

  return new Response(upstreamResp.body, {
    status: upstreamResp.status,
    headers: respHeaders,
  });
}

// ──────────────── HELPERS ────────────────
function corsHeaders(origin) {
  const allow = ALLOWED_ORIGINS.includes(origin) ? origin : ALLOWED_ORIGINS[0];
  return {
    "Access-Control-Allow-Origin":  allow,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Max-Age":       "86400",
    "Vary":                          "Origin",
  };
}

function json(obj, status, extraHeaders) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "Content-Type": "application/json", ...extraHeaders },
  });
}

/* Cheap per-IP rate limiter using the Cache API.
   Not strict (race-condition tolerant) but works fine for hobby traffic. */
async function rateLimit(ip) {
  try {
    const cache    = caches.default;
    const cacheKey = new Request(`https://rl.local/${ip}`, { method: "GET" });
    const hit      = await cache.match(cacheKey);

    let count = 0;
    if (hit) {
      count = parseInt(await hit.text(), 10) || 0;
    }
    count++;

    if (count > RATE_LIMIT) return true;

    const resp = new Response(String(count), {
      headers: { "Cache-Control": `max-age=${RATE_WINDOW}` },
    });
    await cache.put(cacheKey, resp);
    return false;
  } catch {
    // If the cache layer fails, don't block legitimate users
    return false;
  }
}
