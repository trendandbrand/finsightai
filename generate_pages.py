#!/usr/bin/env python3
"""
generate_pages.py
────────────────────────────────────────────────────────────────
Generates per-asset SEO landing pages for FinsightAI.
Each ticker gets its own static .html file under /stocks/ or /crypto-coins/.
Each page targets long-tail keywords ("OGDC stock analysis", "Bitcoin price prediction", etc.)
and embeds the analyzer pre-filled with that symbol so the API call runs automatically.

Run from the site root:
    python generate_pages.py
"""
import os
import re

ASSETS = {
    "Pakistan": [
        ("OGDC", "Oil & Gas Development Company"), ("HBL", "Habib Bank"),
        ("LUCK", "Lucky Cement"), ("ENGRO", "Engro Corporation"),
        ("MCB", "MCB Bank"), ("UBL", "United Bank"),
        ("PSO", "Pakistan State Oil"), ("PPL", "Pakistan Petroleum"),
        ("FFC", "Fauji Fertilizer"), ("MEBL", "Meezan Bank"),
        ("BAHL", "Bank AL Habib"), ("EFERT", "Engro Fertilizers"),
        ("MARI", "Mari Petroleum"), ("NML", "Nishat Mills"),
        ("DGKC", "DG Khan Cement"), ("TRG", "TRG Pakistan"),
        ("PIOC", "Pioneer Cement"), ("SNGP", "Sui Northern Gas"),
        ("KEL", "K-Electric"), ("KOHC", "Kohinoor Cement"),
        ("MLCF", "Maple Leaf Cement"), ("ATRL", "Attock Refinery"),
        ("POL", "Pakistan Oilfields"), ("HUBC", "Hub Power"),
        ("KAPCO", "Kot Addu Power"), ("NBP", "National Bank of Pakistan"),
        ("BOP", "Bank of Punjab"), ("AKBL", "Askari Bank"),
        ("FABL", "Faysal Bank"), ("SILK", "Silkbank"),
        ("LOTCHEM", "Lotte Chemical Pakistan"), ("EPCL", "Engro Polymer"),
        ("ICI", "ICI Pakistan"), ("SEARL", "The Searle Company"),
        ("COLG", "Colgate-Palmolive Pakistan"), ("NESTLE", "Nestle Pakistan"),
        ("GATM", "Gatron Industries"), ("NCPL", "Nishat Chunian"),
        ("MTL", "Millat Tractors"), ("SYS", "Systems Limited"),
        ("AVN", "Avanceon"), ("NETSOL", "NetSol Technologies"),
    ],
    "USA": [
        ("AAPL", "Apple Inc."), ("MSFT", "Microsoft"),
        ("GOOGL", "Alphabet"), ("AMZN", "Amazon"),
        ("NVDA", "Nvidia"), ("META", "Meta Platforms"),
        ("TSLA", "Tesla"), ("JPM", "JPMorgan Chase"),
        ("V", "Visa"), ("WMT", "Walmart"),
        ("JNJ", "Johnson & Johnson"), ("MA", "Mastercard"),
        ("NFLX", "Netflix"), ("AMD", "Advanced Micro Devices"),
        ("INTC", "Intel"), ("AVGO", "Broadcom"),
        ("COST", "Costco"), ("XOM", "Exxon Mobil"),
        ("LLY", "Eli Lilly"), ("PG", "Procter & Gamble"),
        ("DIS", "Walt Disney"), ("CRM", "Salesforce"),
        ("UBER", "Uber"), ("ORCL", "Oracle"),
    ],
    "UK": [
        ("SHEL.L", "Shell plc"), ("AZN.L", "AstraZeneca"),
        ("HSBA.L", "HSBC Holdings"), ("ULVR.L", "Unilever"),
        ("BP.L", "BP plc"), ("GSK.L", "GSK"),
        ("RIO.L", "Rio Tinto"), ("BATS.L", "British American Tobacco"),
        ("GLEN.L", "Glencore"), ("BARC.L", "Barclays"),
        ("DGE.L", "Diageo"), ("STAN.L", "Standard Chartered"),
        ("LLOY.L", "Lloyds Banking"), ("PRU.L", "Prudential"),
        ("VOD.L", "Vodafone"), ("NWG.L", "NatWest Group"),
    ],
    "Canada": [
        ("RY.TO", "Royal Bank of Canada"), ("TD.TO", "Toronto-Dominion Bank"),
        ("SHOP.TO", "Shopify"), ("ENB.TO", "Enbridge"),
        ("CNR.TO", "Canadian National Railway"), ("BMO.TO", "Bank of Montreal"),
        ("SU.TO", "Suncor Energy"), ("ABX.TO", "Barrick Gold"),
        ("BCE.TO", "BCE Inc"), ("RCI-B.TO", "Rogers Communications"),
        ("BNS.TO", "Bank of Nova Scotia"), ("CM.TO", "CIBC"),
        ("CP.TO", "Canadian Pacific"), ("TRP.TO", "TC Energy"),
    ],
    "Saudi": [
        ("2222.SR", "Saudi Aramco"), ("1120.SR", "Al Rajhi Bank"),
        ("2010.SR", "SABIC"), ("1180.SR", "Saudi National Bank"),
        ("7010.SR", "Saudi Telecom (STC)"), ("5110.SR", "Saudi Electricity"),
        ("1150.SR", "Alinma Bank"), ("1010.SR", "Riyad Bank"),
        ("2350.SR", "Saudi Kayan"), ("4190.SR", "Jarir Marketing"),
        ("1050.SR", "Banque Saudi Fransi"), ("1140.SR", "Bank Albilad"),
        ("2280.SR", "Almarai"),
    ],
    "Crypto": [
        ("BTC-USD", "Bitcoin"), ("ETH-USD", "Ethereum"),
        ("SOL-USD", "Solana"), ("BNB-USD", "Binance Coin"),
        ("XRP-USD", "Ripple (XRP)"), ("ADA-USD", "Cardano"),
        ("AVAX-USD", "Avalanche"), ("DOT-USD", "Polkadot"),
        ("DOGE-USD", "Dogecoin"), ("LINK-USD", "Chainlink"),
        ("MATIC-USD", "Polygon"), ("UNI-USD", "Uniswap"),
        ("LTC-USD", "Litecoin"), ("ATOM-USD", "Cosmos"),
    ],
}

