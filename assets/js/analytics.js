(function () {
  'use strict';
  if (window.CCSAnalytics) return;

  function cfg() {
    return window.CCS_CONFIG || { gaMeasurementId: '', enableAnalytics: false, enableDebugLogging: false };
  }

  function sanitizeParams(params) {
    var safe = {};
    if (!params || typeof params !== 'object') return safe;
    var blockedExact = {
      phone: 1, mobile: 1, tel: 1, telephone: 1, email: 1,
      name: 1, full_name: 1, first_name: 1, last_name: 1,
      pan: 1, aadhaar: 1, address: 1, password: 1, token: 1,
      secret: 1, gstin: 1, din: 1, cin: 1, user_phone: 1, user_email: 1
    };
    Object.keys(params).forEach(function (k) {
      var lk = k.toLowerCase();
      if (blockedExact[lk]) return;
      var v = params[k];
      if (typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean') safe[k] = v;
    });
    return safe;
  }

  function initDataLayer() {
    window.dataLayer = window.dataLayer || [];
  }

  function trackEvent(eventName, params) {
    if (!cfg().enableAnalytics) return;
    try {
      initDataLayer();
      var safe = sanitizeParams(params);
      safe.page_location = window.location.pathname;
      safe.timestamp = new Date().toISOString();
      window.dataLayer.push(Object.assign({ event: eventName }, safe));
      if (cfg().enableDebugLogging) console.log('[CCSAnalytics]', eventName, safe);
    } catch (e) { /* noop */ }
  }

  function trackLeadSubmission(payload) {
    trackEvent('lead_dispatch_prepared', {
      service_name: (payload && payload.service_requested) || 'Corporate Advisory',
      form_type: (payload && payload.form_type) || 'dispatch_console',
      tier: (payload && payload.tier) || '2'
    });
  }

  function trackChannelClick(channel, target) {
    trackEvent('direct_channel_click', { channel: channel, target: String(target || '').slice(0, 80) });
  }

  document.addEventListener('click', function (ev) {
    var link = ev.target.closest('a[href]');
    if (!link) return;
    var href = link.getAttribute('href') || '';
    if (href.indexOf('https://wa.me/') === 0) trackChannelClick('whatsapp', link.getAttribute('data-track') || window.location.pathname);
    else if (href.indexOf('tel:') === 0) trackChannelClick('phone', 'tel_cta');
    else if (href.indexOf('mailto:') === 0) trackChannelClick('email', 'mailto_cta');
  }, { passive: true });

  window.CCSAnalytics = {
    trackEvent: trackEvent,
    trackLeadSubmission: trackLeadSubmission,
    trackChannelClick: trackChannelClick,
    sanitizeParams: sanitizeParams
  };
})();
