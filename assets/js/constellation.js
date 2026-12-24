/**
 * CraftEgon Corporate Services - Interactive Compliance Dependency Map (v3.1)
 * Canvas 2D DPR-capped statutory dependency graph + Scoped Sub-Graph Mode
 * Cached theme tokens (zero getComputedStyle polling in rAF), high-contrast
 * label backdrop pills, non-overlapping scoped core layout, WCAG 2.2.2 pause
 * toggle, prefers-reduced-motion static frame, and keyboard DOM mirror.
 */
(function () {
  'use strict';

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = String(text);
    return n;
  }

  function readToken(name, fallback) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;
  }

  function mount(host) {
    var canvas = host.querySelector('canvas');
    var chipsHost = host.querySelector('[data-constellation-chips]');
    var dossier = host.querySelector('[data-constellation-dossier]');
    var motionBtn = host.querySelector('[data-motion-toggle]');
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');

    var focusDomain = host.getAttribute('data-graph-focus') || 'all';
    var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var paused = reduced;
    var inView = true;
    var rafId = 0;
    var nodes = [];
    var edges = [];
    var activeId = null;
    var hoverId = null;
    var width = 800;
    var lastWidth = 0;
    var height = 420;
    var phase = 0;
    var colors = {};
    var resizeTimer = 0;

    function refreshColors() {
      colors = {
        ice: readToken('--accent-ice', '#7DD3FC'),
        brass: readToken('--accent-brass', '#D4AF37'),
        live: readToken('--status-live-dot', '#34D399'),
        edgeBase: readToken('--canvas-edge', 'rgba(148,163,184,0.30)'),
        lblColor: readToken('--canvas-label', '#CBD5E1'),
        surface: readToken('--bg-surface', '#0D121B'),
        voidBg: readToken('--bg-void', '#07090D')
      };
    }

    function syncMotionBtn() {
      if (!motionBtn) return;
      motionBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
      motionBtn.textContent = paused ? 'Resume Motion' : 'Pause Motion';
    }

    function openDossier(node, silent) {
      if (!dossier || !node) return;
      activeId = node.id;
      if (chipsHost) {
        chipsHost.querySelectorAll('button[data-node-id]').forEach(function (b) {
          var sel = b.getAttribute('data-node-id') === node.id;
          b.setAttribute('aria-pressed', sel ? 'true' : 'false');
          b.classList.toggle('is-active', sel);
        });
      }
      var prevLive = dossier.getAttribute('aria-live');
      if (silent) dossier.setAttribute('aria-live', 'off');

      var cfg = window.CCS_CONFIG;
      var waBase = (cfg && cfg.whatsappUrl) || 'https://wa.me/918606918247';

      dossier.innerHTML = '';
      var header = el('div', 'flex items-start justify-between gap-3');
      var left = el('div');
      left.appendChild(el('p', 'ccs-mono-tag text-brass', node.code + ' | TIER ' + (node.tier || 2)));
      left.appendChild(el('h3', 'text-lg font-bold text-ink-primary mt-1', node.label));
      header.appendChild(left);
      header.appendChild(el('span', 'ccs-mono-tag ccs-badge-ice shrink-0', (node.domain || 'core').toUpperCase()));
      dossier.appendChild(header);
      dossier.appendChild(el('p', 'text-sm text-ink-secondary mt-3 leading-relaxed', node.summary || ''));
      if (node.act) dossier.appendChild(el('p', 'ccs-mono-tag text-ink-muted mt-3', 'Authority: ' + node.act));
      var actions = el('div', 'flex flex-wrap gap-2 mt-4');
      var link = el('a', 'ccs-btn-primary text-xs', 'View Filing Guide');
      link.href = node.url || '/';
      actions.appendChild(link);
      var wa = el('a', 'ccs-btn-ghost text-xs', 'Ask on WhatsApp');
      wa.href = waBase + '?text=' + encodeURIComponent('Hello CraftEgon Desk, I need guidance on ' + node.label + ' (' + node.code + ').');
      wa.target = '_blank';
      wa.rel = 'noopener noreferrer';
      actions.appendChild(wa);
      dossier.appendChild(actions);

      if (silent) {
        if (prevLive) dossier.setAttribute('aria-live', prevLive);
        else dossier.removeAttribute('aria-live');
      }
      drawFrame();
    }

    function buildChips() {
      if (!chipsHost) return;
      chipsHost.innerHTML = '';
      nodes.forEach(function (n) {
        var b = el('button', 'ccs-chip');
        b.type = 'button';
        b.setAttribute('data-node-id', n.id);
        b.setAttribute('aria-pressed', n.id === activeId ? 'true' : 'false');
        b.appendChild(el('span', 'ccs-mono-tag text-ice', n.code));
        b.appendChild(el('span', '', n.short || n.label));
        b.addEventListener('click', function () { openDossier(n, false); });
        chipsHost.appendChild(b);
      });
    }

    function resize(force) {
      var rect = canvas.parentElement.getBoundingClientRect();
      var nextW = Math.max(280, Math.floor(rect.width));
      if (!force && lastWidth && Math.abs(nextW - lastWidth) < 2) return;
      lastWidth = nextW;
      width = nextW;
      height = Math.max(300, Math.min(440, Math.floor(width < 640 ? 340 : 410)));
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = width + 'px';
      canvas.style.height = height + 'px';
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawFrame();
    }

    function nodeXY(n) {
      var padX = width < 480 ? 44 : 60;
      var padY = 48;
      return {
        x: padX + (n._px != null ? n._px : n.x) * (width - padX * 2),
        y: padY + (n._py != null ? n._py : n.y) * (height - padY * 2)
      };
    }

    function drawFrame() {
      if (!colors.ice) refreshColors();
      var focusId = hoverId || activeId;

      ctx.clearRect(0, 0, width, height);

      // Subtle concentric drafting rings
      ctx.save();
      ctx.strokeStyle = colors.edgeBase;
      ctx.globalAlpha = 0.45;
      ctx.lineWidth = 1;
      [0.24, 0.42].forEach(function (r) {
        ctx.beginPath();
        ctx.arc(width / 2, height / 2, Math.min(width, height) * r, 0, Math.PI * 2);
        ctx.stroke();
      });
      ctx.restore();

      var map = {};
      nodes.forEach(function (n) { map[n.id] = n; });

      // Edges & directional pulses
      edges.forEach(function (e, i) {
        var a = map[e.from];
        var b = map[e.to];
        if (!a || !b) return;
        var pa = nodeXY(a);
        var pb = nodeXY(b);
        var related = !focusId || a.id === focusId || b.id === focusId;

        ctx.save();
        ctx.beginPath();
        ctx.moveTo(pa.x, pa.y);
        ctx.lineTo(pb.x, pb.y);
        ctx.strokeStyle = related && focusId ? colors.ice : colors.edgeBase;
        ctx.globalAlpha = related ? (focusId ? 0.9 : 0.65) : 0.25;
        ctx.lineWidth = related && focusId ? 2 : 1.1;
        ctx.stroke();

        if (!paused && related) {
          var t = (phase * 0.18 + i * 0.23) % 1;
          var px = pa.x + (pb.x - pa.x) * t;
          var py = pa.y + (pb.y - pa.y) * t;
          ctx.beginPath();
          ctx.arc(px, py, 2.8, 0, Math.PI * 2);
          ctx.fillStyle = focusId ? colors.ice : colors.brass;
          ctx.globalAlpha = 0.95;
          ctx.fill();
        }
        ctx.restore();
      });

      // Nodes & readable pill-backed labels
      nodes.forEach(function (n) {
        var p = nodeXY(n);
        var isFocus = n.id === focusId;
        var isActive = n.id === activeId;
        var connected = !focusId || isFocus || edges.some(function (e) {
          return (e.from === focusId && e.to === n.id) || (e.to === focusId && e.from === n.id);
        });
        var accent = n.tier === 1 ? colors.live : (n.core ? colors.brass : colors.ice);

        ctx.save();
        ctx.globalAlpha = connected ? 1 : 0.8;
        if (isFocus || isActive) {
          ctx.beginPath();
          ctx.arc(p.x, p.y, 17, 0, Math.PI * 2);
          ctx.strokeStyle = accent;
          ctx.lineWidth = 1.5;
          ctx.stroke();
        }
        ctx.beginPath();
        ctx.arc(p.x, p.y, n.core ? 9.5 : 7, 0, Math.PI * 2);
        ctx.fillStyle = isFocus ? accent : colors.surface;
        ctx.fill();
        ctx.strokeStyle = accent;
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.font = '500 12px "DM Mono", monospace';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        var label = n.code || n.short || '';
        var tw = ctx.measureText(label).width;
        var ly = p.y + (n.core ? 25 : 21);
        var pad = 5;
        ctx.globalAlpha = 0.94;
        ctx.fillStyle = colors.voidBg;
        ctx.fillRect(p.x - tw / 2 - pad, ly - 8, tw + pad * 2, 16);
        ctx.globalAlpha = connected ? 1 : 0.82;
        ctx.fillStyle = isFocus ? accent : colors.lblColor;
        ctx.fillText(label, p.x, ly);
        ctx.restore();
      });
    }

    function tick() {
      if (paused || !inView) { rafId = 0; return; }
      phase += 0.04;
      drawFrame();
      rafId = requestAnimationFrame(tick);
    }

    function ensureLoop() {
      if (!paused && inView && !rafId) rafId = requestAnimationFrame(tick);
    }

    function findNode(ev) {
      var rect = canvas.getBoundingClientRect();
      var mx = ev.clientX - rect.left;
      var my = ev.clientY - rect.top;
      var hit = null;
      var best = 26;
      nodes.forEach(function (n) {
        var p = nodeXY(n);
        var d = Math.hypot(mx - p.x, my - p.y);
        if (d < best) { best = d; hit = n; }
      });
      return hit;
    }

    canvas.addEventListener('mousemove', function (ev) {
      var hit = findNode(ev);
      var nid = hit ? hit.id : null;
      if (nid !== hoverId) {
        hoverId = nid;
        canvas.style.cursor = hit ? 'pointer' : 'default';
        drawFrame();
      }
    });
    canvas.addEventListener('mouseleave', function () { hoverId = null; drawFrame(); });
    canvas.addEventListener('click', function (ev) {
      var hit = findNode(ev);
      if (hit) openDossier(hit, false);
    });

    if (motionBtn) {
      syncMotionBtn();
      motionBtn.addEventListener('click', function () {
        paused = !paused;
        syncMotionBtn();
        if (paused) drawFrame();
        else ensureLoop();
      });
    }

    window.addEventListener('ccs:polarity-change', function () {
      refreshColors();
      drawFrame();
    });
    window.addEventListener('ccs:blueprint-select', function (ev) {
      if (!ev.detail || !ev.detail.node) return;
      var match = nodes.find(function (n) { return n.id === ev.detail.node; });
      if (match) openDossier(match, true);
    });

    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting;
        if (inView) ensureLoop();
      }, { threshold: 0.05 });
      io.observe(host);
    }

    refreshColors();
    fetch('/data/compliance-graph.json')
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (graph) {
        var allNodes = graph.nodes || [];
        var allEdges = graph.edges || [];
        if (focusDomain && focusDomain !== 'all') {
          var keep = {};
          allNodes.forEach(function (n) {
            if (n.domain === focusDomain || n.core) keep[n.id] = true;
          });
          allEdges.forEach(function (e) {
            if (keep[e.from] && allNodes.some(function (x) { return x.id === e.to && x.domain === focusDomain; })) keep[e.to] = true;
            if (keep[e.to] && allNodes.some(function (x) { return x.id === e.from && x.domain === focusDomain; })) keep[e.from] = true;
          });
          nodes = allNodes.filter(function (n) { return keep[n.id]; });
          edges = allEdges.filter(function (e) { return keep[e.from] && keep[e.to]; });

          // Separate core nodes cleanly (no stacking at 0.5, 0.5) and space outer ring evenly
          var cores = nodes.filter(function (n) { return n.core; });
          var outers = nodes.filter(function (n) { return !n.core; });
          cores.forEach(function (n, idx) {
            if (cores.length === 1) { n._px = 0.5; n._py = 0.5; }
            else {
              var span = 0.32;
              n._px = 0.5 - span / 2 + (idx / (cores.length - 1)) * span;
              n._py = idx % 2 === 0 ? 0.44 : 0.56;
            }
          });
          outers.forEach(function (n, idx) {
            var angle = (idx / Math.max(outers.length, 1)) * Math.PI * 2 - Math.PI / 2;
            n._px = 0.5 + Math.cos(angle) * 0.41;
            n._py = 0.5 + Math.sin(angle) * 0.39;
          });
        } else {
          nodes = allNodes;
          edges = allEdges;
        }
        buildChips();
        resize(true);
        var pending = window.CCS_PENDING_NODE;
        var initial = (pending && nodes.find(function (n) { return n.id === pending; })) || nodes[0];
        if (initial) openDossier(initial, true);
        window.addEventListener('resize', function () {
          clearTimeout(resizeTimer);
          resizeTimer = setTimeout(function () { resize(false); }, 120);
        }, { passive: true });
        ensureLoop();
      })
      .catch(function () {
        if (dossier) dossier.textContent = 'Unable to load compliance dependency graph. Please use the navigation menu above.';
      });
  }

  function init() {
    document.querySelectorAll('[data-constellation]').forEach(mount);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
