// AINews — Core Client-Side Logic (Zero-Hash Architecture)
// Clean URLs, Instant Search, Real Views, Relative Times, Cookie Consent

(function() {
  'use strict';

  // 1. Universal URL Hash Sanitizer: Immediately strip any #hash from address bar
  function cleanUrlHash() {
    if (window.location.hash) {
      try {
        history.replaceState(null, document.title, window.location.pathname + window.location.search);
      } catch (e) {}
    }
  }
  cleanUrlHash();
  window.addEventListener('hashchange', cleanUrlHash);

  // 2. Smooth Scroll for in-page anchors without modifying URL hash
  function initSmoothScrollNoHash() {
    document.querySelectorAll('a[href^="#"]').forEach(a => {
      a.addEventListener('click', (e) => {
        const href = a.getAttribute('href');
        if (!href || href === '#') return;
        const targetId = href.substring(1);
        const targetEl = document.getElementById(targetId);
        if (targetEl) {
          e.preventDefault();
          targetEl.scrollIntoView({ behavior: 'smooth' });
          // Ensure hash is not added to URL
          cleanUrlHash();
        }
      });
    });
  }

  // 3. Instant Search Engine
  function initInstantSearch() {
    const input = document.getElementById('globalSearchInput');
    const dropdown = document.getElementById('searchResultsDropdown');
    if (!input || !dropdown) return;

    let searchIndex = [];
    let isIndexLoaded = false;

    async function loadIndex() {
      if (isIndexLoaded) return;
      try {
        const res = await fetch('/api/articles.json');
        if (!res.ok) return;
        const data = await res.json();
        const items = Array.isArray(data) ? data : (data.articles || []);
        searchIndex = items.map(item => ({
          title: String(item.title || ''),
          snippet: String(item.excerpt || item.snippet || item.description || ''),
          category: String(item.category || item.badge || 'ANALYSIS'),
          date: String(item.date || ''),
          url: String(item.url || '')
        })).filter(item => item.url);
        isIndexLoaded = true;
      } catch (err) {
        console.warn('Search index load error:', err);
      }
    }

    input.addEventListener('focus', () => {
      loadIndex();
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === '/' && document.activeElement !== input) {
        e.preventDefault();
        input.focus();
        loadIndex();
      } else if (e.key === 'Escape') {
        dropdown.style.display = 'none';
        dropdown.textContent = '';
        input.blur();
      }
    });

    input.addEventListener('input', () => {
      const q = input.value.trim().toLowerCase();
      if (!q) {
        dropdown.style.display = 'none';
        dropdown.textContent = '';
        return;
      }

      if (!isIndexLoaded) {
        loadIndex().then(() => performSearch(q));
      } else {
        performSearch(q);
      }
    });

    function performSearch(query) {
      const results = searchIndex.filter(item => {
        return (
          item.title.toLowerCase().includes(query) ||
          item.snippet.toLowerCase().includes(query) ||
          (item.category && item.category.toLowerCase().includes(query))
        );
      }).slice(0, 7);

      dropdown.textContent = ''; // Clear existing
      if (results.length === 0) {
        const noRes = document.createElement('div');
        noRes.className = 'search-no-results';
        noRes.innerHTML = `No technical dispatches matching "<strong>${escapeHtml(query)}</strong>"`;
        dropdown.appendChild(noRes);
        dropdown.style.display = 'block';
        return;
      }

      results.forEach(res => {
        const a = document.createElement('a');
        a.href = res.url;
        a.className = 'search-item';
        a.innerHTML = `
          <div class="search-item-cat">${escapeHtml(res.category || 'ANALYSIS')}</div>
          <div class="search-item-title">${escapeHtml(res.title)}</div>
          <div class="search-item-snip">${escapeHtml(res.snippet)}</div>
        `;
        dropdown.appendChild(a);
      });
      dropdown.style.display = 'block';
    }

    document.addEventListener('click', (e) => {
      if (!input.contains(e.target) && !dropdown.contains(e.target)) {
        dropdown.style.display = 'none';
      }
    });

    // SERP SearchBox: prefill and run the ?s= query from Google
    try {
      const serpQuery = new URLSearchParams(window.location.search).get('s');
      if (serpQuery) {
        input.value = serpQuery;
        loadIndex().then(() => performSearch(serpQuery.trim().toLowerCase()));
      }
    } catch (e) {}

    function escapeHtml(str) {
      if (!str) return '';
      return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
  }

  // 4. Relative Time Formatter ("⚡ 2 hours ago")
  function updateRelativeTimes() {
    const timeElements = document.querySelectorAll('[data-pub]');
    const now = new Date();

    timeElements.forEach(el => {
      const pubStr = el.getAttribute('data-pub');
      if (!pubStr) return;
      const pubDate = new Date(pubStr);
      if (isNaN(pubDate.getTime())) return;

      const diffSec = Math.floor((now - pubDate) / 1000);
      let text = '';

      if (diffSec < 60) {
        text = '⚡ Just now';
      } else if (diffSec < 3600) {
        const m = Math.floor(diffSec / 60);
        text = `⚡ ${m} min${m > 1 ? 's' : ''} ago`;
      } else if (diffSec < 86400) {
        const h = Math.floor(diffSec / 3600);
        text = `⚡ ${h} hour${h > 1 ? 's' : ''} ago`;
      } else {
        const d = Math.floor(diffSec / 86400);
        text = `⚡ ${d} day${d > 1 ? 's' : ''} ago`;
      }

      el.textContent = text;
    });
  }

  // 5. Real View Counters
  function initRealViewCounters() {
    const NS = 'ainews-krishnavibez';
    const BASE = 'https://abacus.jasoncameron.dev';
    const cache = new Map();

    function toKey(urlOrSlug) {
      let s = (urlOrSlug || '')
        .replace(/^https?:\/\/[^/]+/, '')
        .replace(/^.*\/articles\//, '')
        .replace(/\.html.*$/, '')
        .replace(/[#?].*$/, '')
        .replace(/[^a-zA-Z0-9_-]/g, '-')
        .replace(/^-+|-+$/g, '');
      if (s.length < 3) s = 'article-' + (s || 'home');
      if (s.length > 64) s = s.slice(0, 48) + '-' + s.slice(-15);
      return s;
    }

    function fmt(n) {
      const num = Number(n) || 0;
      if (num >= 1000000) return (num / 1000000).toFixed(1).replace(/\.0$/, '') + 'M';
      if (num >= 1000) return (num / 1000).toFixed(1).replace(/\.0$/, '') + 'K';
      return num.toLocaleString('en-IN');
    }

    async function fetchViews(key, isHit) {
      const cacheKey = (isHit ? 'hit:' : 'get:') + key;
      if (cache.has(cacheKey)) return cache.get(cacheKey);
      const endpoint = isHit ? `${BASE}/hit/${NS}/${key}` : `${BASE}/get/${NS}/${key}`;
      const p = fetch(endpoint)
        .then(r => (r.ok ? r.json() : { value: 0 }))
        .then(d => {
          const val = Number(d && d.value) || 0;
          return val;
        })
        .catch(() => 0);
      cache.set(cacheKey, p);
      return p;
    }

    // Inside individual article page: increment (+1 real view)
    if (window.location.pathname.indexOf('/articles/') !== -1) {
      const key = toKey(window.location.pathname);
      const metaBar = document.querySelector('.meta-bar');
      if (metaBar) {
        let span = metaBar.querySelector('.article-real-views');
        if (!span) {
          span = document.createElement('span');
          span.className = 'article-real-views';
          span.style.cssText = 'color:#a78bfa; font-weight:700;';
          
          span.appendChild(document.createTextNode('👁️ '));
          const strong = document.createElement('strong');
          strong.className = 'real-view-count';
          strong.textContent = '...';
          span.appendChild(strong);
          span.appendChild(document.createTextNode(' views'));
          
          metaBar.appendChild(span);
        }
        fetchViews(key, true).then(count => {
          const el = span.querySelector('.real-view-count');
          if (el) el.textContent = fmt(count > 0 ? count : 1);
        });
      }
    }

    const VIEW_TTL = 5 * 60 * 1000;
    let viewSession;
    try { viewSession = JSON.parse(sessionStorage.getItem('ainews-view-counts') || '{}'); }
    catch (e) { viewSession = {}; }

    function getViewsCached(key) {
      const rec = viewSession[key];
      if (rec && (Date.now() - rec.t) < VIEW_TTL) return Promise.resolve(rec.v);
      return fetchViews(key, false).then(v => {
        viewSession[key] = { t: Date.now(), v: v };
        try { sessionStorage.setItem('ainews-view-counts', JSON.stringify(viewSession)); } catch (e) {}
        return v;
      });
    }

    function paintViewCount(el) {
      const key = el.getAttribute('data-view-key');
      if (!key) return;
      getViewsCached(key).then(count => { el.textContent = fmt(count > 0 ? count : 1); });
    }

    function refreshHomepageCounts() {
      const nodes = Array.prototype.slice.call(document.querySelectorAll('[data-view-key]'));
      if (!nodes.length) return;
      if (!('IntersectionObserver' in window)) {
        nodes.forEach(paintViewCount);
        return;
      }
      const io = new IntersectionObserver(entries => {
        entries.forEach(entry => {
          if (!entry.isIntersecting) return;
          io.unobserve(entry.target);
          paintViewCount(entry.target);
        });
      }, { rootMargin: '200px' });
      nodes.forEach(el => io.observe(el));
    }

    // Homepage Lead Story
    const leadLink = document.querySelector('.lead-story .lead-title a, .lead-story a[href*="/articles/"]');
    const leadByline = document.querySelector('.lead-story .byline-row');
    if (leadLink && leadByline && !leadByline.querySelector('.real-view-count')) {
      const key = toKey(leadLink.getAttribute('href'));
      const dot = document.createElement('span');
      dot.textContent = '•';
      const vSpan = document.createElement('span');
      vSpan.style.cssText = 'color:#a78bfa; font-weight:600;';
      vSpan.appendChild(document.createTextNode('👁️ '));
      const counter = document.createElement('span');
      counter.className = 'real-view-count';
      counter.setAttribute('data-view-key', key);
      counter.textContent = '...';
      vSpan.appendChild(counter);
      vSpan.appendChild(document.createTextNode(' views'));
      
      leadByline.appendChild(dot);
      leadByline.appendChild(vSpan);
    }

    // Homepage Wire Dispatches
    document.querySelectorAll('.wire-item').forEach(item => {
      const a = item.querySelector('a[href*="/articles/"]');
      const meta = item.querySelector('.wire-item-meta');
      if (a && meta && !meta.querySelector('.real-view-count')) {
        const key = toKey(a.getAttribute('href'));
        const vSpan = document.createElement('span');
        vSpan.appendChild(document.createTextNode(' • 👁️ '));
        const counter = document.createElement('span');
        counter.className = 'real-view-count';
        counter.setAttribute('data-view-key', key);
        counter.textContent = '...';
        vSpan.appendChild(counter);
        vSpan.appendChild(document.createTextNode(' views'));
        meta.appendChild(vSpan);
      }
    });

    // Homepage Article Grid Cards
    document.querySelectorAll('.articles-grid .article-card').forEach(card => {
      const a = card.querySelector('.card-title a, a[href*="/articles/"]');
      const meta = card.querySelector('.card-meta');
      if (a && meta && !meta.querySelector('.real-view-count')) {
        const key = toKey(a.getAttribute('href'));
        const dot = document.createElement('span');
        dot.className = 'meta-dot';
        dot.textContent = '•';
        const vSpan = document.createElement('span');
        vSpan.className = 'card-views';
        vSpan.style.cssText = 'color:#a78bfa; font-weight:600;';
        vSpan.appendChild(document.createTextNode('👁️ '));
        const counter = document.createElement('span');
        counter.className = 'real-view-count';
        counter.setAttribute('data-view-key', key);
        counter.textContent = '...';
        vSpan.appendChild(counter);
        vSpan.appendChild(document.createTextNode(' views'));
        
        meta.appendChild(dot);
        meta.appendChild(vSpan);
      }
    });

    refreshHomepageCounts();
    window.addEventListener('pageshow', (e) => {
      if (e.persisted) refreshHomepageCounts();
    });
  }

  // 6. Cookie Consent Banner
  function initCookieConsent() {
    if (localStorage.getItem('ainews_cookie_consent')) return;

    const banner = document.createElement('div');
    banner.id = 'ainews-cookie-banner';
    banner.style.cssText = `
      position: fixed;
      bottom: 20px;
      left: 50%;
      transform: translateX(-50%);
      width: 90%;
      max-width: 680px;
      background: #0d111a;
      border: 1px solid #1c2433;
      box-shadow: 0 10px 30px rgba(0,0,0,0.85);
      border-radius: 12px;
      padding: 16px 22px;
      z-index: 999999;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      font-size: 0.85rem;
      color: #94a3b8;
      backdrop-filter: blur(10px);
    `;

    const textDiv = document.createElement('div');
    textDiv.appendChild(document.createTextNode('🍪 '));
    const strong = document.createElement('strong');
    strong.textContent = 'Privacy & Cookie Notice:';
    textDiv.appendChild(strong);
    textDiv.appendChild(document.createTextNode(' We use cookies to ensure site functionality, analyze readership, and support independent tech journalism via Google AdSense. See our '));
    const link = document.createElement('a');
    link.href = '/privacy';
    link.style.cssText = 'color:#06b6d4; text-decoration:underline;';
    link.textContent = 'Privacy Policy';
    textDiv.appendChild(link);
    textDiv.appendChild(document.createTextNode('.'));
    banner.appendChild(textDiv);

    const btn = document.createElement('button');
    btn.id = 'acceptCookiesBtn';
    btn.style.cssText = `
      background: #06b6d4;
      color: #030712;
      border: none;
      padding: 8px 16px;
      font-weight: 700;
      border-radius: 6px;
      cursor: pointer;
      white-space: nowrap;
      font-size: 0.82rem;
    `;
    btn.textContent = 'Accept';
    banner.appendChild(btn);

    document.body.appendChild(banner);

    btn.addEventListener('click', () => {
      localStorage.setItem('ainews_cookie_consent', 'true');
      banner.style.opacity = '0';
      banner.style.transition = 'opacity 0.3s ease';
      setTimeout(() => banner.remove(), 300);
    });
  }

  // DOM Content Loaded Initializer
  document.addEventListener('DOMContentLoaded', () => {
    cleanUrlHash();
    initSmoothScrollNoHash();
    initInstantSearch();
    updateRelativeTimes();
    initRealViewCounters();
    initCookieConsent();
    setInterval(updateRelativeTimes, 60000);
  });

})();
