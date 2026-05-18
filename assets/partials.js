/* ============================================================
   FinsightAI — Nav & Footer Partials
   These render the shared chrome on every page so we don't duplicate HTML.
   ============================================================ */

function renderNav(activePage = '') {
  const base = window.SITE_ROOT || '/';
  const links = [
    { href: 'index.html',      label: 'Home',     id: 'home' },
    { href: 'analyzer.html',   label: 'Analyzer', id: 'analyzer' },
    { href: 'markets.html',    label: 'Markets',  id: 'markets' },
    { href: 'crypto.html',     label: 'Crypto',   id: 'crypto' },
    { href: 'blog/index.html', label: 'Research', id: 'blog' },
    { href: 'about.html',      label: 'About',    id: 'about' }
  ];
  const linkHTML = links.map(l =>
    `<a href="${base}${l.href}" ${l.id === activePage ? 'class="active"' : ''}>${l.label}</a>`
  ).join('');
  const drawerHTML = links.map(l =>
    `<a href="${base}${l.href}">${l.label}</a>`
  ).join('');

  return `
<nav class="nav">
  <div class="nav-inner">
    <a href="${base}index.html" class="brand">Finsight<span class="brand-dot">AI</span></a>
    <div class="nav-links">${linkHTML}</div>
    <div class="nav-right">
      <button id="themeToggle" class="theme-btn" aria-label="Toggle theme">
        <svg id="themeIcon" viewBox="0 0 24 24"></svg>
      </button>
      <a href="${base}analyzer.html" class="cta-btn amber">
        <span class="nav-cta-text">Run analysis</span>
        <span>→</span>
      </a>
      <button id="menuToggle" class="menu-btn" aria-label="Menu">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <line x1="3" y1="6" x2="21" y2="6"/>
          <line x1="3" y1="12" x2="21" y2="12"/>
          <line x1="3" y1="18" x2="21" y2="18"/>
        </svg>
      </button>
    </div>
  </div>
</nav>
<div class="drawer" id="drawer">${drawerHTML}</div>
<div class="ticker">
  <div class="ticker-track" id="tickerTrack"></div>
</div>`;
}

function renderFooter() {
  const base = window.SITE_ROOT || '/';
  return `
<footer>
  <div class="container">
    <div class="footer-grid">
      <div class="footer-col">
        <div class="brand" style="font-size:24px;margin-bottom:14px">Finsight<span class="brand-dot">AI</span></div>
        <p class="text-dim" style="font-size:14px;max-width:36ch;line-height:1.6">
          AI-powered quantitative analysis for global stocks, crypto, forex and commodities. Built for serious traders and investors.
        </p>
      </div>
      <div class="footer-col">
        <h5>Markets</h5>
        <a href="${base}markets.html#pakistan">PSX (Pakistan)</a>
        <a href="${base}markets.html#usa">US Stocks</a>
        <a href="${base}markets.html#uk">UK (LSE)</a>
        <a href="${base}markets.html#saudi">Saudi (Tadawul)</a>
        <a href="${base}crypto.html">Cryptocurrency</a>
      </div>
      <div class="footer-col">
        <h5>Product</h5>
        <a href="${base}analyzer.html">AI Analyzer</a>
        <a href="${base}markets.html">Markets Hub</a>
        <a href="${base}blog/index.html">Research</a>
      </div>
      <div class="footer-col">
        <h5>Company</h5>
        <a href="${base}about.html">About</a>
        <a href="${base}contact.html">Contact</a>
        <a href="${base}privacy.html">Privacy</a>
        <a href="${base}terms.html">Terms</a>
        <a href="${base}disclaimer.html">Disclaimer</a>
      </div>
    </div>
    <div class="footer-bottom">
      <div>© ${new Date().getFullYear()} FinsightAI · Product of Trend&amp;Brand</div>
      <div class="text-mono" style="font-size:11px;letter-spacing:0.08em;text-transform:uppercase">
        Not investment advice
      </div>
    </div>
  </div>
</footer>`;
}

document.addEventListener('DOMContentLoaded', () => {
  const navMount = document.getElementById('nav-mount');
  const footMount = document.getElementById('footer-mount');
  if (navMount) navMount.outerHTML = renderNav(document.body.dataset.page || '');
  if (footMount) footMount.outerHTML = renderFooter();
});
