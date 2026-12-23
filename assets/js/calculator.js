/**
 * CraftEgon Corporate Services — Stamp Duty & Fee Telemetry Engine (v3)
 * =====================================================================
 * Unified ID contract:
 *   #calc-state-select, #calc-capital-select,
 *   #calc-prof-fee, #calc-govt-fee, #calc-stamp-duty, #calc-gst, #calc-total,
 *   #hub-calc-note
 * Govt filing fees are NEVER fabricated: displayed as "At actuals" (numeric 0).
 * Formula: total = baseFee + Math.round(baseFee * 0.18) + stampDuty
 */
(function () {
  'use strict';

  var STAMP_DUTY_RULES = {
    'Maharashtra': function (c) {
      if (c <= 100000) return 200;
      if (c <= 500000) return 1000;
      if (c <= 1000000) return 2000;
      if (c <= 2500000) return 4000;
      if (c <= 5000000) return 7500;
      if (c <= 10000000) return 12000;
      if (c <= 50000000) return 50000;
      if (c <= 100000000) return 100000;
      return 200000;
    },
    'Delhi': function (c) {
      if (c <= 100000) return 200;
      if (c <= 500000) return 400;
      if (c <= 1000000) return 800;
      if (c <= 2500000) return 1500;
      if (c <= 5000000) return 2500;
      if (c <= 10000000) return 4000;
      if (c <= 50000000) return 15000;
      if (c <= 100000000) return 25000;
      return 50000;
    },
    'Karnataka': function (c) {
      if (c <= 100000) return 500;
      if (c <= 500000) return 2000;
      if (c <= 1000000) return 3500;
      if (c <= 2500000) return 6000;
      if (c <= 5000000) return 10000;
      if (c <= 10000000) return 15000;
      if (c <= 50000000) return 60000;
      if (c <= 100000000) return 100000;
      return 200000;
    },
    'Kerala': function (c) {
      if (c <= 100000) return 1000;
      if (c <= 500000) return 3000;
      if (c <= 1000000) return 5000;
      if (c <= 2500000) return 8000;
      if (c <= 5000000) return 12000;
      if (c <= 10000000) return 18000;
      if (c <= 50000000) return 50000;
      if (c <= 100000000) return 80000;
      return 150000;
    },
    'Tamil Nadu': function (c) {
      if (c <= 100000) return 500;
      if (c <= 500000) return 1500;
      if (c <= 1000000) return 3000;
      if (c <= 2500000) return 5000;
      if (c <= 5000000) return 8500;
      if (c <= 10000000) return 13000;
      if (c <= 50000000) return 45000;
      if (c <= 100000000) return 75000;
      return 150000;
    },
    'Gujarat': function (c) {
      if (c <= 100000) return 1000;
      if (c <= 500000) return 2500;
      if (c <= 1000000) return 4000;
      if (c <= 2500000) return 7000;
      if (c <= 5000000) return 11000;
      if (c <= 10000000) return 17000;
      if (c <= 50000000) return 55000;
      if (c <= 100000000) return 90000;
      return 175000;
    },
    'Rajasthan': function (c) {
      if (c <= 100000) return 500;
      if (c <= 500000) return 2000;
      if (c <= 1000000) return 3500;
      if (c <= 2500000) return 6000;
      if (c <= 5000000) return 10000;
      if (c <= 10000000) return 15000;
      if (c <= 50000000) return 50000;
      if (c <= 100000000) return 80000;
      return 160000;
    },
    'Uttar Pradesh': function (c) {
      if (c <= 100000) return 500;
      if (c <= 500000) return 1500;
      if (c <= 1000000) return 2500;
      if (c <= 2500000) return 4500;
      if (c <= 5000000) return 7500;
      if (c <= 10000000) return 12000;
      if (c <= 50000000) return 40000;
      if (c <= 100000000) return 70000;
      return 130000;
    },
    'West Bengal': function (c) {
      if (c <= 100000) return 300;
      if (c <= 500000) return 1000;
      if (c <= 1000000) return 2000;
      if (c <= 2500000) return 3500;
      if (c <= 5000000) return 6000;
      if (c <= 10000000) return 10000;
      if (c <= 50000000) return 35000;
      if (c <= 100000000) return 60000;
      return 110000;
    },
    'Telangana': function (c) {
      if (c <= 100000) return 500;
      if (c <= 500000) return 1500;
      if (c <= 1000000) return 3000;
      if (c <= 2500000) return 5500;
      if (c <= 5000000) return 9000;
      if (c <= 10000000) return 14000;
      if (c <= 50000000) return 48000;
      if (c <= 100000000) return 78000;
      return 150000;
    },
    'Punjab': function (c) {
      if (c <= 100000) return 400;
      if (c <= 500000) return 1200;
      if (c <= 1000000) return 2200;
      if (c <= 2500000) return 4000;
      if (c <= 5000000) return 7000;
      if (c <= 10000000) return 11000;
      if (c <= 50000000) return 38000;
      if (c <= 100000000) return 65000;
      return 120000;
    },
    'Haryana': function (c) {
      if (c <= 100000) return 400;
      if (c <= 500000) return 1200;
      if (c <= 1000000) return 2200;
      if (c <= 2500000) return 4000;
      if (c <= 5000000) return 6500;
      if (c <= 10000000) return 10500;
      if (c <= 50000000) return 36000;
      if (c <= 100000000) return 60000;
      return 115000;
    },
    '_default': function (c) {
      if (c <= 100000) return 500;
      if (c <= 500000) return 1500;
      if (c <= 1000000) return 3000;
      if (c <= 2500000) return 5000;
      if (c <= 5000000) return 8000;
      if (c <= 10000000) return 13000;
      if (c <= 50000000) return 45000;
      if (c <= 100000000) return 75000;
      return 150000;
    }
  };

  var STATES = Object.keys(STAMP_DUTY_RULES).filter(function (s) { return s !== '_default'; });

  var CAPITAL_SLABS = [
    { label: 'INR 1 Lakh', value: 100000 },
    { label: 'INR 5 Lakhs', value: 500000 },
    { label: 'INR 10 Lakhs', value: 1000000 },
    { label: 'INR 25 Lakhs', value: 2500000 },
    { label: 'INR 50 Lakhs', value: 5000000 },
    { label: 'INR 1 Crore', value: 10000000 },
    { label: 'INR 5 Crores', value: 50000000 },
    { label: 'INR 10 Crores', value: 100000000 },
    { label: 'Above INR 10 Crores', value: 100000001 }
  ];

  var GST_RATE = 0.18;

  function formatCurrency(amount) {
    if (isNaN(amount) || amount == null) return '\u20B90';
    var n = Math.round(Number(amount));
    var s = String(Math.abs(n));
    var out = s.length <= 3 ? s : s.slice(0, s.length - 3).replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + s.slice(s.length - 3);
    return (n < 0 ? '-' : '') + '\u20B9' + out;
  }

  function calculateStampDuty(state, authorizedCapital) {
    var cap = Number(authorizedCapital) || 100000;
    var fn = STAMP_DUTY_RULES[state] || STAMP_DUTY_RULES['_default'];
    return fn(cap);
  }

  function calculateTotalFee(baseFee, state, authorizedCapital) {
    var prof = Math.max(0, Math.round(Number(baseFee) || 0));
    var stamp = calculateStampDuty(state, authorizedCapital);
    var gst = Math.round(prof * GST_RATE);
    var total = prof + gst + stamp;
    return {
      professional_fee: prof,
      stamp_duty: stamp,
      gst_amount: gst,
      govt_fees: 0,
      govt_fees_label: 'At actuals',
      total: total
    };
  }

  function setText(el, val) {
    if (el) el.textContent = val;
  }

  function updateArcs(root, res) {
    var sum = Math.max(res.total, 1);
    var pairs = [
      { sel: '[data-arc="prof"]', ratio: res.professional_fee / sum, r: 78 },
      { sel: '[data-arc="stamp"]', ratio: res.stamp_duty / sum, r: 62 },
      { sel: '[data-arc="gst"]', ratio: res.gst_amount / sum, r: 46 }
    ];
    pairs.forEach(function (p) {
      var arc = root.querySelector(p.sel);
      if (!arc) return;
      var circ = 2 * Math.PI * p.r;
      var dash = Math.max(0.02, Math.min(1, p.ratio)) * circ;
      arc.setAttribute('stroke-dasharray', circ.toFixed(1));
      arc.setAttribute('stroke-dashoffset', (circ - dash).toFixed(1));
    });
  }

  function animateValue(el, target) {
    if (!el) return;
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduced) {
      el.textContent = formatCurrency(target);
      el.setAttribute('data-value', String(target));
      return;
    }
    var startVal = Number(el.getAttribute('data-value') || target);
    if (isNaN(startVal) || startVal === target) {
      el.textContent = formatCurrency(target);
      el.setAttribute('data-value', String(target));
      return;
    }
    var t0 = performance.now();
    var dur = 260;
    function step(now) {
      var p = Math.min(1, (now - t0) / dur);
      var eased = 1 - Math.pow(1 - p, 3);
      var curr = Math.round(startVal + (target - startVal) * eased);
      el.textContent = formatCurrency(curr);
      if (p < 1) requestAnimationFrame(step);
      else el.setAttribute('data-value', String(target));
    }
    requestAnimationFrame(step);
  }

  function populateSelect(select, items, defaultVal) {
    if (!select || select.options.length > 0) return;
    items.forEach(function (item) {
      var opt = document.createElement('option');
      if (typeof item === 'string') {
        opt.value = item;
        opt.textContent = item;
      } else {
        opt.value = String(item.value);
        opt.textContent = item.label;
      }
      if (String(opt.value) === String(defaultVal)) opt.selected = true;
      select.appendChild(opt);
    });
  }

  function createEl(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function svgEl(tag, attrs) {
    var n = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.keys(attrs).forEach(function (k) { n.setAttribute(k, String(attrs[k])); });
    return n;
  }

  function buildTelemetryMarkup(container, baseFee, title) {
    container.innerHTML = '';
    var wrap = createEl('div', 'ccs-frame p-5 sm:p-7');

    var head = createEl('div', 'flex flex-wrap items-start justify-between gap-3 pb-5 border-b border-hairline');
    var hLeft = createEl('div');
    hLeft.appendChild(createEl('p', 'ccs-mono-tag text-brass', 'TELEMETRY // STAMP DUTY & COORDINATION'));
    hLeft.appendChild(createEl('h3', 'text-xl font-bold text-ink-primary mt-1', title || 'Indicative Fee Estimator'));
    head.appendChild(hLeft);
    head.appendChild(createEl('span', 'ccs-mono-tag ccs-badge-ice', 'GOVT PORTAL FEES: AT ACTUALS'));
    wrap.appendChild(head);

    var grid = createEl('div', 'grid grid-cols-1 lg:grid-cols-12 gap-6 pt-6 items-center');

    var controlsCol = createEl('div', 'lg:col-span-5 space-y-4');
    var stWrap = createEl('div');
    var stLabel = createEl('label', 'block text-xs font-mono uppercase tracking-wider text-ink-muted mb-1.5', 'Incorporation State');
    stLabel.setAttribute('for', 'calc-state-select');
    var stSel = createEl('select', 'ccs-control');
    stSel.id = 'calc-state-select';
    stWrap.appendChild(stLabel);
    stWrap.appendChild(stSel);

    var capWrap = createEl('div');
    var capLabel = createEl('label', 'block text-xs font-mono uppercase tracking-wider text-ink-muted mb-1.5', 'Authorized Capital Slab');
    capLabel.setAttribute('for', 'calc-capital-select');
    var capSel = createEl('select', 'ccs-control');
    capSel.id = 'calc-capital-select';
    capWrap.appendChild(capLabel);
    capWrap.appendChild(capSel);

    var actionRow = createEl('div', 'flex flex-wrap gap-2 pt-2');
    var printBtn = createEl('button', 'ccs-btn-ghost text-xs', 'Export Brief (Print / PDF)');
    printBtn.type = 'button';
    printBtn.setAttribute('data-print-brief', 'true');
    printBtn.addEventListener('click', function () { window.print(); });
    var waBtn = createEl('a', 'ccs-btn-primary text-xs', 'Confirm Breakdown');
    waBtn.href = 'https://wa.me/918606918247';
    waBtn.target = '_blank';
    waBtn.rel = 'noopener noreferrer';
    waBtn.setAttribute('data-calc-wa', 'true');
    actionRow.appendChild(waBtn);
    actionRow.appendChild(printBtn);

    controlsCol.appendChild(stWrap);
    controlsCol.appendChild(capWrap);
    controlsCol.appendChild(actionRow);

    var gaugeCol = createEl('div', 'lg:col-span-3 flex flex-col items-center justify-center');
    var svg = svgEl('svg', { viewBox: '0 0 200 200', width: '188', height: '188', role: 'img', 'aria-label': 'Radial fee proportion telemetry gauge' });
    [{ r: 78, key: 'prof', color: 'var(--accent-ice)' }, { r: 62, key: 'stamp', color: 'var(--accent-brass)' }, { r: 46, key: 'gst', color: 'var(--status-live-dot)' }].forEach(function (ring) {
      svg.appendChild(svgEl('circle', { cx: 100, cy: 100, r: ring.r, fill: 'none', 'stroke-width': 9, class: 'ccs-arc-track' }));
      var arc = svgEl('circle', { cx: 100, cy: 100, r: ring.r, fill: 'none', 'stroke-width': 9, 'stroke-linecap': 'round', stroke: ring.color, transform: 'rotate(-90 100 100)', class: 'ccs-arc-fill', 'data-arc': ring.key });
      svg.appendChild(arc);
    });
    var centerLbl = svgEl('text', { x: 100, y: 94, 'text-anchor': 'middle', fill: 'var(--ink-muted)', 'font-family': 'DM Mono, monospace', 'font-size': 10 });
    centerLbl.textContent = 'INDICATIVE';
    var centerVal = svgEl('text', { x: 100, y: 112, 'text-anchor': 'middle', fill: 'var(--ink-primary)', 'font-family': 'DM Mono, monospace', 'font-size': 13, 'font-weight': 500, 'data-gauge-center': 'true' });
    centerVal.textContent = formatCurrency(baseFee);
    svg.appendChild(centerLbl);
    svg.appendChild(centerVal);
    gaugeCol.appendChild(svg);

    var legend = createEl('div', 'flex flex-wrap justify-center gap-x-3 gap-y-1 mt-2 text-[11px] font-mono text-ink-muted');
    [{ c: 'bg-ice', t: 'FEE' }, { c: 'bg-brass', t: 'STAMP' }, { c: 'bg-live-dot', t: 'GST' }].forEach(function (l) {
      var item = createEl('span', 'inline-flex items-center gap-1');
      item.appendChild(createEl('span', 'w-2 h-2 rounded-full ' + l.c));
      item.appendChild(createEl('span', '', l.t));
      legend.appendChild(item);
    });
    gaugeCol.appendChild(legend);

    var breakdownCol = createEl('div', 'lg:col-span-4 space-y-2.5 font-mono tabular-nums');
    var rows = [
      { label: 'Coordination Fee', id: 'calc-prof-fee', color: 'text-ink-primary' },
      { label: 'GST (18% on Fee)', id: 'calc-gst', color: 'text-ink-primary' },
      { label: 'State Stamp Duty (Est.)', id: 'calc-stamp-duty', color: 'text-brass' },
      { label: 'Govt Portal Fees', id: 'calc-govt-fee', color: 'text-ink-muted' }
    ];
    rows.forEach(function (r) {
      var row = createEl('div', 'flex items-center justify-between gap-3 py-1.5 border-b border-hairline text-xs');
      row.appendChild(createEl('span', 'text-ink-muted font-sans font-medium', r.label));
      var val = createEl('span', r.color + ' font-medium', r.id === 'calc-govt-fee' ? 'At actuals' : '\u20B90');
      val.id = r.id;
      row.appendChild(val);
      breakdownCol.appendChild(row);
    });
    var totRow = createEl('div', 'flex items-baseline justify-between gap-3 pt-2');
    totRow.appendChild(createEl('span', 'text-xs uppercase tracking-wider text-ink-secondary font-sans font-bold', 'Indicative Total'));
    var totVal = createEl('span', 'text-2xl font-medium text-ice', '\u20B90');
    totVal.id = 'calc-total';
    totRow.appendChild(totVal);
    breakdownCol.appendChild(totRow);

    var note = createEl('p', 'text-xs text-ink-muted leading-relaxed pt-1', 'Actual MCA V3 / portal fees apply separately by state and slab.');
    note.id = 'hub-calc-note';
    breakdownCol.appendChild(note);

    grid.appendChild(controlsCol);
    grid.appendChild(gaugeCol);
    grid.appendChild(breakdownCol);
    wrap.appendChild(grid);
    container.appendChild(wrap);
  }

  function bindInstance(root, baseFee) {
    var stSel = document.getElementById('calc-state-select');
    var capSel = document.getElementById('calc-capital-select');
    if (!stSel || !capSel) return;

    populateSelect(stSel, STATES, 'Kerala');
    populateSelect(capSel, CAPITAL_SLABS, '100000');

    var profEl = document.getElementById('calc-prof-fee');
    var govtEl = document.getElementById('calc-govt-fee');
    var stampEl = document.getElementById('calc-stamp-duty');
    var gstEl = document.getElementById('calc-gst');
    var totalEl = document.getElementById('calc-total');
    var noteEl = document.getElementById('hub-calc-note');
    var gaugeCenter = root.querySelector('[data-gauge-center]');
    var waLink = root.querySelector('[data-calc-wa]');

    function recompute() {
      var st = stSel.value || 'Kerala';
      var cap = Number(capSel.value) || 100000;
      var effectiveBase = Number(root.getAttribute('data-base-fee') || baseFee || 7999);
      var res = calculateTotalFee(effectiveBase, st, cap);

      setText(profEl, formatCurrency(res.professional_fee));
      setText(gstEl, formatCurrency(res.gst_amount));
      setText(stampEl, formatCurrency(res.stamp_duty));
      setText(govtEl, res.govt_fees_label);
      animateValue(totalEl, res.total);
      if (gaugeCenter) gaugeCenter.textContent = formatCurrency(res.total);
      setText(noteEl, 'Formula: Coordination Fee + 18% GST + Indicative ' + st + ' Stamp Duty. Actual MCA V3 / portal fees apply separately by state and slab.');
      updateArcs(root, res);

      if (waLink) {
        var msg = 'Hello CraftEgon Desk, I checked the indicative fee estimator for ' + st + ' (Capital: INR ' + cap + '). Estimated coordination + stamp duty + GST: ' + formatCurrency(res.total) + ' (govt portal fees at actuals). Please confirm exact challans.';
        waLink.setAttribute('href', 'https://wa.me/918606918247?text=' + encodeURIComponent(msg));
      }

      if (window.CCSAnalytics && typeof window.CCSAnalytics.trackEvent === 'function') {
        window.CCSAnalytics.trackEvent('calculator_updated', { state: st, capital_slab: cap });
      }
    }

    stSel.addEventListener('change', recompute);
    capSel.addEventListener('change', recompute);
    root.addEventListener('ccs:sync-calculator', function (ev) {
      if (ev.detail && ev.detail.state && STAMP_DUTY_RULES[ev.detail.state]) stSel.value = ev.detail.state;
      if (ev.detail && ev.detail.capital) capSel.value = String(ev.detail.capital);
      if (ev.detail && ev.detail.baseFee != null) root.setAttribute('data-base-fee', String(ev.detail.baseFee));
      recompute();
    });

    recompute();
  }

  function initCalculator(containerId, opts) {
    var target = typeof containerId === 'string' ? document.getElementById(containerId) : containerId;
    if (!target) return;
    var baseFee = (opts && opts.baseFee != null) ? Number(opts.baseFee) : Number(target.getAttribute('data-base-fee') || 7999);
    var title = (opts && opts.title) || target.getAttribute('data-calc-title') || 'Indicative Fee & Stamp Duty Estimator';
    target.setAttribute('data-base-fee', String(baseFee));
    buildTelemetryMarkup(target, baseFee, title);
    bindInstance(target, baseFee);
  }

  function autoInit() {
    var declared = document.querySelectorAll('[data-ccs-calculator]');
    if (declared.length) {
      var first = declared[0];
      initCalculator(first, {
        baseFee: Number(first.getAttribute('data-base-fee') || 7999),
        title: first.getAttribute('data-calc-title') || 'Indicative Fee & Stamp Duty Estimator'
      });
      return;
    }
    var staticSt = document.getElementById('calc-state-select');
    if (staticSt) {
      var host = staticSt.closest('[data-calc-host]') || staticSt.parentElement.parentElement || document.body;
      bindInstance(host, Number(host.getAttribute('data-base-fee') || 7999));
    }
  }

  window.CCSCalculator = {
    STAMP_DUTY_RULES: STAMP_DUTY_RULES,
    STATES: STATES,
    CAPITAL_SLABS: CAPITAL_SLABS,
    formatCurrency: formatCurrency,
    calculateStampDuty: calculateStampDuty,
    calculateTotalFee: calculateTotalFee,
    initCalculator: initCalculator
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', autoInit);
  else autoInit();
})();
