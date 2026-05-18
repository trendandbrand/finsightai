/* ============================================================
   FinsightAI — Shared Application Logic
   ============================================================ */

/* === CONFIG ===
   IMPORTANT:
   1) Deploy the Cloudflare Worker (see cloudflare-worker.js)
   2) Replace API_BASE below with your Worker URL
   3) Until then, mixed-content blocking will prevent the call from
      working on HTTPS pages (which Hostinger uses by default).
   ============================================================ */
const API_BASE = "https://finsightai-proxy.YOUR-CF-NAME.workers.dev";

// ============ ASSET CATALOG ============
const ASSETS = {
  Pakistan: [
    ["OGDC","Oil & Gas Dev"],["HBL","Habib Bank"],["LUCK","Lucky Cement"],
    ["ENGRO","Engro Corp"],["MCB","MCB Bank"],["UBL","United Bank"],
    ["PSO","Pakistan State Oil"],["PPL","Pakistan Petroleum"],["FFC","Fauji Fertilizer"],
    ["MEBL","Meezan Bank"],["BAHL","Bank AL Habib"],["EFERT","Engro Fertilizers"],
    ["MARI","Mari Petroleum"],["NML","Nishat Mills"],["DGKC","DG Khan Cement"],
    ["TRG","TRG Pakistan"],["PIOC","Pioneer Cement"],["SNGP","Sui Northern Gas"],
    ["KEL","K-Electric"],["KOHC","Kohinoor Cement"],["MLCF","Maple Leaf Cement"],
    ["ATRL","Attock Refinery"],["POL","Pakistan Oilfields"],["HUBC","Hub Power"],
    ["KAPCO","Kot Addu Power"],["NBP","National Bank"],["BOP","Bank of Punjab"],
    ["AKBL","Askari Bank"],["FABL","Faysal Bank"],["SILK","Silkbank"],
    ["LOTCHEM","Lotte Chemical"],["EPCL","Engro Polymer"],["ICI","ICI Pakistan"],
    ["SEARL","Searle Company"],["COLG","Colgate-Palmolive"],["NESTLE","Nestle Pakistan"],
    ["GATM","Gatron Industries"],["NCPL","Nishat Chunian"],["MTL","Millat Tractors"],
    ["SYS","Systems Ltd"],["AVN","Avanceon"],["NETSOL","NetSol Technologies"]
  ],
  USA: [
    ["AAPL","Apple"],["MSFT","Microsoft"],["GOOGL","Alphabet"],
    ["AMZN","Amazon"],["NVDA","Nvidia"],["META","Meta"],
    ["TSLA","Tesla"],["JPM","JPMorgan"],["V","Visa"],
    ["WMT","Walmart"],["JNJ","Johnson & Johnson"],["MA","Mastercard"],
    ["NFLX","Netflix"],["AMD","AMD"],["INTC","Intel"],["AVGO","Broadcom"],
    ["COST","Costco"],["XOM","Exxon Mobil"],["LLY","Eli Lilly"],["PG","Procter & Gamble"],
    ["DIS","Disney"],["CRM","Salesforce"],["UBER","Uber"],["ORCL","Oracle"]
  ],
  UK: [
    ["SHEL.L","Shell"],["AZN.L","AstraZeneca"],["HSBA.L","HSBC"],
    ["ULVR.L","Unilever"],["BP.L","BP"],["GSK.L","GSK"],
    ["RIO.L","Rio Tinto"],["BATS.L","British American Tobacco"],
    ["GLEN.L","Glencore"],["BARC.L","Barclays"],["DGE.L","Diageo"],
    ["STAN.L","Standard Chartered"],["LLOY.L","Lloyds Banking"],
    ["PRU.L","Prudential"],["VOD.L","Vodafone"],["NWG.L","NatWest Group"]
  ],
  Canada: [
    ["RY.TO","RBC"],["TD.TO","TD Bank"],["SHOP.TO","Shopify"],
    ["ENB.TO","Enbridge"],["CNR.TO","CN Railway"],["BMO.TO","Bank of Montreal"],
    ["SU.TO","Suncor"],["ABX.TO","Barrick Gold"],["BCE.TO","BCE Inc"],
    ["RCI-B.TO","Rogers"],["BNS.TO","Scotiabank"],["CM.TO","CIBC"],
    ["CP.TO","Canadian Pacific"],["TRP.TO","TC Energy"]
  ],
  Saudi: [
    ["2222.SR","Saudi Aramco"],["1120.SR","Al Rajhi Bank"],["2010.SR","SABIC"],
    ["1180.SR","SNB"],["7010.SR","STC"],["5110.SR","Saudi Electricity"],
    ["1150.SR","Alinma Bank"],["1010.SR","Riyad Bank"],["2350.SR","Saudi Kayan"],
    ["4190.SR","Jarir"],["1050.SR","Banque Saudi Fransi"],
    ["1140.SR","Bank Albilad"],["2280.SR","Almarai"]
  ],
  Crypto: [
    ["BTC-USD","Bitcoin"],["ETH-USD","Ethereum"],["SOL-USD","Solana"],
    ["BNB-USD","Binance Coin"],["XRP-USD","Ripple"],["ADA-USD","Cardano"],
    ["AVAX-USD","Avalanche"],["DOT-USD","Polkadot"],["DOGE-USD","Dogecoin"],
    ["LINK-USD","Chainlink"],["MATIC-USD","Polygon"],["UNI-USD","Uniswap"],
    ["LTC-USD","Litecoin"],["ATOM-USD","Cosmos"]
  ]
};

