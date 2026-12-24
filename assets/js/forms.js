(function () {
  'use strict';

  var PATTERNS = {
    phone: /^(?:\+91[\s-]?)?[6-9]\d{9}$/,
    email: /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/,
    pan: /^[A-Z]{5}[0-9]{4}[A-Z]$/i,
    gstin: /^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$/i,
    din: /^\d{8}$/,
    cin: /^[LU]\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}$/i
  };

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = String(text);
    return node;
  }

  function cleanValue(val) {
    return String(val || '').replace(/[\r\n]+/g, ' ').trim();
  }

  function formatINR(val) {
    var n = Math.round(Number(val));
    if (isNaN(n)) return String(val);
    var s = String(Math.abs(n));
    return (n < 0 ? '-' : '') + 'INR ' + (s.length <= 3 ? s : s.slice(0, s.length - 3).replace(/\B(?=(\d{2})+(?!\d))/g, ',') + ',' + s.slice(s.length - 3));
  }

  function getFieldName(input) {
    return input.getAttribute('name') || input.id || 'field';
  }

  function ensureErrorNode(input) {
    var formIdx = input.form ? Array.prototype.indexOf.call(document.forms, input.form) : 0;
    var errId = 'error-' + getFieldName(input).replace(/[^a-z0-9_-]/gi, '') + '-' + formIdx;
    var existing = document.getElementById(errId);
    if (existing) return existing;
    var node = el('p', 'ccs-field-error');
    node.id = errId;
    node.setAttribute('role', 'alert');
    node.hidden = true;
    input.parentNode.appendChild(node);
    var prev = input.getAttribute('aria-describedby') || '';
    if (prev.split(/\s+/).indexOf(errId) === -1) {
      input.setAttribute('aria-describedby', (prev + ' ' + errId).trim());
    }
    return node;
  }

  function setError(input, msg) {
    var err = ensureErrorNode(input);
    if (msg) {
      input.setAttribute('aria-invalid', 'true');
      err.textContent = msg;
      err.hidden = false;
    } else {
      input.removeAttribute('aria-invalid');
      err.textContent = '';
      err.hidden = true;
    }
  }

  function validateInput(input) {
    if (input.name === 'website_url_check') return true;
    var val = cleanValue(input.value);
    var req = input.hasAttribute('required') || input.getAttribute('data-required') === 'true';
    var rule = input.getAttribute('data-validate') || '';
    var type = (input.getAttribute('type') || '').toLowerCase();

    if (req && !val) {
      setError(input, 'This field is required.');
      return false;
    }
    if (!val) {
      setError(input, '');
      return true;
    }
    if (type === 'tel' || rule === 'phone') {
      if (!PATTERNS.phone.test(val.replace(/[\s()-]/g, ''))) {
        setError(input, 'Enter a valid 10-digit Indian mobile number.');
        return false;
      }
    } else if (type === 'email' || rule === 'email') {
      if (!PATTERNS.email.test(val)) {
        setError(input, 'Enter a valid email address.');
        return false;
      }
    } else if (rule && PATTERNS[rule] && !PATTERNS[rule].test(val)) {
      setError(input, 'Invalid ' + rule.toUpperCase() + ' format.');
      return false;
    }
    setError(input, '');
    return true;
  }

  function buildSummary(form) {
    var fields = Array.prototype.slice.call(form.querySelectorAll('input, select, textarea'));
    var data = { service: form.getAttribute('data-service') || 'Corporate Compliance Advisory', tier: form.getAttribute('data-tier') || '2' };
    fields.forEach(function (f) {
      if (!f.name || f.name === 'website_url_check') return;
      var v = cleanValue(f.value);
      if (v) data[f.name] = v;
    });
    return data;
  }

  function buildMessageText(data) {
    var cfg = window.CCS_CONFIG;
    var tierLabel = cfg && cfg.getTierLabel ? cfg.getTierLabel(data.tier) : 'Empanelled ICAI / ICSI / IP Agent';
    var lines = ['CraftEgon Inquiry Brief', 'Tier: ' + tierLabel, 'Requirement: ' + (data.service || 'Corporate Compliance')];
    if (data.name) lines.push('Name: ' + data.name);
    if (data.phone) lines.push('Mobile: ' + data.phone);
    if (data.email) lines.push('Email: ' + data.email);
    if (data.state) lines.push('State: ' + data.state);
    if (data.entity) lines.push('Entity: ' + data.entity);
    if (data.capital) lines.push('Authorized Capital: ' + formatINR(data.capital));
    if (data.city) lines.push('City: ' + data.city);
    if (data.notes || data.message) lines.push('Notes: ' + String(data.notes || data.message).slice(0, 320));
    lines.push('Source: ' + window.location.pathname);
    return lines.join('\n');
  }

  function hidePanel(form) {
    var panel = form && form.querySelector('[data-dispatch-output]');
    if (panel) panel.hidden = true;
  }

  function renderDispatchPanel(form, data) {
    var panel = form.querySelector('[data-dispatch-output]');
    if (!panel) {
      panel = el('div', 'ccs-dispatch-panel mt-4');
      panel.setAttribute('data-dispatch-output', 'true');
      panel.setAttribute('role', 'status');
      panel.setAttribute('aria-live', 'polite');
      form.appendChild(panel);
    }
    panel.innerHTML = '';

    var cfg = window.CCS_CONFIG || { whatsappUrl: 'https://wa.me/918606918247', emailHref: 'mailto:support@craftegon.com' };
    var summary = buildMessageText(data);
    var waHref = cfg.whatsappUrl + '?text=' + encodeURIComponent(summary);
    var mailHref = cfg.emailHref + '?subject=' + encodeURIComponent('CCS Inquiry: ' + (data.service || 'Corporate Compliance')) + '&body=' + encodeURIComponent(summary);

    var head = el('div', 'flex items-start justify-between gap-3 mb-2');
    var titleWrap = el('div');
    titleWrap.appendChild(el('p', 'ccs-mono-tag text-live-ink', 'VALIDATION PASSED | READY TO SEND'));
    titleWrap.appendChild(el('p', 'text-xs text-ink-muted mt-1', 'Draft stays in this browser tab. Clicking WhatsApp or Email opens your chosen provider with this brief.'));
    var closeBtn = el('button', 'text-xs font-mono text-ink-muted hover:text-ink-primary min-w-[44px] min-h-[44px] flex items-center justify-center', 'CLOSE');
    closeBtn.type = 'button';
    closeBtn.setAttribute('aria-label', 'Dismiss dispatch panel');
    closeBtn.addEventListener('click', function () { panel.hidden = true; });
    head.appendChild(titleWrap);
    head.appendChild(closeBtn);

    var actions = el('div', 'flex flex-wrap gap-2 mt-3');
    var waLink = el('a', 'ccs-btn-primary text-xs', 'Open WhatsApp Desk');
    waLink.href = waHref;
    waLink.target = '_blank';
    waLink.rel = 'noopener noreferrer';

    var mailLink = el('a', 'ccs-btn-ghost text-xs', 'Send via Email');
    mailLink.href = mailHref;

    var copyBtn = el('button', 'ccs-btn-ghost text-xs', 'Copy Brief');
    copyBtn.type = 'button';
    copyBtn.addEventListener('click', function () {
      function showFallback() {
        var existing = panel.querySelector('[data-brief-fallback]');
        if (!existing) {
          existing = document.createElement('textarea');
          existing.value = summary;
          existing.readOnly = true;
          existing.rows = 5;
          existing.className = 'ccs-control mt-3 text-xs font-mono';
          existing.setAttribute('data-brief-fallback', 'true');
          existing.setAttribute('aria-label', 'Copy brief manually');
          panel.appendChild(existing);
        }
        existing.select();
        copyBtn.textContent = 'Select & Copy';
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(summary).then(function () {
          copyBtn.textContent = 'Copied';
          setTimeout(function () { copyBtn.textContent = 'Copy Brief'; }, 2000);
        }).catch(showFallback);
      } else {
        showFallback();
      }
    });

    actions.appendChild(waLink);
    actions.appendChild(mailLink);
    actions.appendChild(copyBtn);

    panel.appendChild(head);
    panel.appendChild(actions);
    panel.hidden = false;
  }

  function handleFormSubmit(ev) {
    var form = ev.target;
    if (!form || !form.matches || !form.matches('form[data-ccs-form]')) return;
    ev.preventDefault();

    var hp = form.querySelector('input[name="website_url_check"]');
    if (hp && hp.value.trim() !== '') return;

    var controls = Array.prototype.slice.call(form.querySelectorAll('input, select, textarea')).filter(function (c) {
      return c.name !== 'website_url_check' && c.type !== 'hidden';
    });

    var firstInvalid = null;
    controls.forEach(function (c) {
      if (!validateInput(c) && !firstInvalid) firstInvalid = c;
    });

    if (firstInvalid) {
      firstInvalid.focus();
      return;
    }

    var data = buildSummary(form);
    if (window.CCSAnalytics && typeof window.CCSAnalytics.trackLeadSubmission === 'function') {
      window.CCSAnalytics.trackLeadSubmission({
        service_requested: data.service,
        form_type: form.getAttribute('data-ccs-form') || 'dispatch_console',
        tier: data.tier
      });
    }

    renderDispatchPanel(form, data);
  }

  function initForms() {
    document.addEventListener('submit', handleFormSubmit);
    document.addEventListener('blur', function (ev) {
      var t = ev.target;
      if (t && t.form && t.form.matches('form[data-ccs-form]') && t.matches('input, select, textarea')) {
        validateInput(t);
      }
    }, true);
    document.addEventListener('input', function (ev) {
      var t = ev.target;
      if (t && t.form && t.form.matches('form[data-ccs-form]')) hidePanel(t.form);
    });
    window.addEventListener('ccs:blueprint-select', function () {
      var hero = document.getElementById('hero-dispatch-form');
      if (hero) hidePanel(hero);
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key !== 'Escape' || ev.defaultPrevented) return;
      var openModal = document.querySelector('[role="dialog"][aria-hidden="false"]');
      if (openModal) return;
      document.querySelectorAll('[data-dispatch-output]:not([hidden])').forEach(function (p) {
        p.hidden = true;
      });
    });
  }

  window.CCSForms = { validateInput: validateInput, buildMessageText: buildMessageText };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initForms);
  else initForms();
})();
