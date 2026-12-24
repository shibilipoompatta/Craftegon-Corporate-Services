(function () {
  'use strict';

  var FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
  var ALLOWED_ENTITIES = {
    'pvt-ltd': { label: 'Private Limited Company', serviceId: 'private-limited-company-incorporation', baseFee: 7999, stampDuty: true, node: 'spice-plus', service: 'Private Limited Company Incorporation' },
    'llp': { label: 'Limited Liability Partnership', serviceId: 'llp-registration', baseFee: 6999, stampDuty: false, node: 'llp-form', service: 'LLP Registration' },
    'opc': { label: 'One Person Company', serviceId: 'one-person-company-registration', baseFee: 5999, stampDuty: true, node: 'spice-plus', service: 'One Person Company Registration' },
    'gst': { label: 'GST Registration', serviceId: 'gst-registration', baseFee: 2499, stampDuty: false, node: 'gst-reg', service: 'GST Registration' },
    'trademark': { label: 'Trademark Filing (TM-A)', serviceId: 'trademark-registration-filing', baseFee: 6999, stampDuty: false, node: 'tm-a', service: 'Trademark Registration Filing' }
  };
  var ALLOWED_STATES = ['Maharashtra', 'Delhi', 'Karnataka', 'Kerala', 'Tamil Nadu', 'Gujarat', 'Rajasthan', 'Uttar Pradesh', 'West Bengal', 'Telangana', 'Punjab', 'Haryana'];
  var ALLOWED_CAPS = ['100000', '500000', '1000000', '2500000', '5000000', '10000000', '50000000', '100000000', '100000001'];

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = String(text);
    return n;
  }

  function setLandmarksInert(state) {
    ['main-content', 'ccs-wa-dock', 'ccs-mobile-sticky-bar'].forEach(function (id) {
      var n = document.getElementById(id);
      if (n) n.inert = state;
    });
    var hdr = document.querySelector('header');
    var ftr = document.querySelector('footer');
    if (hdr) hdr.inert = state;
    if (ftr) ftr.inert = state;
  }

  function copyWithFallback(text, btn, defaultLabel) {
    function markOk() {
      btn.textContent = 'Link Copied';
      setTimeout(function () { btn.textContent = defaultLabel; }, 2200);
    }
    function fallbackPrompt() {
      var box = document.createElement('textarea');
      box.value = text;
      box.readOnly = true;
      box.className = 'ccs-control mt-2 text-xs font-mono';
      box.setAttribute('aria-label', 'Copy URL manually');
      if (btn.parentNode && !btn.parentNode.querySelector('[data-copy-fallback]')) {
        box.setAttribute('data-copy-fallback', 'true');
        btn.parentNode.appendChild(box);
        box.select();
      }
      btn.textContent = 'Copy Manually';
      setTimeout(function () { btn.textContent = defaultLabel; }, 2800);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(markOk).catch(fallbackPrompt);
    } else {
      fallbackPrompt();
    }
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
        btn.setAttribute('title', cur === 'gazette' ? 'Switch to Deck dark theme' : 'Switch to Gazette light reading theme');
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
      if (icon) icon.textContent = expanded ? '+' : '\u2212';
      window.dispatchEvent(new CustomEvent('ccs:layout-change'));
    });
  }

  /* 3. Isolated Scroll Progress Rule (zero full-tree custom-property invalidation) */
  function initScrollProgress() {
    var rule = document.querySelector('.ccs-scroll-rule');
    if (!rule) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var ticking = false;
    function update() {
      var max = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
      var p = Math.min(1, Math.max(0, window.scrollY / max));
      rule.style.transform = 'scaleX(' + p.toFixed(4) + ')';
      ticking = false;
    }
    function queue() {
      if (!ticking) {
        ticking = true;
        requestAnimationFrame(update);
      }
    }
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue, { passive: true });
    window.addEventListener('ccs:layout-change', queue);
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

  /* 5. IST-Safe FY Statutory Horizon Strip (explicit calendar dates, zero offset bugs) */
  function initStatutoryHorizon() {
    var host = document.getElementById('ccs-fy-horizon');
    if (!host) return;
    var now = new Date();
    var todayUTC = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    var y = now.getFullYear();
    var m = now.getMonth();

    function makeDate(yr, mo, dy) {
      return { yr: yr, mo: mo, dy: dy, utc: Date.UTC(yr, mo, dy) };
    }
    function nextMonthly(day) {
      var d = makeDate(y, m, day);
      if (d.utc < todayUTC) d = makeDate(y, m + 1, day);
      var tmp = new Date(d.utc);
      return makeDate(tmp.getUTCFullYear(), tmp.getUTCMonth(), tmp.getUTCDate());
    }
    function nextAnnual(monthIdx, day) {
      var d = makeDate(y, monthIdx, day);
      if (d.utc < todayUTC) d = makeDate(y + 1, monthIdx, day);
      return d;
    }
    function nextTdsReturn() {
      var dates = [
        makeDate(y, 0, 31),   /* Q3 (Oct-Dec): 31 Jan */
        makeDate(y, 4, 31),   /* Q4 (Jan-Mar): 31 May */
        makeDate(y, 6, 31),   /* Q1 (Apr-Jun): 31 Jul */
        makeDate(y, 9, 31),   /* Q2 (Jul-Sep): 31 Oct */
        makeDate(y + 1, 0, 31)
      ];
      for (var i = 0; i < dates.length; i++) {
        if (dates[i].utc >= todayUTC) return dates[i];
      }
      return dates[dates.length - 1];
    }

    var items = [
      { code: 'GSTR-1', label: 'Outward Supply Return (Monthly)', date: nextMonthly(11), href: '/gst-advisory/monthly-quarterly-gst-return-filing/' },
      { code: 'GSTR-3B', label: 'Summary Tax & ITC Return (Monthly)', date: nextMonthly(20), href: '/gst-advisory/monthly-quarterly-gst-return-filing/' },
      { code: 'TDS 24Q/26Q', label: 'Quarterly Withholding Return', date: nextTdsReturn(), href: '/direct-tax/tds-registration-quarterly-returns/' },
      { code: 'DIR-3 KYC', label: 'Annual Director KYC', date: nextAnnual(8, 30), href: '/corporate-governance/director-kyc-appointment-resignation/' },
      { code: 'AOC-4', label: 'Financial Statements (30 Sep AGM)', date: nextAnnual(9, 30), href: '/corporate-governance/annual-mca-roc-filings/' },
      { code: 'MGT-7', label: 'Annual Return (30 Sep AGM)', date: nextAnnual(10, 29), href: '/corporate-governance/annual-mca-roc-filings/' }
    ].sort(function (a, b) { return a.date.utc - b.date.utc; });

    var months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
    host.innerHTML = '';
    items.forEach(function (it) {
      var days = Math.round((it.date.utc - todayUTC) / 86400000);
      var countdown = days === 0 ? 'DUE TODAY' : 'T-' + days + 'D';
      var card = el('a', 'ccs-frame p-4 hover:border-ice transition-colors block min-h-[44px]');
      card.href = it.href;
      var top = el('div', 'flex items-center justify-between gap-2 mb-1.5');
      top.appendChild(el('span', 'ccs-mono-tag text-ice font-medium', it.code));
      top.appendChild(el('span', 'ccs-mono-tag ' + (days <= 14 ? 'text-brass' : 'text-ink-muted'), countdown));
      card.appendChild(top);
      card.appendChild(el('p', 'text-xs font-semibold text-ink-primary', it.label));
      card.appendChild(el('p', 'ccs-mono-tag text-ink-muted mt-1', String(it.date.dy).padStart(2, '0') + ' ' + months[it.date.mo] + ' ' + it.date.yr));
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
        host.dispatchEvent(new CustomEvent('ccs:sync-calculator', {
          detail: { state: sVal, capital: cVal, serviceId: meta.serviceId, serviceTitle: meta.service, baseFee: meta.baseFee, stampDuty: meta.stampDuty }
        }));
      });

      window.CCS_PENDING_NODE = meta.node;
      window.dispatchEvent(new CustomEvent('ccs:blueprint-select', {
        detail: { entity: eKey, node: meta.node, state: sVal, capital: cVal, service: meta.service }
      }));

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
      if (statusEl) statusEl.textContent = meta.label + ' | ' + sVal + ' | Synced across map, fee estimate, and inquiry form';
    }

    entSel.addEventListener('change', function () { broadcast(true); });
    stSel.addEventListener('change', function () { broadcast(true); });
    capSel.addEventListener('change', function () { broadcast(true); });
    if (copyBtn) {
      copyBtn.addEventListener('click', function () {
        broadcast(true);
        copyWithFallback(window.location.href, copyBtn, 'Copy Deep Link');
      });
    }
    if (qe || qs || qc) broadcast(false);
  }

  /* 7. Global Command Palette (Ctrl+K / Cmd+K / '/') */
  function initCommandPalette() {
    var modal = document.getElementById('ccs-command-palette');
    if (!modal) return;
    var input = document.getElementById('ccs-palette-input');
    var list = document.getElementById('ccs-palette-results');
    var status = document.getElementById('ccs-palette-status');
    var indexData = null;
    var indexPromise = null;
    var loadError = false;
    var activeIdx = -1;
    var lastTrigger = null;

    input.setAttribute('aria-expanded', 'false');

    function fetchIndex(forceRetry) {
      if (indexData) return Promise.resolve(indexData);
      if (loadError && !forceRetry) return Promise.resolve([]);
      if (indexPromise) return indexPromise;
      loadError = false;
      if (status) status.textContent = 'Loading statutory command index...';
      indexPromise = fetch('/data/command-index.json')
        .then(function (r) {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        })
        .then(function (d) {
          indexData = Array.isArray(d) ? d : (d.items || []);
          indexPromise = null;
          return indexData;
        })
        .catch(function () {
          loadError = true;
          indexPromise = null;
          return [];
        });
      return indexPromise;
    }

    function setActive(idx) {
      var opts = Array.prototype.slice.call(list.querySelectorAll('[role="option"]'));
      if (!opts.length) {
        activeIdx = -1;
        input.removeAttribute('aria-activedescendant');
        return;
      }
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
        status.textContent = 'Unable to load search index. Close and reopen to retry.';
        return;
      }
      var items = indexData || [];
      var q = String(query || '').trim().toLowerCase().slice(0, 80);
      var tokens = q ? q.split(/\s+/).filter(Boolean) : [];
      var matches = !tokens.length ? items.slice(0, 10) : items.filter(function (it) {
        var hay = ((it.title || '') + ' ' + (it.category || '') + ' ' + (it.code || '') + ' ' + (it.keywords || '')).toLowerCase();
        return tokens.every(function (tk) { return hay.indexOf(tk) !== -1; });
      }).slice(0, 14);

      if (!matches.length) {
        status.textContent = 'No matching forms, hubs, or guides for "' + q + '".';
        return;
      }
      status.textContent = matches.length + ' result' + (matches.length === 1 ? '' : 's') + ' available';
      matches.forEach(function (it, i) {
        var href = String(it.url || '/');
        if (href.charAt(0) !== '/') href = '/';
        var li = el('li');
        li.id = 'ccs-pal-opt-' + i;
        li.setAttribute('role', 'option');
        li.setAttribute('aria-selected', 'false');
        li.className = 'ccs-palette-item rounded-md';
        var a = el('a', 'flex items-center justify-between gap-3 px-3 py-2.5 min-h-[44px]');
        a.href = href;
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
      input.setAttribute('aria-expanded', 'true');
      document.body.classList.add('overflow-hidden');
      setLandmarksInert(true);
      input.value = '';
      input.focus();
      fetchIndex(true).then(function () { renderResults(input.value); });
    }

    function closePalette() {
      if (modal.classList.contains('hidden')) return;
      modal.classList.add('hidden');
      modal.setAttribute('aria-hidden', 'true');
      input.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('overflow-hidden');
      setLandmarksInert(false);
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
        var items = Array.prototype.slice.call(modal.querySelectorAll(FOCUSABLE)).filter(function (n) { return n.getClientRects().length > 0 && getComputedStyle(n).visibility !== 'hidden'; });
        if (!items.length) return;
        if (ev.shiftKey && document.activeElement === items[0]) { ev.preventDefault(); items[items.length - 1].focus(); }
        else if (!ev.shiftKey && document.activeElement === items[items.length - 1]) { ev.preventDefault(); items[0].focus(); }
      }
    });

    input.addEventListener('input', function () {
      if (indexData) renderResults(input.value);
    });
  }

  /* 8. Print-Only IST Timestamp Stamper (never overwrites visible footer!) */
  function initPrintStamp() {
    var nodes = document.querySelectorAll('.ccs-print-only [data-print-timestamp]');
    if (!nodes.length) return;
    function stamp() {
      var text;
      try {
        text = 'Generated: ' + new Date().toLocaleString('en-IN', {
          timeZone: 'Asia/Kolkata',
          year: 'numeric',
          month: 'short',
          day: '2-digit',
          hour: '2-digit',
          minute: '2-digit',
          hour12: false
        }) + ' IST';
      } catch (e) {
        text = 'Generated: ' + new Date().toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
      }
      nodes.forEach(function (n) { n.textContent = text; });
    }
    stamp();
    window.addEventListener('beforeprint', stamp);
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