MARKET_BENCH = {
    "Pakistan": "KSE100", "USA": "SPY", "UK": "^FTSE",
    "Canada": "^GSPTSE", "Saudi": "^TASI", "Crypto": "BTC-USD",
}
MARKET_FULLNAME = {
    "Pakistan": "Pakistan Stock Exchange (PSX)",
    "USA": "US markets (NYSE/NASDAQ)",
    "UK": "London Stock Exchange (LSE)",
    "Canada": "Toronto Stock Exchange (TSX)",
    "Saudi": "Saudi Tadawul",
    "Crypto": "cryptocurrency markets",
}


def slug(sym: str) -> str:
    s = sym.lower()
    s = re.sub(r"[.\^]", "-", s)
    s = re.sub(r"-+", "-", s)
    s = re.sub(r"-usd$", "", s)
    return s


PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta name="keywords" content="{keywords}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="https://finsightai.online/{folder}/{slug_}.html">

<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="https://finsightai.online/{folder}/{slug_}.html">
<meta property="og:type" content="website">

<script type="application/ld+json">
{{
  "@context":"https://schema.org",
  "@type":"FinancialProduct",
  "name":"{name}",
  "tickerSymbol":"{symbol}",
  "description":"AI-powered quantitative analysis of {name} ({symbol})",
  "url":"https://finsightai.online/{folder}/{slug_}.html",
  "provider":{{"@type":"Organization","name":"FinsightAI"}}
}}
</script>
<script type="application/ld+json">
{{
  "@context":"https://schema.org",
  "@type":"BreadcrumbList",
  "itemListElement":[
    {{"@type":"ListItem","position":1,"name":"Home","item":"https://finsightai.online/"}},
    {{"@type":"ListItem","position":2,"name":"{breadcrumb_parent}","item":"https://finsightai.online/{breadcrumb_parent_url}"}},
    {{"@type":"ListItem","position":3,"name":"{symbol}","item":"https://finsightai.online/{folder}/{slug_}.html"}}
  ]
}}
</script>

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT,WONK@0,9..144,400..700,0..100,0..1;1,9..144,400..700,0..100,0..1&family=Geist:wght@300..600&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/style.css">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXXXXXXXXXXX" crossorigin="anonymous"></script>
<script>window.SITE_ROOT = '../';</script>
</head>
<body data-page="">

