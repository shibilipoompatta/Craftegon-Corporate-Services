(function () {
  'use strict';

  var FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

  function getContextualTopic() {
    var p = window.location.pathname.toLowerCase();
    if (p.indexOf('private-limited') !== -1 || p.indexOf('pvt-ltd') !== -1) return 'Private Limited Company Incorporation';
    if (p.indexOf('llp') !== -1) return 'LLP Registration';
    if (p.indexOf('gst') !== -1) return 'GST Registration and Returns';
    if (p.indexOf('trademark') !== -1 || p.indexOf('brand-protection') !== -1) return 'Trademark Registration and IP Protection';
    if (p.indexOf('annual-mca') !== -1 || p.indexOf('corporate-governance') !== -1) return 'Annual MCA ROC Compliance';
    if (p.indexOf('direct-tax') !== -1 || p.indexOf('tds') !== -1 || p.indexOf('itr') !== -1) return 'Corporate Income Tax and TDS';
    if (p.indexOf('workforce') !== -1 || p.indexOf('dpdp') !== -1) return 'DPDP Readiness and Workforce Agreements';
    if (p.indexOf('license') !== -1 || p.indexOf('fssai') !== -1 || p.indexOf('udyam') !== -1) return 'Statutory Business Registrations and Licenses';
    return 'Indian Corporate Setup and Compliance';
  }

  function initMobileDrawer() {
    var btn = document.getElementById('mobile-menu-btn');
    var drawer = document.getElementById('mobile-menu');
    if (!btn || !drawer) return;

    var lastFocused = null;

    function setBackgroundInert(state) {
      var hdr = document.querySelector('header');
      var mainEl = document.getElementById('main-content');
      var footerEl = document.querySelector('footer');
      var waDock = document.getElementById('ccs-wa-dock');
      var sticky = document.getElementById('ccs-mobile-sticky-bar');
      if (hdr) hdr.inert = state;
      if (mainEl) mainEl.inert = state;
      if (footerEl) footerEl.inert = state;
      if (waDock) waDock.inert = state;
      if (sticky) sticky.inert = state;
    }

    function openDrawer() {
      lastFocused = document.activeElement;
      drawer.classList.remove('hidden');
      drawer.setAttribute('aria-hidden', 'false');
      btn.setAttribute('aria-expanded', 'true');
      document.body.classList.add('overflow-hidden');
      setBackgroundInert(true);
      var focusables = drawer.querySelectorAll(FOCUSABLE);
      if (focusables.length) focusables[0].focus();
    }

    function closeDrawer(restoreFocus) {
      if (drawer.classList.contains('hidden')) return;
      drawer.classList.add('hidden');
      drawer.setAttribute('aria-hidden', 'true');
      btn.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('overflow-hidden');
      setBackgroundInert(false);
      if (restoreFocus !== false && lastFocused && typeof lastFocused.focus === 'function') {
        lastFocused.focus();
      } else if (restoreFocus !== false) {
        btn.focus();
      }
    }

    btn.addEventListener('click', function () {
      if (drawer.classList.contains('hidden')) openDrawer();
      else closeDrawer(true);
    });

    drawer.addEventListener('click', function (ev) {
      if (ev.target.closest('[data-drawer-close]') || ev.target.closest('a[href]')) {
        closeDrawer(false);
      }
    });

    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && !drawer.classList.contains('hidden')) {
        ev.preventDefault();
        closeDrawer(true);
      }
    });

    drawer.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') {
        ev.preventDefault();
        closeDrawer(true);
        return;
      }
      if (ev.key !== 'Tab') return;
      var items = Array.prototype.slice.call(drawer.querySelectorAll(FOCUSABLE)).filter(function (el) {
        return el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
      });
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];
      if (ev.shiftKey && document.activeElement === first) {
        ev.preventDefault();
        last.focus();
      } else if (!ev.shiftKey && document.activeElement === last) {
        ev.preventDefault();
        first.focus();
      }
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth >= 1024 && !drawer.classList.contains('hidden')) {
        closeDrawer(false);
      }
    }, { passive: true });
  }

  function initContextualChrome() {
    var topic = getContextualTopic();
    var cfg = window.CCS_CONFIG;
    var waUrl = cfg && cfg.getWhatsAppUrl ? cfg.getWhatsAppUrl(topic, '2') : 'https://wa.me/918606918247';

    document.querySelectorAll('[data-contextual-wa]').forEach(function (el) {
      var curHref = el.getAttribute('href') || '';
      if (curHref.indexOf('?text=') === -1) {
        el.setAttribute('href', waUrl);
      }
    });

    var stickyBar = document.getElementById('ccs-mobile-sticky-bar');
    if (stickyBar) {
      document.body.classList.add('pb-24', 'md:pb-0');
    }

    var kbdSelector = 'input, textarea, select';
    document.addEventListener('focusin', function (ev) {
      if (ev.target && ev.target.matches && ev.target.matches(kbdSelector)) {
        document.body.classList.add('ccs-kbd-open');
      }
    });
    document.addEventListener('focusout', function (ev) {
      var next = ev.relatedTarget;
      if (!next || !next.matches || !next.matches(kbdSelector)) {
        document.body.classList.remove('ccs-kbd-open');
      }
    });
  }

  function initSmoothScrollLinks() {
    document.addEventListener('click', function (ev) {
      var a = ev.target.closest('a[href^="#"]');
      if (!a) return;
      var id = a.getAttribute('href').slice(1);
      if (!id) return;
      var target = document.getElementById(id);
      if (!target) return;
      ev.preventDefault();
      target.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1');
      target.focus({ preventScroll: true });
    });
  }

  function init() {
    initMobileDrawer();
    initContextualChrome();
    initSmoothScrollLinks();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
