(function () {
  'use strict';

  var FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
  var ALLOWED_ENTITIES = { 'pvt-ltd': { label: 'Private Limited Company', baseFee: 7999, node: 'spice-plus', service: 'Private Limited Company Incorporation' }, 'llp': { label: 'Limited Liability Partnership', baseFee: 5999, node: 'llp-form', service: 'LLP Registration' }, 'opc': { label: 'One Person Company', baseFee: 6999, node: 'spice-plus', service: 'One Person Company Incorporation' }, 'gst': { label: 'GST Registration', baseFee: 1499, node: 'gst-reg', service: 'GST Registration' }, 'trademark': { label: 'Trademark Filing (TM-A)', baseFee: 1999, node: 'tm-a', service: 'Trademark Registration Filing' } };
  var ALLOWED_STATES = ['Maharashtra', 'Delhi', 'Karnataka', 'Kerala', 'Tamil Nadu', 'Gujarat', 'Rajasthan', 'Uttar Pradesh', 'West Bengal', 'Telangana', 'Punjab', 'Haryana'];
  var ALLOWED_CAPS = ['100000', '500000', '1000000', '2500000', '5000000', '10000000', '50000000', '100000000'];

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = String(text);
    return n;
  }

  /* 1. Polarity Toggle (deck <-> gazette) */
  function initPolarityToggle() {
    function syncButtons() {
      var cur = document.documentElement.getAttribute('data-polarity') === 'gazette' ? 'gazette' : 'deck';
      document.querySelectorAll('[data-polarity-toggle]').forEach(function (btn) {
        btn.setAttribute('aria-pressed', cur === 'gazette' ? 'true' : 'false');
        var lbl = btn.querySelector('[data-polarity-label]');
        if (lbl) lbl.textContent = cur === 'gazette' ? 'Deck' : 'Gazette';
        btn.setAttribute('aria-label', cur === 'gazette' ? 'Switch to Deck dark theme' : 'Switch to Gazette light reading theme');
      });
    }
    syncButtons();
    document.addEventListener('click', function (ev) {
      var btn = ev.target.closest('[data-polarity-toggle]');
      if (!btn) return;
      var cur = document.documentElement.getAttribute('data-polarity') === 'gazette' ? 'gazette' : 'deck';
      var next = cur === 'deck' ? 'gazette' : 'deck';
      document.documentElement.setAttribute('data-polarity', next);
      try { localStorage.setItem('ccs_polarity', next); } catch (e) { /* noop */ }
      syncButtons();
      window.dispatchEvent(new CustomEvent('ccs:polarity-change', { detail: { polarity: next } }));
    });
  }

  /* 2. Delegated FAQ Accordion (zero inline onclick) */
  function initAccordions() {
    document.addEventListener('click', function (ev) {
      var btn = ev.target.closest('[data-faq-target]');
      if (!btn) return;
      var id = btn.getAttribute('data-faq-target');
      var panel = id ? document.getElementById(id) : null;
      if (!panel) return;
      var expanded = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', expanded ? 'false' : 'true');
      panel.hidden = expanded;
      var icon = btn.querySelector('[data-faq-icon]');
      if (icon) icon.textContent = expanded ? '+' : '-';
    });
  }

  /* 3. Passive rAF --scroll-p optical strata */
  function initScrollProgress() {
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var ticking = false;
    function update() {
      var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      var p = Math.min(1, Math.max(0, window.scrollY / max));
      document.documentElement.style.setProperty('--scroll-p', p.toFixed(4));
      ticking = false;
    }
    window.addEventListener('scroll', function () {
      if (!ticking) {
        ticking = true;
        requestAnimationFrame(update);
      }
    }, { passive: true });
    update();
  }

  /* 4. Right-edge Section Index Rail */
  function initSectionRail() {
    var rail = document.querySelector('.ccs-section-rail');
    if (!rail || !('IntersectionObserver' in window)) return;
    var links = Array.prototype.slice.call(rail.querySelectorAll('a[href^="#"]'));
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var id = '#' + entry.target.id;
        links.forEach(function (a) { a.classList.toggle('is-current', a.getAttribute('href') === id); });
      });
    }, { rootMargin: '-35% 0px -55% 0px' });
    links.forEach(function (a) {
      var t = document.getElementById(a.getAttribute('href').slice(1));
      if (t) obs.observe(t);
    });
  }

  /* 5. Deterministic FY Statutory Horizon Strip */
  function initStatutoryHorizon() {
    var host = document.getElementById('ccs-fy-horizon');
    if (!host) return;
    var now = new Date();
    var y = now.getFullYear();
    var m = now.getMonth();
    function nextMonthly(day) {
      var d = new Date(y, m, day);
      if (d < now) d = new Date(y, m + 1, day);
      return d;
    }
    function nextAnnual(monthIdx, day) {
      var d = new Date(y, monthIdx, day);
      if (d < now) d = new Date(y + 1, monthIdx, day);
      return d;
    }
    function nextQuarterEnd(offsetDays) {
      var qStarts = [new Date(y, 0, 1), new Date(y, 3, 1), new Date(y, 6, 1), new Date(y, 9, 1), new Date(y + 1, 0, 1)];
      for (var i = 0; i < qStarts.length; i++) {
        var due = new Date(qStarts[i].getTime() + offsetDays * 86400000);
        if (due >= now) return due;
      }
      return new Date(y + 1, 0, offsetDays);
    }
    var items = [
      { code: 'GSTR-1', label: 'Outward Supply Return', date: nextMonthly(11), href: '/gst-advisory/monthly-quarterly-gst-return-filing/' },
      { code: 'GSTR-3B', label: 'Summary Tax & ITC Return', date: nextMonthly(20), href: '/gst-advisory/monthly-quarterly-gst-return-filing/' },
      { code: 'TDS 24Q/26Q', label: 'Quarterly Withholding Return', date: nextQuarterEnd(30), href: '/direct-tax/tds-registration-quarterly-returns/' },
      { code: 'DIR-3 KYC', label: 'Annual Director KYC', date: nextAnnual(8, 30), href: '/corporate-governance/director-kyc-appointment-resignation/' },
      { code: 'AOC-4', label: 'Financial Statements (30d post-AGM)', date: nextAnnual(9, 29), href: '/corporate-governance/annual-mca-roc-filings/' },
      { code: 'MGT-7', label: 'Annual Return (60d post-AGM)', date: nextAnnual(10, 29), href: '/corporate-governance/annual-mca-roc-filings/' }
    ].sort(function (a, b) { return a.date - b.date; });

    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    host.innerHTML = '';
    items.forEach(function (it) {
      var days = Math.max(0, Math.ceil((it.date.getTime() - now.getTime()) / 86400000));
      var card = el('a', 'ccs-frame p-4 hover:border-ice transition-colors block min-h-[44px]');
      card.href = it.href;
      var top = el('div', 'flex items-center justify-between gap-2 mb-1.5');
      top.appendChild(el('span', 'ccs-mono-tag text-ice font-medium', it.code));
      top.appendChild(el('span', 'ccs-mono-tag ' + (days <= 14 ? 'text-brass' : 'text-ink-muted'), 'T-' + days + 'D'));
      card.appendChild(top);
      card.appendChild(el('p', 'text-xs font-semibold text-ink-primary', it.label));
      card.appendChild(el('p', 'ccs-mono-tag text-ink-muted mt-1', String(it.date.getDate()).padStart(2, '0') + ' ' + months[it.date.getMonth()] + ' ' + it.date.getFullYear()));
      host.appendChild(card);
    });
  }

  /* 6. Entity Blueprint Selector + Strict Allowlisted URLSearchParams Sync */
  function initBlueprintSelector() {
    var form = document.getElementById('ccs-blueprint-selector');
    if (!form) return;
    var entSel = document.getElementById('bp-entity');
    var stSel = document.getElementById('bp-state');
    var capSel = document.getElementById('bp-capital');
    var copyBtn = document.getElementById('bp-copy-link');
    var statusEl = document.getElementById('bp-status');
    if (!entSel || !stSel || !capSel) return;

    var params = new URLSearchParams(window.location.search);
    var qe = params.get('entity');
    var qs = params.get('state');
    var qc = params.get('cap');
    if (qe && ALLOWED_ENTITIES[qe]) entSel.value = qe;
    if (qs && ALLOWED_STATES.indexOf(qs) !== -1) stSel.value = qs;
    if (qc && ALLOWED_CAPS.indexOf(qc) !== -1) capSel.value = qc;

    function broadcast(updateUrl) {
      var eKey = ALLOWED_ENTITIES[entSel.value] ? entSel.value : 'pvt-ltd';
      var meta = ALLOWED_ENTITIES[eKey];
      var sVal = ALLOWED_STATES.indexOf(stSel.value) !== -1 ? stSel.value : 'Kerala';
      var cVal = ALLOWED_CAPS.indexOf(capSel.value) !== -1 ? capSel.value : '1000000';

      if (updateUrl && window.history && window.history.replaceState) {
        var nextUrl = window.location.pathname + '?entity=' + encodeURIComponent(eKey) + '&state=' + encodeURIComponent(sVal) + '&cap=' + encodeURIComponent(cVal) + window.location.hash;
        window.history.replaceState(null, '', nextUrl);
      }

      document.querySelectorAll('[data-ccs-calculator], [data-calc-host]').forEach(function (host) {
        host.dispatchEvent(new CustomEvent('ccs:sync-calculator', { detail: { state: sVal, capital: cVal, baseFee: meta.baseFee } }));
      });
      var calcSt = document.getElementById('calc-state-select');
      var calcCap = document.getElementById('calc-capital-select');
      if (calcSt && calcSt.value !== sVal) { calcSt.value = sVal; calcSt.dispatchEvent(new Event('change')); }
      if (calcCap && calcCap.value !== cVal) { calcCap.value = cVal; calcCap.dispatchEvent(new Event('change')); }

      window.dispatchEvent(new CustomEvent('ccs:blueprint-select', { detail: { entity: eKey, node: meta.node, state: sVal, capital: cVal, service: meta.service } }));

      var heroForm = document.getElementById('hero-dispatch-form');
      if (heroForm) {
        heroForm.setAttribute('data-service', meta.service);
        var stateInp = heroForm.querySelector('[name="state"]');
        var entInp = heroForm.querySelector('[name="entity"]');
        var capInp = heroForm.querySelector('[name="capital"]');
        if (stateInp) stateInp.value = sVal;
        if (entInp) entInp.value = meta.label;
        if (capInp) capInp.value = cVal;
      }
      if (statusEl) statusEl.textContent = meta.label + ' | ' + sVal + ' | Synced across Constellation, Calculator & Dispatch';
    }

    entSel.addEventListener('change', function () { broadcast(true); });
    stSel.addEventListener('change', function () { broadcast(true); });
    capSel.addEventListener('change', function () { broadcast(true); });
    if (copyBtn) {
      copyBtn.addEventListener('click', function () {
        broadcast(true);
        var shareUrl = window.location.href;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(shareUrl).then(function () {
            copyBtn.textContent = 'Link Copied';
            setTimeout(function () { copyBtn.textContent = 'Copy Deep Link'; }, 2000);
          });
        }
      });
    }
    if (qe || qs || qc) setTimeout(function () { broadcast(false); }, 60);
  }

  /* 7. Global Command Palette (Ctrl+K / Cmd+K / '/') */
  function initCommandPalette() {
    var modal = document.getElementById('ccs-command-palette');
    if (!modal) return;
    var input = document.getElementById('ccs-palette-input');
    var list = document.getElementById('ccs-palette-results');
    var status = document.getElementById('ccs-palette-status');
    var indexData = null;
    var loading = false;
    var loadError = false;
    var activeIdx = -1;
    var lastTrigger = null;

    function fetchIndex() {
      if (indexData) return Promise.resolve(indexData);
      if (loading) return new Promise(function (res) { setTimeout(function () { res(indexData || []); }, 180); });
      loading = true;
      loadError = false;
      if (status) status.textContent = 'Loading statutory command index...';
      return fetch('/data/command-index.json')
        .then(function (r) {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        })
        .then(function (d) {
          indexData = Array.isArray(d) ? d : (d.items || []);
          loading = false;
          return indexData;
        })
        .catch(function () {
          loading = false;
          loadError = true;
          return [];
        });
    }

    function setActive(idx) {
      var opts = Array.prototype.slice.call(list.querySelectorAll('[role="option"]'));
      if (!opts.length) { activeIdx = -1; input.removeAttribute('aria-activedescendant'); return; }
      activeIdx = ((idx % opts.length) + opts.length) % opts.length;
      opts.forEach(function (o, i) { o.setAttribute('aria-selected', i === activeIdx ? 'true' : 'false'); });
      input.setAttribute('aria-activedescendant', opts[activeIdx].id);
      opts[activeIdx].scrollIntoView({ block: 'nearest' });
    }

    function renderResults(query) {
      list.innerHTML = '';
      activeIdx = -1;
      input.removeAttribute('aria-activedescendant');
      if (loadError) {
        status.textContent = 'Unable to load command index. Check your connection and try again.';
        return;
      }
      var items = indexData || [];
      var q = String(query || '').trim().toLowerCase();
      var matches = !q ? items.slice(0, 10) : items.filter(function (it) {
        var hay = ((it.title || '') + ' ' + (it.category || '') + ' ' + (it.code || '') + ' ' + (it.keywords || '')).toLowerCase();
        return hay.indexOf(q) !== -1;
      }).slice(0, 14);

      if (!matches.length) {
        status.textContent = 'No matching statutory forms, hubs, or guides for "' + query + '".';
        return;
      }
      status.textContent = matches.length + ' result' + (matches.length === 1 ? '' : 's') + ' available';
      matches.forEach(function (it, i) {
        var li = el('li');
        li.id = 'ccs-pal-opt-' + i;
        li.setAttribute('role', 'option');
        li.setAttribute('aria-selected', 'false');
        li.className = 'ccs-palette-item rounded-md';
        var a = el('a', 'flex items-center justify-between gap-3 px-3 py-2.5 min-h-[44px]');
        a.href = it.url || '/';
        var left = el('div', 'min-w-0');
        left.appendChild(el('p', 'text-sm font-semibold text-ink-primary truncate', it.title || 'Page'));
        left.appendChild(el('p', 'text-xs text-ink-muted truncate', it.category || 'Statutory Reference'));
        a.appendChild(left);
        if (it.code) a.appendChild(el('span', 'ccs-mono-tag ccs-badge-ice shrink-0', it.code));
        li.appendChild(a);
        list.appendChild(li);
      });
      setActive(0);
    }

    function openPalette(trigger) {
      lastTrigger = trigger || document.activeElement;
      modal.classList.remove('hidden');
      modal.setAttribute('aria-hidden', 'false');
      document.body.classList.add('overflow-hidden');
      input.value = '';
      input.focus();
      fetchIndex().then(function () { renderResults(input.value); });
    }

    function closePalette() {
      if (modal.classList.contains('hidden')) return;
      modal.classList.add('hidden');
      modal.setAttribute('aria-hidden', 'true');
      document.body.classList.remove('overflow-hidden');
      if (lastTrigger && typeof lastTrigger.focus === 'function') lastTrigger.focus();
    }

    document.addEventListener('click', function (ev) {
      var trig = ev.target.closest('[data-command-trigger]');
      if (trig) { ev.preventDefault(); openPalette(trig); return; }
      if (ev.target.closest('[data-command-close]') || ev.target === modal) closePalette();
    });

    document.addEventListener('keydown', function (ev) {
      var tag = ev.target && ev.target.tagName ? ev.target.tagName.toLowerCase() : '';
      var typing = tag === 'input' || tag === 'textarea' || tag === 'select' || (ev.target && ev.target.isContentEditable);
      if (ev.key === 'Escape' && !modal.classList.contains('hidden')) {
        ev.preventDefault();
        closePalette();
        return;
      }
      if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') {
        ev.preventDefault();
        if (modal.classList.contains('hidden')) openPalette(document.activeElement);
        else closePalette();
        return;
      }
      if (ev.key === '/' && !typing && modal.classList.contains('hidden')) {
        ev.preventDefault();
        openPalette(document.activeElement);
      }
    });

    modal.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') { ev.preventDefault(); closePalette(); return; }
      if (ev.key === 'ArrowDown') { ev.preventDefault(); setActive(activeIdx + 1); return; }
      if (ev.key === 'ArrowUp') { ev.preventDefault(); setActive(activeIdx - 1); return; }
      if (ev.key === 'Enter' && document.activeElement === input && activeIdx >= 0) {
        var opt = list.querySelector('#ccs-pal-opt-' + activeIdx + ' a');
        if (opt) { ev.preventDefault(); window.location.href = opt.getAttribute('href'); }
        return;
      }
      if (ev.key === 'Tab') {
        var items = Array.prototype.slice.call(modal.querySelectorAll(FOCUSABLE)).filter(function (n) { return n.offsetParent !== null; });
        if (!items.length) return;
        if (ev.shiftKey && document.activeElement === items[0]) { ev.preventDefault(); items[items.length - 1].focus(); }
        else if (!ev.shiftKey && document.activeElement === items[items.length - 1]) { ev.preventDefault(); items[0].focus(); }
      }
    });

    input.addEventListener('input', function () {
      if (indexData) renderResults(input.value);
      else fetchIndex().then(function () { renderResults(input.value); });
    });

    if ('requestIdleCallback' in window) requestIdleCallback(function () { fetchIndex(); }, { timeout: 2500 });
  }

  /* 8. Print ISO Timestamp Stamper */
  function initPrintStamp() {
    var nodes = document.querySelectorAll('[data-print-timestamp]');
    if (!nodes.length) return;
    var iso = new Date().toISOString();
    nodes.forEach(function (n) { n.textContent = 'Generated: ' + iso; });
  }

  function init() {
    initPolarityToggle();
    initAccordions();
    initScrollProgress();
    initSectionRail();
    initStatutoryHorizon();
    initBlueprintSelector();
    initCommandPalette();
    initPrintStamp();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