const BENCHMARKS = {
  Pakistan: [["KSE100","KSE-100"],["KSE30","KSE-30"]],
  USA:      [["SPY","S&P 500"],["QQQ","Nasdaq 100"]],
  UK:       [["^FTSE","FTSE 100"]],
  Canada:   [["^GSPTSE","S&P/TSX"]],
  Saudi:    [["^TASI","Tadawul All Share"]],
  Crypto:   [["BTC-USD","Bitcoin"]]
};

// ============ THEME ============
function initTheme() {
  const saved = localStorage.getItem('finsight-theme');
  const theme = saved || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  document.documentElement.setAttribute('data-theme', theme);
  updateThemeIcon(theme);
}
function toggleTheme() {
  const cur = document.documentElement.getAttribute('data-theme');
  const next = cur === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  localStorage.setItem('finsight-theme', next);
  updateThemeIcon(next);
}
function updateThemeIcon(t) {
  const el = document.getElementById('themeIcon');
  if (!el) return;
  el.innerHTML = t === 'dark'
    ? '<path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    : '<circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>';
}

// ============ NAV / DRAWER ============
function toggleDrawer() {
  document.getElementById('drawer')?.classList.toggle('open');
}

// ============ TICKER TAPE ============
function buildTicker() {
  const el = document.getElementById('tickerTrack');
  if (!el) return;
  const all = [];
  Object.entries(ASSETS).forEach(([market, list]) => {
    list.forEach(([sym, name]) => {
      const slug = symToSlug(sym, market);
      all.push(
        `<a class="ticker-item" href="/stocks/${slug}.html" title="${name} analysis">
           <span class="ticker-sym">${sym}</span>
           <span>${name}</span>
         </a>`
      );
    });
  });
  el.innerHTML = all.join('') + all.join('');
}

function symToSlug(sym, market) {
  const base = sym.toLowerCase()
    .replace(/[.^]/g, '-')
    .replace(/-+/g, '-')
    .replace(/-usd$/, '');
  if (market === 'Crypto') return `../crypto-coins/${base}`;
  return base;
}

// ============ API CALL ============
async function apiAnalyze(symbol, horizon, benchmark) {
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ symbol, horizon, benchmark })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.error || `Server error ${res.status}`);
  }
  return res.json();
}

// ============ ANALYZER ============
let activeMarket = 'Pakistan';