<div id="nav-mount"></div>

<section class="hero" style="padding:48px 0 24px">
  <div class="container">
    <nav style="font-size:13px;color:var(--ink-3);margin-bottom:18px">
      <a href="../index.html">Home</a> ›
      <a href="../{breadcrumb_parent_url}">{breadcrumb_parent}</a> ›
      <span style="color:var(--ink)">{symbol}</span>
    </nav>
    <span class="eyebrow">{market} · {symbol}</span>
    <h1 class="h-display" style="font-size:clamp(36px,5.5vw,60px);margin-bottom:12px">
      {name} <em>analysis</em>
    </h1>
    <p class="lead">
      AI-driven quantitative analysis of {symbol} on {market_full}. Buy/sell verdict, confidence score, support &amp; resistance, and a full module-by-module breakdown — updated on every request.
    </p>
  </div>
</section>

<section style="padding:0 0 32px">
  <div class="container">

    <div class="card span-12" style="grid-column:auto;border-radius:var(--radius-lg)">
      <div class="form-row">
        <div class="field">
          <label class="field-lbl" for="symInput">Ticker</label>
          <input id="symInput" class="input mono" value="{symbol}" readonly>
        </div>
        <div class="field">
          <label class="field-lbl" for="horizonSel">Horizon</label>
          <select id="horizonSel" class="select">
            <option value="short">Short (1–4 weeks)</option>
            <option value="medium" selected>Medium (1–6 months)</option>
            <option value="long">Long (6–24 months)</option>
          </select>
        </div>
        <div class="field">
          <label class="field-lbl" for="benchmarkSel">Benchmark</label>
          <select id="benchmarkSel" class="select">
            <option value="{benchmark}">{benchmark}</option>
          </select>
        </div>
        <div class="field" style="justify-content:end">
          <button id="runBtn" class="go-btn">
            <span class="spinner"></span>
            <span class="go-arrow">▸</span>
            Re-run analysis
          </button>
        </div>
      </div>
    </div>

    <div id="result" style="margin-top:24px">
      <div class="empty-state">
        <div class="empty-icon" style="animation: spin 1.2s linear infinite; display:inline-block;">↻</div>
        <h3 style="margin-bottom:6px">Loading {symbol} analysis…</h3>
        <p>Running 10 quantitative modules.</p>
      </div>
    </div>

  </div>
</section>

<div class="container"><div class="ad-slot responsive">
  <ins class="adsbygoogle" style="display:block" data-ad-client="ca-pub-XXXXXXXXXXXXXXXX" data-ad-slot="XXXXXXXXXX" data-ad-format="auto" data-full-width-responsive="true"></ins>
  <script>try{{(adsbygoogle = window.adsbygoogle || []).push({{}});}}catch(e){{}}</script>
</div></div>

