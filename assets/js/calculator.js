/**
 * CraftEgon Corporate Services - Service-Aware Fee Estimator (v3.2)
 * Loads all 60 services from /data/service-fees.json, labels the active
 * service explicitly, shows share-capital stamp duty controls only for
 * eligible incorporation/capital filings, and updates SVG gauges.
 */
(function () {
  'use strict';

  var SLAB_LIMITS = [100000, 500000, 1000000, 2500000, 5000000, 10000000, 50000000, 100000000];
  var STAMP_TABLE = {
    'Maharashtra': [200, 1000, 2000, 4000, 7500, 12000, 50000, 100000, 20000],
    'Delhi': [200, 400, 800, 1500, 2500, 4000, 15000, 25000, 50000],
    'Karnataka': [500, 2000, 3500, 6000, 10000, 15000, 60000, 100000, 20000],
    'Kerala': [1000, 3000, 5000, 8000, 12000, 18000, 55000, 90000, 180000],
    'Tamil Nadu': [500, 1500, 3000, 5500, 9000, 15000, 45000, 80000, 150000],
    'Gujarat': [500, 1500, 2500, 4500, 7500, 12500, 40000, 70000, 140000],
    'Rajasthan': [500, 2000, 4000, 7000, 11000, 16000, 50000, 85000, 160000],
    'Uttar Pradesh': [500, 1500, 2500, 5000, 8000, 13000, 45000, 75000, 150000],
    'West Bengal': [300, 1200, 2200, 4000, 6500, 11000, 38000, 65000, 125000],
    'Telangana': [500, 1500, 3000, 5500, 9000, 15000, 45000, 80000, 150000],
    'Punjab': [500, 1500, 3000, 5500, 9500, 15000, 48000, 82000, 155000],
    'Haryana': [200, 900, 1800, 4000, 6500, 10500, 36000, 60000, 115000]
  };
  var STATES = Object.keys(STAMP_TABLE);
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
  var feesPromise = null;

  function loadServiceFees() {
    if (!feesPromise) {
      feesPromise = fetch('/data/service-fees.json')
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (d) { return (d && Array.isArray(d.services)) ? d.services : []; })
        .catch(function () { return []; });
    }
    return feesPromise;
  }

  function formatCurrency(amount) {
    if (isNaN(amount) || amount == null) return '\u20B90';
    var n = Math.round(Number(amount));
    var s = String(Math.abs(n));
    var out = s.length <= 3 ? s : s.slice(0, s.length - 3).replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + s.slice(s.length - 3);
    return (n < 0 ? '-' : '') + '\u20B9' + out;
  }

  function calculateStampDuty(state, cap) {
    var row = STAMP_TABLE[state];
    if (!row) return null;
    var val = Number(cap) || 100000;
    for (var i = 0; i < SLAB_LIMITS.length; i++) {
      if (val <= SLAB_LIMITS[i]) return row[i];
    }
    return row[row.length - 1];
  }

  function calculateTotalFee(baseFee, state, authorizedCapital, stampDutyApplicable) {
    var applyStamp = stampDutyApplicable !== false;
    var prof = Math.max(0, Math.round(Number(baseFee) || 0));
    var rawStamp = applyStamp ? calculateStampDuty(state, authorizedCapital) : 0;
    var stamp = rawStamp == null ? 0 : rawStamp;
    var gst = Math.round(prof * GST_RATE);
    return {
      professional_fee: prof,
      stamp_duty: stamp,
      stamp_duty_applicable: applyStamp,
      stamp_duty_label: applyStamp ? (rawStamp == null ? 'Quote required' : formatCurrency(stamp)) : 'Not applicable',
      gst_amount: gst,
      govt_fees: 0,
      govt_fees_label: 'At actuals',
      total: prof + gst + stamp
    };
  }

  function setText(el, val) {
    if (el) el.textContent = val;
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

  function populateServiceSelect(select, services, scope, selectedId) {
    if (!select || !services.length) return;
    var grouped = {};
    var order = [];
    services.forEach(function (svc) {
      if (!grouped[svc.cat]) {
        grouped[svc.cat] = { label: svc.catLabel || svc.cat, items: [] };
        order.push(svc.cat);
      }
      grouped[svc.cat].items.push(svc);
    });
    if (scope && scope !== 'all' && grouped[scope]) {
      order = [scope].concat(order.filter(function (c) { return c !== scope; }));
    }
    select.innerHTML = '';
    order.forEach(function (cat) {
      var grp = document.createElement('optgroup');
      grp.label = grouped[cat].label + ' (' + grouped[cat].items.length + ')';
      grouped[cat].items.forEach(function (svc) {
        var opt = document.createElement('option');
        opt.value = svc.id;
        opt.textContent = svc.title + ' (' + formatCurrency(svc.fee) + ')';
        if (svc.id === selectedId) opt.selected = true;
        grp.appendChild(opt);
      });
      select.appendChild(grp);
    });
  }

  function updateArcs(root, res) {
    var sum = Math.max(res.total, 1);
    [
      { sel: '[data-arc="prof"]', ratio: res.professional_fee / sum, r: 78 },
      { sel: '[data-arc="stamp"]', ratio: res.stamp_duty_applicable ? (res.stamp_duty / sum) : 0, r: 62 },
      { sel: '[data-arc="gst"]', ratio: res.gst_amount / sum, r: 46 }
    ].forEach(function (p) {
      var arc = root.querySelector(p.sel);
      if (!arc) return;
      var circ = 2 * Math.PI * p.r;
      var dash = p.ratio <= 0 ? 0 : Math.max(0.02, Math.min(1, p.ratio)) * circ;
      arc.setAttribute('stroke-dasharray', circ.toFixed(1));
      arc.setAttribute('stroke-dashoffset', (circ - dash).toFixed(1));
    });
  }

  function buildTelemetryMarkup(container, initial, idx) {
    var suffix = idx > 0 ? '-' + idx : '';
    container.innerHTML = '';
    var wrap = createEl('div', 'ccs-frame p-5 sm:p-7');

    var head = createEl('div', 'flex flex-wrap items-start justify-between gap-3 pb-5 border-b border-hairline');
    var hLeft = createEl('div');
    var eyebrow = createEl('p', 'ccs-mono-tag text-brass', 'SERVICE FEE ESTIMATE');
    eyebrow.setAttribute('data-calc-eyebrow', 'true');
    var heading = createEl('h3', 'text-xl font-bold text-ink-primary mt-1', initial.title);
    heading.setAttribute('data-calc-heading', 'true');
    var scopeLink = createEl('a', 'ccs-link text-xs font-medium inline-block mt-1.5', 'View service scope and checklist');
    scopeLink.setAttribute('data-calc-scope-link', 'true');
    scopeLink.href = initial.url || '/business-setup/';
    if (!initial.url) scopeLink.classList.add('hidden');
    hLeft.appendChild(eyebrow);
    hLeft.appendChild(heading);
    hLeft.appendChild(scopeLink);

    var badge = createEl('span', 'ccs-mono-tag ccs-badge-ice', 'GOVT FEES: AT ACTUALS');
    badge.setAttribute('data-calc-badge', 'true');
    head.appendChild(hLeft);
    head.appendChild(badge);
    wrap.appendChild(head);

    var grid = createEl('div', 'grid grid-cols-1 lg:grid-cols-12 gap-6 pt-6 items-center');
    var controlsCol = createEl('div', 'lg:col-span-5 space-y-4');

    var svcWrap = createEl('div');
    var svcLabel = createEl('label', 'block text-xs font-mono uppercase tracking-wider text-ink-muted mb-1.5', 'Service / Filing');
    svcLabel.setAttribute('for', 'calc-service-select' + suffix);
    svcLabel.setAttribute('data-calc-service-label', 'true');
    var svcSel = createEl('select', 'ccs-control');
    svcSel.id = 'calc-service-select' + suffix;
    svcSel.setAttribute('data-calc-service', 'true');
    var initOpt = document.createElement('option');
    initOpt.value = initial.id || 'custom';
    initOpt.textContent = initial.title + ' (' + formatCurrency(initial.fee) + ')';
    svcSel.appendChild(initOpt);
    svcWrap.appendChild(svcLabel);
    svcWrap.appendChild(svcSel);

    var stampGroup = createEl('div', 'space-y-4');
    stampGroup.setAttribute('data-calc-stamp-group', 'true');

    var stWrap = createEl('div');
    var stLabel = createEl('label', 'block text-xs font-mono uppercase tracking-wider text-ink-muted mb-1.5', 'State / Jurisdiction');
    stLabel.setAttribute('for', 'calc-state-select' + suffix);
    var stSel = createEl('select', 'ccs-control');
    stSel.id = 'calc-state-select' + suffix;
    stSel.setAttribute('data-calc-state', 'true');
    stWrap.appendChild(stLabel);
    stWrap.appendChild(stSel);

    var capWrap = createEl('div');
    var capLabel = createEl('label', 'block text-xs font-mono uppercase tracking-wider text-ink-muted mb-1.5', 'Authorized Capital Slab');
    capLabel.setAttribute('for', 'calc-capital-select' + suffix);
    var capSel = createEl('select', 'ccs-control');
    capSel.id = 'calc-capital-select' + suffix;
    capSel.setAttribute('data-calc-capital', 'true');
    capWrap.appendChild(capLabel);
    capWrap.appendChild(capSel);
    stampGroup.appendChild(stWrap);
    stampGroup.appendChild(capWrap);

    var noStampNote = createEl('p', 'hidden text-xs text-ink-muted leading-relaxed rounded border border-hairline bg-elevated px-3.5 py-2.5', 'Share-capital incorporation stamp duty does not apply to this service. Government portal fees (if any) are payable at actuals.');
    noStampNote.setAttribute('data-calc-no-stamp', 'true');

    var actionRow = createEl('div', 'flex flex-wrap gap-2 pt-1 ccs-no-print');
    var printBtn = createEl('button', 'ccs-btn-ghost text-xs', 'Export Brief (Print / PDF)');
    printBtn.type = 'button';
    printBtn.addEventListener('click', function () { window.print(); });
    var waBtn = createEl('a', 'ccs-btn-primary text-xs', 'Confirm Breakdown');
    var cfg = window.CCS_CONFIG;
    waBtn.href = (cfg && cfg.whatsappUrl) || 'https://wa.me/918606918247';
    waBtn.target = '_blank';
    waBtn.rel = 'noopener noreferrer';
    waBtn.setAttribute('data-calc-wa', 'true');
    actionRow.appendChild(waBtn);
    actionRow.appendChild(printBtn);

    controlsCol.appendChild(svcWrap);
    controlsCol.appendChild(stampGroup);
    controlsCol.appendChild(noStampNote);
    controlsCol.appendChild(actionRow);

    var gaugeCol = createEl('div', 'lg:col-span-3 flex flex-col items-center justify-center');
    var svg = svgEl('svg', { viewBox: '0 0 200 200', width: '188', height: '188', role: 'img', 'aria-label': 'Radial fee proportion gauge' });
    [{ r: 78, key: 'prof', color: 'var(--accent-ice)' }, { r: 62, key: 'stamp', color: 'var(--accent-brass)' }, { r: 46, key: 'gst', color: 'var(--status-live-dot)' }].forEach(function (ring) {
      svg.appendChild(svgEl('circle', { cx: 100, cy: 100, r: ring.r, fill: 'none', 'stroke-width': 9, class: 'ccs-arc-track', 'data-arc-track': ring.key }));
      svg.appendChild(svgEl('circle', { cx: 100, cy: 100, r: ring.r, fill: 'none', 'stroke-width': 9, 'stroke-linecap': 'round', stroke: ring.color, transform: 'rotate(-90 100 100)', class: 'ccs-arc-fill', 'data-arc': ring.key }));
    });
    var centerLbl = svgEl('text', { x: 100, y: 94, 'text-anchor': 'middle', fill: 'var(--ink-muted)', 'font-family': 'DM Mono, monospace', 'font-size': 10 });
    centerLbl.textContent = 'INDICATIVE';
    var centerVal = svgEl('text', { x: 100, y: 112, 'text-anchor': 'middle', fill: 'var(--ink-primary)', 'font-family': 'DM Mono, monospace', 'font-size': 13, 'font-weight': 500, 'data-gauge-center': 'true' });
    centerVal.textContent = formatCurrency(initial.fee);
    svg.appendChild(centerLbl);
    svg.appendChild(centerVal);
    gaugeCol.appendChild(svg);

    var legend = createEl('div', 'flex flex-wrap justify-center gap-x-3 gap-y-1 mt-2 text-xs font-mono text-ink-muted');
    [{ c: 'bg-ice', t: 'FEE', k: 'prof' }, { c: 'bg-brass', t: 'STAMP', k: 'stamp' }, { c: 'bg-live-dot', t: 'GST', k: 'gst' }].forEach(function (l) {
      var item = createEl('span', 'inline-flex items-center gap-1');
      item.setAttribute('data-legend-item', l.k);
      item.appendChild(createEl('span', 'w-2 h-2 rounded-full ' + l.c));
      item.appendChild(createEl('span', '', l.t));
      legend.appendChild(item);
    });
    gaugeCol.appendChild(legend);

    var breakdownCol = createEl('div', 'lg:col-span-4 space-y-2.5 font-mono tabular-nums');
    var brSvc = createEl('p', 'ccs-mono-tag text-ice pb-1 border-b border-hairline', initial.title);
    brSvc.setAttribute('data-calc-breakdown-service', 'true');
    breakdownCol.appendChild(brSvc);

    [
      { label: 'Coordination Fee', id: 'calc-prof-fee', attr: 'data-calc-prof', color: 'text-ink-primary' },
      { label: 'GST (18% on Fee)', id: 'calc-gst', attr: 'data-calc-gst', color: 'text-ink-primary' },
      { label: 'State Stamp Duty (Est.)', id: 'calc-stamp-duty', attr: 'data-calc-stamp', color: 'text-brass' },
      { label: 'Govt Portal Fees', id: 'calc-govt-fee', attr: 'data-calc-govt', color: 'text-ink-muted' }
    ].forEach(function (r) {
      var row = createEl('div', 'flex items-center justify-between gap-3 py-1.5 border-b border-hairline text-xs');
      row.appendChild(createEl('span', 'text-ink-muted font-sans font-medium', r.label));
      var val = createEl('span', r.color + ' font-medium', r.id === 'calc-govt-fee' ? 'At actuals' : '\u20B90');
      val.id = r.id + suffix;
      val.setAttribute(r.attr, 'true');
      row.appendChild(val);
      breakdownCol.appendChild(row);
    });

    var totRow = createEl('div', 'flex items-baseline justify-between gap-3 pt-2');
    totRow.appendChild(createEl('span', 'text-xs uppercase tracking-wider text-ink-secondary font-sans font-bold', 'Indicative Total'));
    var totVal = createEl('span', 'text-2xl font-medium text-ice', '\u20B90');
    totVal.id = 'calc-total' + suffix;
    totVal.setAttribute('data-calc-total', 'true');
    totRow.appendChild(totVal);
    breakdownCol.appendChild(totRow);

    var note = createEl('p', 'text-xs text-ink-muted leading-relaxed pt-1', 'Actual MCA V3 / portal fees apply separately by state and slab.');
    note.id = 'hub-calc-note' + suffix;
    note.setAttribute('data-calc-note', 'true');
    breakdownCol.appendChild(note);

    grid.appendChild(controlsCol);
    grid.appendChild(gaugeCol);
    grid.appendChild(breakdownCol);
    wrap.appendChild(grid);
    container.appendChild(wrap);
  }

  function bindInstance(root, initial) {
    var svcSel = root.querySelector('[data-calc-service]');
    var stSel = root.querySelector('[data-calc-state]') || document.getElementById('calc-state-select');
    var capSel = root.querySelector('[data-calc-capital]') || document.getElementById('calc-capital-select');
    if (!stSel || !capSel) return;

    populateSelect(stSel, STATES, 'Kerala');
    populateSelect(capSel, CAPITAL_SLABS, '100000');

    var q = function (s) { return root.querySelector(s); };
    var eyebrowEl = q('[data-calc-eyebrow]');
    var headingEl = q('[data-calc-heading]');
    var scopeLink = q('[data-calc-scope-link]');
    var badgeEl = q('[data-calc-badge]');
    var svcLabelEl = q('[data-calc-service-label]');
    var brSvcEl = q('[data-calc-breakdown-service]');
    var stampGroup = q('[data-calc-stamp-group]');
    var noStampNote = q('[data-calc-no-stamp]');
    var stampLegend = q('[data-legend-item="stamp"]');
    var stampTrack = q('[data-arc-track="stamp"]');
    var stampArc = q('[data-arc="stamp"]');
    var profEl = q('[data-calc-prof]') || document.getElementById('calc-prof-fee');
    var govtEl = q('[data-calc-govt]') || document.getElementById('calc-govt-fee');
    var stampEl = q('[data-calc-stamp]') || document.getElementById('calc-stamp-duty');
    var gstEl = q('[data-calc-gst]') || document.getElementById('calc-gst');
    var totalEl = q('[data-calc-total]') || document.getElementById('calc-total');
    var noteEl = q('[data-calc-note]') || document.getElementById('hub-calc-note');
    var gaugeCenter = q('[data-gauge-center]');
    var waLink = q('[data-calc-wa]');

    var serviceMap = {};
    var active = {
      id: initial.id || 'custom',
      title: initial.title,
      catLabel: initial.catLabel || 'Service Estimate',
      fee: initial.fee,
      stamp: initial.stamp,
      url: initial.url || ''
    };

    function applyServiceObj(svc) {
      if (!svc) return;
      active = svc;
      root.setAttribute('data-service-id', svc.id);
      root.setAttribute('data-base-fee', String(svc.fee));
      root.setAttribute('data-stamp-duty', svc.stamp ? 'true' : 'false');
      if (svcSel && serviceMap[svc.id]) svcSel.value = svc.id;
    }

    function recompute() {
      var st = stSel.value || 'Kerala';
      var cap = Number(capSel.value) || 100000;
      var effectiveBase = Number(root.getAttribute('data-base-fee') || active.fee || 7999);
      var applyStamp = root.getAttribute('data-stamp-duty') !== 'false';
      var res = calculateTotalFee(effectiveBase, st, cap, applyStamp);

      [stampGroup, stampLegend, stampTrack, stampArc].forEach(function (n) {
        if (n) n.classList.toggle('hidden', !applyStamp);
      });
      if (noStampNote) noStampNote.classList.toggle('hidden', applyStamp);
      capSel.disabled = !applyStamp;

      setText(eyebrowEl, (active.catLabel || 'SERVICE ESTIMATE') + ' | INDICATIVE FEE');
      setText(headingEl, active.title);
      setText(brSvcEl, active.title);
      setText(badgeEl, applyStamp ? 'STAMP DUTY EST. + GOVT AT ACTUALS' : 'GOVT FEES: AT ACTUALS | NO SHARE-CAPITAL STAMP');

      if (scopeLink) {
        if (active.url) {
          scopeLink.href = active.url;
          scopeLink.classList.remove('hidden');
        } else {
          scopeLink.classList.add('hidden');
        }
      }

      setText(profEl, formatCurrency(res.professional_fee));
      setText(gstEl, formatCurrency(res.gst_amount));
      setText(stampEl, res.stamp_duty_label);
      setText(govtEl, res.govt_fees_label);
      setText(totalEl, formatCurrency(res.total));
      if (totalEl) totalEl.setAttribute('data-value', String(res.total));
      if (gaugeCenter) gaugeCenter.textContent = formatCurrency(res.total);

      setText(
        noteEl,
        applyStamp
          ? active.title + ': Coordination Fee + 18% GST + Indicative ' + st + ' Stamp Duty. Rates are indicative State Stamp Act estimates; actual MCA V3 / portal fees apply separately.'
          : active.title + ': Coordination Fee + 18% GST. Share-capital incorporation stamp duty does not apply to this filing; govt portal fees (if any) apply at actuals.'
      );
      updateArcs(root, res);

      if (waLink) {
        var waBase = (window.CCS_CONFIG && window.CCS_CONFIG.whatsappUrl) || 'https://wa.me/918606918247';
        var msg = applyStamp
          ? 'Hello CraftEgon Desk, I checked the indicative fee estimate for ' + active.title + ' in ' + st + ' (Capital: ' + formatCurrency(cap) + '). Estimated total: ' + formatCurrency(res.total) + ' (govt portal fees at actuals). Please confirm exact challans.'
          : 'Hello CraftEgon Desk, I checked the indicative fee estimate for ' + active.title + ': ' + formatCurrency(res.total) + ' incl. 18% GST (govt portal fees at actuals). Please confirm exact filing scope.';
        waLink.setAttribute('href', waBase + '?text=' + encodeURIComponent(msg));
      }

      if (window.CCSAnalytics && typeof window.CCSAnalytics.trackEvent === 'function') {
        window.CCSAnalytics.trackEvent('calculator_updated', { service_id: active.id, state: st, capital_slab: cap, stamp_applicable: applyStamp });
      }
    }

    if (svcSel) {
      svcSel.addEventListener('change', function () {
        if (serviceMap[svcSel.value]) applyServiceObj(serviceMap[svcSel.value]);
        recompute();
      });
    }
    stSel.addEventListener('change', recompute);
    capSel.addEventListener('change', recompute);

    root.addEventListener('ccs:sync-calculator', function (ev) {
      if (!ev.detail) return;
      if (ev.detail.state && STAMP_TABLE[ev.detail.state]) stSel.value = ev.detail.state;
      if (ev.detail.capital) capSel.value = String(ev.detail.capital);
      if (ev.detail.serviceId && serviceMap[ev.detail.serviceId]) {
        applyServiceObj(serviceMap[ev.detail.serviceId]);
      } else {
        if (ev.detail.serviceId) active.id = ev.detail.serviceId;
        if (ev.detail.serviceTitle) active.title = ev.detail.serviceTitle;
        if (ev.detail.baseFee != null) root.setAttribute('data-base-fee', String(ev.detail.baseFee));
        if (typeof ev.detail.stampDuty === 'boolean') root.setAttribute('data-stamp-duty', ev.detail.stampDuty ? 'true' : 'false');
      }
      recompute();
    });

    recompute();

    loadServiceFees().then(function (services) {
      if (!services.length || !svcSel) return;
      services.forEach(function (s) { serviceMap[s.id] = s; });
      var desiredId = root.getAttribute('data-service-id') || initial.id;
      if (!serviceMap[desiredId]) desiredId = services[0].id;
      populateServiceSelect(svcSel, services, root.getAttribute('data-calc-scope') || 'all', desiredId);
      setText(svcLabelEl, 'Service / Filing (' + services.length + ' Services)');
      applyServiceObj(serviceMap[desiredId]);
      recompute();
    });
  }

  function initCalculator(containerId, opts, idx) {
    var target = typeof containerId === 'string' ? document.getElementById(containerId) : containerId;
    if (!target) return;
    var baseFee = (opts && opts.baseFee != null) ? Number(opts.baseFee) : Number(target.getAttribute('data-base-fee') || 7999);
    var initial = {
      id: target.getAttribute('data-service-id') || '',
      title: (opts && opts.title) || target.getAttribute('data-service-title') || target.getAttribute('data-calc-title') || 'Private Limited Company Incorporation',
      catLabel: target.getAttribute('data-calc-scope-label') || 'Service Estimate',
      fee: baseFee,
      stamp: target.getAttribute('data-stamp-duty') !== 'false',
      url: ''
    };
    target.setAttribute('data-base-fee', String(baseFee));
    buildTelemetryMarkup(target, initial, idx || 0);
    bindInstance(target, initial);
  }

  function autoInit() {
    var declared = document.querySelectorAll('[data-ccs-calculator]');
    if (declared.length) {
      declared.forEach(function (node, idx) { initCalculator(node, null, idx); });
      return;
    }
    var staticSt = document.getElementById('calc-state-select');
    if (staticSt) {
      var host = staticSt.closest('[data-calc-host]') || staticSt.parentElement.parentElement || document.body;
      bindInstance(host, {
        id: host.getAttribute('data-service-id') || '',
        title: host.getAttribute('data-service-title') || 'Private Limited Company Incorporation',
        fee: Number(host.getAttribute('data-base-fee') || 7999),
        stamp: host.getAttribute('data-stamp-duty') !== 'false'
      });
    }
  }

  window.CCSCalculator = {
    STAMP_TABLE: STAMP_TABLE,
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