function initAnalyzer() {
  // Country tabs
  const tabsEl = document.getElementById('marketTabs');
  if (tabsEl) {
    tabsEl.innerHTML = Object.keys(ASSETS).map(m =>
      `<button class="tab ${m === activeMarket ? 'active' : ''}" data-market="${m}">${m}</button>`
    ).join('');
    tabsEl.querySelectorAll('.tab').forEach(t => {
      t.onclick = () => switchMarket(t.dataset.market);
    });
  }
  renderChips();
  renderBenchmarks();

  // Pre-fill from URL ?symbol=
  const p = new URLSearchParams(location.search);
  const presym = p.get('symbol');
  if (presym && document.getElementById('symInput')) {
    document.getElementById('symInput').value = presym.toUpperCase();
    setTimeout(runAnalysis, 400);
  }
}

function switchMarket(market) {
  activeMarket = market;
  document.querySelectorAll('#marketTabs .tab').forEach(t => {
    t.classList.toggle('active', t.dataset.market === market);
  });
  renderChips();
  renderBenchmarks();
}

function renderChips() {
  const el = document.getElementById('chipBox');
  if (!el) return;
  el.innerHTML = (ASSETS[activeMarket] || []).map(([sym, name]) =>
    `<span class="chip" data-sym="${sym}" title="${name}">${sym}</span>`
  ).join('');
  el.querySelectorAll('.chip').forEach(c => {
    c.onclick = () => {
      const input = document.getElementById('symInput');
      if (input) { input.value = c.dataset.sym; input.focus(); }
    };
  });
}

function renderBenchmarks() {
  const el = document.getElementById('benchmarkSel');
  if (!el) return;
  el.innerHTML = (BENCHMARKS[activeMarket] || [["KSE100","KSE-100"]])
    .map(([v, n]) => `<option value="${v}">${n}</option>`).join('');
}

