"""
app.py — PSX AI Analyzer v2 — API-only mode for finsightai.online
Frontend is now served from Hostinger (finsightai.online/index.html)
This AWS backend serves JSON API only.
Product of Trend&Brand — https://trendandbrands.com
"""
from __future__ import annotations
import os, sys, json, traceback
from datetime import datetime
from flask import Flask, request, jsonify, Response, send_file
from flask_cors import CORS
const API_BASE= "https://finsightai-proxy.mohrammahar0.workers.dev",
sys.path.insert(0, os.path.dirname(__file__))
os.makedirs(os.path.join(os.path.dirname(__file__), "reports"), exist_ok=True)

app = Flask(__name__)

# ── CORS: only allow your Hostinger domain + Cloudflare Worker ────────
CORS(app, origins=[
    "https://finsightai.online",
    "https://www.finsightai.online",
    # Add your Cloudflare Worker URL below once deployed:
    "https://finsightai-proxy.mohrammahar0.workers.dev",
    "http://localhost",
    "http://127.0.0.1",
])


# ── Asset Lists ────────────────────────────────────────────────────────
ASSETS = {
    "Pakistan": [
        ("OGDC", "Oil & Gas Dev"), ("HBL", "Habib Bank"), ("LUCK", "Lucky Cement"),
        ("ENGRO", "Engro Corp"), ("MCB", "MCB Bank"), ("UBL", "United Bank"),
        ("PSO", "Pakistan State Oil"), ("PPL", "Pakistan Petroleum"), ("FFC", "Fauji Fertilizer"),
        ("MEBL", "Meezan Bank"), ("BAHL", "Bank AL Habib"), ("EFERT", "Engro Fertilizers"),
        ("MARI", "Mari Petroleum"), ("NML", "Nishat Mills"), ("DGKC", "DG Khan Cement"),
        ("TRG", "TRG Pakistan"), ("PIOC", "Pioneer Cement"), ("SNGP", "Sui Northern Gas"),
        ("KEL", "K-Electric"), ("KOHC", "Kohinoor Cement"), ("MLCF", "Maple Leaf Cement"),
        ("ATRL", "Attock Refinery"), ("POL", "Pakistan Oilfields"), ("HUBC", "Hub Power"),
        ("KAPCO", "Kot Addu Power"), ("NBP", "National Bank"), ("BOP", "Bank of Punjab"),
        ("AKBL", "Askari Bank"), ("FABL", "Faysal Bank"), ("SILK", "Silkbank"),
        ("LOTCHEM", "Lotte Chemical"), ("EPCL", "Engro Polymer"), ("ICI", "ICI Pakistan"),
        ("SEARL", "Searle Company"), ("COLG", "Colgate-Palmolive"), ("NESTLE", "Nestle Pakistan"),
        ("GATM", "Gatron Industries"), ("NCPL", "Nishat Chunian"), ("MTL", "Millat Tractors"),
        ("SYS", "Systems Ltd"), ("AVN", "Avanceon"), ("NETSOL", "NetSol Technologies")
    ],
    "USA": [
        ("AAPL", "Apple"), ("MSFT", "Microsoft"), ("GOOGL", "Alphabet"),
        ("AMZN", "Amazon"), ("NVDA", "Nvidia"), ("META", "Meta"),
        ("TSLA", "Tesla"), ("JPM", "JPMorgan"), ("V", "Visa"),
        ("WMT", "Walmart"), ("JNJ", "Johnson & Johnson"), ("MA", "Mastercard"),
        ("NFLX", "Netflix"), ("AMD", "AMD"), ("INTC", "Intel"), ("AVGO", "Broadcom"),
        ("COST", "Costco"), ("XOM", "Exxon Mobil"), ("LLY", "Eli Lilly"), ("PG", "Procter & Gamble"),
        ("DIS", "Disney"), ("CRM", "Salesforce"), ("UBER", "Uber"), ("ORCL", "Oracle")
    ],
    "UK": [
        ("SHEL.L", "Shell"), ("AZN.L", "AstraZeneca"), ("HSBA.L", "HSBC"),
        ("ULVR.L", "Unilever"), ("BP.L", "BP"), ("GSK.L", "GSK"),
        ("RIO.L", "Rio Tinto"), ("BATS.L", "British American Tobacco"),
        ("GLEN.L", "Glencore"), ("BARC.L", "Barclays"), ("DGE.L", "Diageo"), ("STAN.L", "Standard Chartered"),
        ("LLOY.L", "Lloyds Banking"), ("PRU.L", "Prudential"), ("VOD.L", "Vodafone"), ("NWG.L", "NatWest Group")
    ],
    "Canada": [
        ("RY.TO", "RBC"), ("TD.TO", "TD Bank"), ("SHOP.TO", "Shopify"),
        ("ENB.TO", "Enbridge"), ("CNR.TO", "CN Railway"), ("BMO.TO", "Bank of Montreal"),
        ("SU.TO", "Suncor"), ("ABX.TO", "Barrick Gold"), ("BCE.TO", "BCE Inc"), ("RCI-B.TO", "Rogers"),
        ("BNS.TO", "Scotiabank"), ("CM.TO", "CIBC"), ("CP.TO", "Canadian Pacific"), ("TRP.TO", "TC Energy")
    ],
    "Saudi": [
        ("2222.SR", "Saudi Aramco"), ("1120.SR", "Al Rajhi Bank"), ("2010.SR", "SABIC"),
        ("1180.SR", "SNB"), ("7010.SR", "STC"), ("5110.SR", "Saudi Electricity"),
        ("1150.SR", "Alinma Bank"), ("1010.SR", "Riyad Bank"), ("2350.SR", "Saudi Kayan"),
        ("4190.SR", "Jarir"), ("1050.SR", "Banque Saudi Fransi"), ("1140.SR", "Bank Albilad"), ("2280.SR", "Almarai")
    ],
    "Crypto": [
        ("BTC-USD", "Bitcoin"), ("ETH-USD", "Ethereum"), ("SOL-USD", "Solana"),
        ("BNB-USD", "Binance Coin"), ("XRP-USD", "Ripple"), ("ADA-USD", "Cardano"),
        ("AVAX-USD", "Avalanche"), ("DOT-USD", "Polkadot"), ("DOGE-USD", "Dogecoin"), ("LINK-USD", "Chainlink"),
        ("MATIC-USD", "Polygon"), ("UNI-USD", "Uniswap"), ("LTC-USD", "Litecoin"), ("ATOM-USD", "Cosmos")
    ]
}


