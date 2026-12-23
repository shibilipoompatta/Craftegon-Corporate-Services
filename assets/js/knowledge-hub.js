(function () {
  'use strict';

  var _guides = null;
  var _activeCategory = 'all';

  var LABELS = {
    'business-setup': 'Business Setup',
    'gst-advisory': 'GST Advisory',
    'brand-protection': 'Trademark & IP',
    'corporate-governance': 'MCA & Governance',
    'direct-tax': 'Direct Tax',
    'workforce-digital': 'Workforce & DPDP'
  };

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = String(text);
    return n;
  }

  function fetchGuides() {
    if (_guides) return Promise.resolve(_guides);
    return fetch('/data/craftegon-knowledge-hub.json')
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (d) {
        _guides = (d && Array.isArray(d.guides)) ? d.guides : [];
        return _guides;
      });
  }

  function renderGuides(container, list) {
    container.innerHTML = '';
    if (!list.length) {
      var empty = el('div', 'col-span-full ccs-frame p-8 text-center');
      empty.appendChild(el('p', 'text-sm text-ink-muted', 'No statutory manuals match the current filter.'));
      container.appendChild(empty);
      return;
    }

    list.forEach(function (g) {
      var card = el('article', 'ccs-frame p-6 flex flex-col justify-between gap-4');
      var top = el('div');
      var meta = el('div', 'flex items-center justify-between gap-2 mb-3');
      meta.appendChild(el('span', 'ccs-mono-tag ccs-badge-ice', LABELS[g.category] || 'Statutory Manual'));
      meta.appendChild(el('span', 'ccs-mono-tag text-ink-muted', g.read_time || '6 min'));

      var h = el('h3', 'text-lg font-bold text-ink-primary leading-snug mb-2');
      var a = el('a', 'hover:text-ice transition-colors', g.title || 'Statutory Guide');
      a.href = '/knowledge/' + encodeURIComponent(g.slug || g.guide_id || '') + '.html';
      h.appendChild(a);

      var p = el('p', 'text-sm text-ink-secondary leading-relaxed', g.meta_description || '');
      top.appendChild(meta);
      top.appendChild(h);
      top.appendChild(p);

      var foot = el('div', 'pt-4 border-t border-hairline flex items-center justify-between gap-2');
      var read = el('a', 'text-xs font-semibold text-ice hover:underline min-h-[44px] inline-flex items-center', 'Read Manual');
      read.href = a.href;
      var code = el('span', 'ccs-mono-tag text-ink-muted', (g.category || 'guide').toUpperCase());
      foot.appendChild(read);
      foot.appendChild(code);

      card.appendChild(top);
      card.appendChild(foot);
      container.appendChild(card);
    });
  }

  function applyFilters(grid, searchInput, statusEl) {
    var q = (searchInput ? searchInput.value : '').trim().toLowerCase();
    var filtered = (_guides || []).filter(function (g) {
      var catOk = _activeCategory === 'all' || g.category === _activeCategory;
      if (!catOk) return false;
      if (!q) return true;
      var hay = ((g.title || '') + ' ' + (g.meta_description || '') + ' ' + (g.category || '')).toLowerCase();
      return hay.indexOf(q) !== -1;
    });
    renderGuides(grid, filtered);
    if (statusEl) {
      statusEl.textContent = filtered.length + ' statutory manual' + (filtered.length === 1 ? '' : 's') + ' shown';
    }
  }

  function init() {
    var grid = document.getElementById('ccs-knowledge-grid');
    if (!grid) return;
    var searchInput = document.getElementById('ccs-knowledge-search');
    var statusEl = document.getElementById('ccs-knowledge-status');
    var filterBtns = Array.prototype.slice.call(document.querySelectorAll('[data-knowledge-filter]'));

    fetchGuides()
      .then(function () {
        applyFilters(grid, searchInput, statusEl);
        filterBtns.forEach(function (btn) {
          btn.addEventListener('click', function () {
            _activeCategory = btn.getAttribute('data-knowledge-filter') || 'all';
            filterBtns.forEach(function (b) {
              var active = b === btn;
              b.setAttribute('aria-pressed', active ? 'true' : 'false');
              b.classList.toggle('is-active', active);
            });
            applyFilters(grid, searchInput, statusEl);
          });
        });
        if (searchInput) {
          searchInput.addEventListener('input', function () {
            applyFilters(grid, searchInput, statusEl);
          });
        }
      })
      .catch(function () {
        if (statusEl) statusEl.textContent = 'Unable to load knowledge index dynamically. Static links remain accessible below.';
      });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