async function runAnalysis() {
  const symEl  = document.getElementById('symInput');
  const horEl  = document.getElementById('horizonSel');
  const benEl  = document.getElementById('benchmarkSel');
  const btn    = document.getElementById('runBtn');
  const result = document.getElementById('result');

  const sym = (symEl?.value || '').trim().toUpperCase();
  if (!sym) { alert('Enter a ticker symbol first.'); return; }

  const horizon   = horEl?.value || 'medium';
  const benchmark = benEl?.value || 'KSE100';

  btn?.classList.add('loading');
  btn && (btn.disabled = true);

  if (result) {
    result.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon" style="animation: spin 1.2s linear infinite; display:inline-block;">↻</div>
        <h3 style="margin-bottom:6px">Analyzing ${sym}…</h3>
        <p>Running 10 quantitative modules across price, momentum, risk and fundamentals.</p>
      </div>`;
  }

  try {
    const data = await apiAnalyze(sym, horizon, benchmark);
    renderResult(data);
  } catch (err) {
    if (result) {
      result.innerHTML = `
        <div class="alert error">
          <strong>Could not analyze ${sym}.</strong><br>
          ${err.message || err}
          ${API_BASE.includes('YOUR-CF-NAME')
            ? '<br><br>⚠ Cloudflare Worker is not configured yet. See <code>SETUP.md</code>.'
            : ''}
        </div>`;
    }
  } finally {
    btn?.classList.remove('loading');
    btn && (btn.disabled = false);
  }
}

function renderResult(d) {
  const result = document.getElementById('result');
  if (!result) return;

  const v = d.verdict || {};
  const b = d.brief || {};
  const verdictLabel = (v.label || b.verdict || 'NEUTRAL').toUpperCase();
  const verdictClass =
    verdictLabel.includes('BUY') ? 'bullish' :
    verdictLabel.includes('SELL') || verdictLabel.includes('BEAR') ? 'bearish' :
    'neutral';

  const conf = Math.round(v.confidence_pct ?? b.confidence_pct ?? 50);
  const score = (v.composite_score ?? 0).toFixed(0);

  const bull = b.bull_points || v.bullish_factors || [];
  const bear = b.bear_points || v.bearish_factors || [];

  const modules = (d.module_scores || [])
    .filter(m => typeof m.score === 'number')
    .map(m => {
      const pct = Math.max(0, Math.min(100, m.score));
      const cls = m.score >= 65 ? 'bull' : m.score <= 35 ? 'bear' : 'amber';
      return `
        <div class="module-row">
          <div class="module-name">${m.name}</div>
          <div class="module-bar-track">
            <div class="module-bar ${cls}" style="width:${pct}%"></div>
          </div>
          <div class="module-score-val">${m.score.toFixed(0)}</div>
        </div>`;
    }).join('');

  const fmt = n => n
    ? Number(n).toLocaleString(undefined, { maximumFractionDigits: 4 })
    : '—';

  result.innerHTML = `
    <div class="reveal">
      <div class="byline" style="margin-bottom:16px">
        <span class="text-mono"><strong>${d.symbol}</strong></span>
        <span class="byline-sep">·</span>
        <span>Horizon: ${d.horizon || 'medium'}</span>
        <span class="byline-sep">·</span>
        <span>${(d.generated_at || '').slice(0,16).replace('T', ' ')}</span>
      </div>

      <div class="verdict">
        <div class="verdict-badge ${verdictClass}">
          <div class="verdict-conf">${conf}% confidence</div>
          <div class="verdict-label">${verdictLabel}</div>
          <div class="verdict-score">${score}</div>
          <div class="verdict-conf">composite score</div>
        </div>
        <div class="verdict-details">
          ${b.one_line_summary
            ? `<p style="font-family:var(--font-display);font-size:19px;line-height:1.4;margin-bottom:18px;color:var(--ink)">"${b.one_line_summary}"</p>`
            : ''}
          ${bull.length ? `
            <div class="card-tag">Bullish factors</div>
            <div class="factor-list">
              ${bull.slice(0,4).map(f => `<div class="factor bull"><span class="factor-dot"></span><span>${f}</span></div>`).join('')}
            </div>` : ''}
          ${bear.length ? `
            <div class="card-tag" style="margin-top:18px">Bearish factors</div>
            <div class="factor-list">
              ${bear.slice(0,4).map(f => `<div class="factor bear"><span class="factor-dot"></span><span>${f}</span></div>`).join('')}
            </div>` : ''}
        </div>
      </div>

      ${(d.price || d.support || d.resistance) ? `
        <div class="price-stats">
          <div class="price-stat">
            <div class="price-stat-lbl">Current price</div>
            <div class="price-stat-val">${fmt(d.price)}</div>
          </div>
          <div class="price-stat">
            <div class="price-stat-lbl">Support</div>
            <div class="price-stat-val text-bull">${fmt(d.support)}</div>
          </div>
          <div class="price-stat">
            <div class="price-stat-lbl">Resistance</div>
            <div class="price-stat-val text-bear">${fmt(d.resistance)}</div>
          </div>
        </div>
      ` : ''}

      ${modules ? `
        <div class="modules">
          <h3 style="margin:32px 0 12px">Module breakdown</h3>
          <p class="text-dim" style="font-size:14px;margin-bottom:8px">
            Each module contributes to the composite verdict. Hover for detail.
          </p>
          ${modules}
        </div>` : ''}

      ${b.trigger_to_upgrade || b.trigger_to_downgrade ? `
        <div class="bento mt-32">
          ${b.trigger_to_upgrade ? `
            <div class="card span-6">
              <div class="card-tag text-bull">▲ Upgrade trigger</div>
              <p class="card-body">${b.trigger_to_upgrade}</p>
            </div>` : ''}
          ${b.trigger_to_downgrade ? `
            <div class="card span-6">
              <div class="card-tag text-bear">▼ Downgrade trigger</div>
              <p class="card-body">${b.trigger_to_downgrade}</p>
            </div>` : ''}
        </div>` : ''}

      <div class="disclaimer-note mt-32">
        <strong>Not investment advice.</strong> FinsightAI generates quantitative
        signals for research only. Capital markets carry risk. Consult a licensed
        financial advisor before acting on any output.
      </div>
    </div>`;
}

// ============ INIT ============
document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  buildTicker();
  initAnalyzer();
  document.getElementById('themeToggle')?.addEventListener('click', toggleTheme);
  document.getElementById('menuToggle')?.addEventListener('click', toggleDrawer);
  document.getElementById('runBtn')?.addEventListener('click', runAnalysis);
  document.getElementById('symInput')?.addEventListener('keydown', e => {
    if (e.key === 'Enter') runAnalysis();
  });
});