<section>
  <div class="container-prose prose">
    <span class="eyebrow">About {symbol}</span>
    <h2>What is {name}?</h2>
    <p>{about_text}</p>

    <h2>How to read this analysis</h2>
    <p>
      The verdict at the top of this page combines ten quantitative modules running against
      live OHLCV data for <strong>{symbol}</strong>. The composite score (0–100) summarizes the
      direction; the confidence percentage tells you how strong the conviction is; and the
      bullish / bearish factor lists tell you which inputs drove the call.
    </p>

    <h2>Common questions about {name} ({symbol})</h2>
    <h3>Is {symbol} a good buy right now?</h3>
    <p>
      The analyzer above provides a real-time verdict based on quantitative signals. Whether
      it&apos;s a "good buy" for <em>you</em> depends on your own time horizon, risk tolerance,
      portfolio context and tax situation — none of which an algorithm can assess for you.
      Treat the verdict as one input, not a final answer.
    </p>

    <h3>What time horizon does this analysis use?</h3>
    <p>
      Medium (1–6 months) by default. Use the horizon selector above to switch to short
      (1–4 weeks) for swing-trading signals or long (6–24 months) for position-sizing decisions.
    </p>

    <h3>How often is the analysis updated?</h3>
    <p>
      The data is fetched fresh from market sources each time you click <em>Re-run analysis</em>.
      During trading hours, results reflect the latest available prices; outside trading
      hours, the last close is used.
    </p>

    <h3>What benchmark is used for {symbol}?</h3>
    <p>
      We benchmark {symbol} against <strong>{benchmark}</strong>, the most relevant index for
      {market_full}. The relative-strength module measures whether {symbol} is outperforming or
      lagging the benchmark over multiple windows.
    </p>

    <h2>Related analyses</h2>
    <ul>
      {related_links}
    </ul>

    <div class="disclaimer-note">
      <strong>Not investment advice.</strong> This page provides quantitative research for
      informational purposes only. Past performance does not guarantee future results.
      Do your own due diligence and consider consulting a licensed financial advisor before
      acting on any signal. See our full <a href="../disclaimer.html">disclaimer</a>.
    </div>
  </div>
</section>

<div id="footer-mount"></div>

<script src="../assets/app.js"></script>
<script src="../assets/partials.js"></script>
<script>
// Auto-run on page load
document.addEventListener('DOMContentLoaded', () => {{
  setTimeout(() => {{
    if (typeof runAnalysis === 'function') runAnalysis();
  }}, 600);
}});
</script>
</body>
</html>
"""


def about_text(symbol: str, name: str, market: str) -> str:
    """Generate a short editorial about-paragraph specific to the asset."""
    if market == "Crypto":
        return (
            f"{name} ({symbol.replace('-USD','')}) is one of the largest cryptocurrencies "
            f"by market capitalization, traded twenty-four hours a day, seven days a week "
            f"on global digital-asset exchanges. Because crypto markets never close and "
            f"have no circuit breakers, volatility and price discovery work differently "
            f"than in traditional equities — our analyzer applies a momentum and "
            f"volatility-weighted approach tuned for these characteristics."
        )
    if market == "Pakistan":
        return (
            f"{name} ({symbol}) is listed on the Pakistan Stock Exchange (PSX) and "
            f"is part of the broader KSE-100 universe of actively traded Pakistani equities. "
            f"FinsightAI tracks {symbol} alongside the KSE-100 benchmark to measure "
            f"relative strength and to contextualize price action against the overall market."
        )
    if market == "USA":
        return (
            f"{name} ({symbol}) is listed on US exchanges and is one of the most "
            f"actively traded names in global equities. Our analyzer benchmarks {symbol} "
            f"against the S&amp;P 500 (via SPY) to measure relative strength and contextualize "
            f"price action within the broader US market."
        )
    if market == "UK":
        return (
            f"{name} ({symbol}) is listed on the London Stock Exchange. Many UK large-caps "
            f"derive a significant share of revenue overseas, so currency dynamics and "
            f"commodity prices often influence price action alongside company fundamentals. "
            f"Our analyzer benchmarks {symbol} against the FTSE 100."
        )
    if market == "Canada":
        return (
            f"{name} ({symbol}) is listed on the Toronto Stock Exchange (TSX). Canadian "
            f"equities are heavily weighted toward financials, energy and materials, and "
            f"price action often correlates with commodity prices and US market direction. "
            f"Our analyzer benchmarks {symbol} against the S&amp;P/TSX Composite."
        )
    if market == "Saudi":
        return (
            f"{name} ({symbol}) trades on Tadawul, the Saudi Stock Exchange — the largest "
            f"equity market in the Middle East. Tadawul has grown in international "
            f"importance since the Aramco IPO and the inclusion of Saudi names in major "
            f"emerging-market indices. Our analyzer benchmarks {symbol} against TASI, the "
            f"Tadawul All Share Index."
        )
    return f"{name} ({symbol}) — analyzed live by FinsightAI."


def keywords_for(symbol: str, name: str, market: str) -> str:
    """Generate keyword cluster for this asset."""
    base = symbol.replace(".L", "").replace(".TO", "").replace(".SR", "").replace("-USD", "")
    common = [
        f"{base} stock",
        f"{base} analysis",
        f"{base} price",
        f"{base} forecast",
        f"{base} prediction",
        f"{name} stock",
        f"{name} analysis",
        f"{name} price target",
        f"buy {base}",
        f"sell {base}",
        f"{base} technical analysis",
        f"{base} fundamental analysis",
        f"{base} AI analysis",
    ]
    if market == "Crypto":
        common += [f"{base} prediction 2026", f"{name} price", f"{name} forecast", "crypto analysis"]
    if market == "Pakistan":
        common += ["PSX", "KSE-100", "Pakistan stock market"]
    return ", ".join(common)


def generate():
    """Generate all per-asset pages."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    counts = {"stocks": 0, "crypto-coins": 0}

    # Build a list of related symbols per market for cross-linking.
    related_pool = {market: [(s, n) for s, n in lst] for market, lst in ASSETS.items()}

    for market, assets in ASSETS.items():
        folder = "crypto-coins" if market == "Crypto" else "stocks"
        out_dir = os.path.join(base_dir, folder)
        os.makedirs(out_dir, exist_ok=True)

        # Parent breadcrumb
        if market == "Crypto":
            parent_name = "Crypto"
            parent_url = "crypto.html"
        else:
            parent_name = "Markets"
            parent_url = f"markets.html#{market.lower()}"

        for symbol, name in assets:
            s_slug = slug(symbol)

            # related links — pick 4 other symbols from the same market
            others = [a for a in related_pool[market] if a[0] != symbol][:4]
            related_links = "\n      ".join(
                f'<li><a href="{slug(s)}.html">{n} ({s})</a></li>'
                for s, n in others
            )

            page = PAGE_TEMPLATE.format(
                title=f"{name} ({symbol}) — AI Stock Analysis &amp; Price Forecast | FinsightAI",
                description=f"Live AI-powered analysis of {name} ({symbol}). Get a buy/sell verdict, confidence score, support &amp; resistance levels and full module breakdown — updated in real time.",
                keywords=keywords_for(symbol, name, market),
                folder=folder,
                slug_=s_slug,
                symbol=symbol,
                name=name,
                market=market,
                market_full=MARKET_FULLNAME[market],
                breadcrumb_parent=parent_name,
                breadcrumb_parent_url=parent_url,
                benchmark=MARKET_BENCH[market],
                about_text=about_text(symbol, name, market),
                related_links=related_links,
            )

            path = os.path.join(out_dir, f"{s_slug}.html")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(page)
            counts[folder] += 1

    print(f"✔ Generated {counts['stocks']} stock pages → /stocks/")
    print(f"✔ Generated {counts['crypto-coins']} crypto pages → /crypto-coins/")
    print(f"  Total: {sum(counts.values())} SEO landing pages")