# ── Routes ────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """
    Root now returns a simple JSON status instead of HTML.
    The HTML frontend is served from Hostinger (finsightai.online).
    """
    return jsonify({
        "service": "FinsightAI Engine v2",
        "status": "online",
        "frontend": "https://finsightai.online",
        "docs": "/api/health",
        "ts": datetime.utcnow().isoformat()
    })


@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "version": "v2",
        "ts": datetime.utcnow().isoformat()
    })


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    data    = request.get_json(force=True)
    symbol  = str(data.get("symbol", "OGDC")).upper().strip()
    horizon = str(data.get("horizon", "medium"))
    bench   = str(data.get("benchmark", "KSE100"))
    try:
        from psx_analyzer import analyze_stock
        r = analyze_stock(symbol, horizon=horizon, benchmark=bench, output="json")

        MODULE_MAP = [
            ("price_trend",  "Price & Trend"),
            ("momentum",     "Momentum"),
            ("volatility",   "Volatility"),
            ("volume",       "Volume"),
            ("fundamentals", "Fundamentals"),
            ("valuation",    "Valuation"),
            ("risk",         "Risk"),
            ("liquidity",    "Liquidity"),
            ("flows",        "Flows"),
            ("sentiment",    "Sentiment"),
        ]
        module_scores = []
        for attr, label in MODULE_MAP:
            mod = getattr(r, attr, None)
            if mod and getattr(mod, "ok", False):
                module_scores.append({
                    "name":       label,
                    "score":      getattr(mod, "score", None),
                    "key_signal": "",
                })

        verdict = None
        if r.verdict:
            verdict = {
                "label":           r.verdict.label,
                "composite_score": r.verdict.composite_score,
                "confidence_pct":  r.verdict.confidence_pct,
                "bullish_factors": r.verdict.bullish_factors[:3],
                "bearish_factors": r.verdict.bearish_factors[:3],
            }

        brief_data = {}
        try:
            from psx_analyzer.features import extract
            from psx_analyzer.llm_brief import get_brief
            features = extract(r)
            brief = get_brief(features)
            if brief:
                brief_data = {
                    "verdict":              brief.verdict,
                    "confidence_pct":       brief.confidence_pct,
                    "valuation_state":      brief.valuation_state,
                    "bull_points":          brief.bull_points,
                    "bear_points":          brief.bear_points,
                    "one_line_summary":     brief.one_line_summary,
                    "horizon_fit":          brief.horizon_fit,
                    "trigger_to_upgrade":   brief.trigger_to_upgrade,
                    "trigger_to_downgrade": brief.trigger_to_downgrade,
                }
        except Exception:
            pass

        price = sup = res = 0
        if getattr(r, "price_trend", None):
            price = getattr(r.price_trend, "current_price", 0)
        if getattr(r, "support_resistance", None):
            sups = getattr(r.support_resistance, "supports", [])
            ress = getattr(r.support_resistance, "resistances", [])
            sup = sups[0].price if sups else 0
            res = ress[0].price if ress else 0

        return jsonify({
            "symbol":        r.symbol,
            "horizon":       r.horizon,
            "generated_at":  r.analysis_ts,
            "verdict":       verdict,
            "brief":         brief_data,
            "module_scores": module_scores,
            "price":         price,
            "support":       sup,
            "resistance":    res,
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/report/<symbol>")
def report(symbol: str):
    """Full interactive HTML report with Plotly charts — opened in new tab from frontend."""
    symbol  = symbol.upper().strip()
    horizon = request.args.get("horizon", "medium")
    try:
        import pandas as pd
        import yfinance as yf
        from psx_analyzer import analyze_stock
        from psx_analyzer.report_v2 import render_html_v2, REPORTS_DIR

        r = analyze_stock(symbol, horizon=horizon, output="json")

        ohlcv = pd.DataFrame()
        try:
            tk    = yf.Ticker(f"{symbol}.KA")
            ohlcv = tk.history(period="2y", auto_adjust=True)
        except Exception:
            pass

        path = render_html_v2(r, ohlcv=ohlcv if not ohlcv.empty else None)
        return send_file(path, mimetype="text/html")
    except Exception as e:
        traceback.print_exc()
        return Response(
            f"<h2 style='font-family:sans-serif;color:red'>Report error for {symbol}: {e}</h2>",
            mimetype="text/html",
            status=500,
        )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(host="0.0.0.0", port=port, debug=False)