def build_sitemap():
    """Build sitemap.xml listing every page."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pages = [
        "", "analyzer.html", "markets.html", "crypto.html",
        "about.html", "contact.html", "privacy.html",
        "terms.html", "disclaimer.html", "blog/index.html",
        "blog/psx-investing-guide.html",
        "blog/bitcoin-analysis-2026.html",
        "blog/how-ai-analyzes-stocks.html",
        "blog/technical-analysis-basics.html",
        "blog/global-markets-outlook.html",
    ]
    for market, assets in ASSETS.items():
        folder = "crypto-coins" if market == "Crypto" else "stocks"
        for sym, _ in assets:
            pages.append(f"{folder}/{slug(sym)}.html")

    urls = "\n".join(
        f"  <url>\n    <loc>https://finsightai.online/{p}</loc>\n    <changefreq>{'daily' if 'stocks' in p or 'crypto-coins' in p else 'weekly'}</changefreq>\n    <priority>{'1.0' if p == '' else '0.7'}</priority>\n  </url>"
        for p in pages
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>
"""
    with open(os.path.join(base_dir, "sitemap.xml"), "w", encoding="utf-8") as fh:
        fh.write(xml)
    print(f"✔ Generated sitemap.xml with {len(pages)} URLs")


if __name__ == "__main__":
    generate()
    build_sitemap()
    print("\nDone. Upload all generated files to your Hostinger public_html/.")
