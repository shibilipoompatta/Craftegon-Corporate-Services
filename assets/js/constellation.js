/**
 * CraftEgon Corporate Services — Interactive Compliance Constellation (v3)
 * Canvas 2D DPR-capped statutory dependency graph + Scoped Sub-Graph Mode
 * Full WCAG 2.2.2 Pause/Resume toggle + IntersectionObserver auto-pause +
 * prefers-reduced-motion static frame + synchronized keyboard DOM mirror.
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
    var height = 420;
    var phase = 0;

    function syncMotionBtn() {
      if (!motionBtn) return;
      motionBtn.setAttribute('aria-pressed', paused ? 'true' : 'false');
      motionBtn.textContent = paused ? 'Resume Motion' : 'Pause Motion';
    }

    function openDossier(node) {
      if (!dossier || !node) return;
      activeId = node.id;
      if (chipsHost) {
        chipsHost.querySelectorAll('button[data-node-id]').forEach(function (b) {
          var sel = b.getAttribute('data-node-id') === node.id;
          b.setAttribute('aria-pressed', sel ? 'true' : 'false');
          b.classList.toggle('is-active', sel);
        });
      }
      dossier.innerHTML = '';
      var header = el('div', 'flex items-start justify-between gap-3');
      var left = el('div');
      left.appendChild(el('p', 'ccs-mono-tag text-brass', node.code + ' // TIER 0' + (node.tier || 2)));
      left.appendChild(el('h3', 'text-lg font-bold text-ink-primary mt-1', node.label));
      header.appendChild(left);
      header.appendChild(el('span', 'ccs-mono-tag ccs-badge-ice shrink-0', (node.domain || 'core').toUpperCase()));
      dossier.appendChild(header);
      dossier.appendChild(el('p', 'text-sm text-ink-secondary mt-3 leading-relaxed', node.summary || ''));
      if (node.act) dossier.appendChild(el('p', 'ccs-mono-tag text-ink-muted mt-3', 'Authority: ' + node.act));
      var actions = el('div', 'flex flex-wrap gap-2 mt-4');
      var link = el('a', 'ccs-btn-primary text-xs', 'Open Statutory Module');
      link.href = node.url || '/';
      actions.appendChild(link);
      var wa = el('a', 'ccs-btn-ghost text-xs', 'Discuss on WhatsApp');
      wa.href = 'https://wa.me/918606918247?text=' + encodeURIComponent('Hello CraftEgon Desk, I need guidance on ' + node.label + ' (' + node.code + ').');
      wa.target = '_blank';
      wa.rel = 'noopener noreferrer';
      actions.appendChild(wa);
      dossier.appendChild(actions);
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
        b.addEventListener('click', function () { openDossier(n); });
        chipsHost.appendChild(b);
      });
    }

    function resize() {
      var rect = canvas.parentElement.getBoundingClientRect();
      width = Math.max(280, Math.floor(rect.width));
      height = Math.max(280, Math.min(440, Math.floor(width < 640 ? 320 : 410)));
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.floor(width * dpr);
      canvas.height = Math.floor(height * dpr);
      canvas.style.width = width + 'px';
      canvas.style.height = height + 'px';
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      drawFrame();
    }

    function nodeXY(n) {
      var padX = 56;
      var padY = 48;
      return {
        x: padX + (n._px != null ? n._px : n.x) * (width - padX * 2),
        y: padY + (n._py != null ? n._py : n.y) * (height - padY * 2)
      };
    }

    function drawFrame() {
      var ice = readToken('--accent-ice', '#7DD3FC');
      var brass = readToken('--accent-brass', '#D4AF37');
      var live = readToken('--status-live-dot', '#34D399');
      var edgeBase = readToken('--canvas-edge', 'rgba(148,163,184,0.24)');
      var lblColor = readToken('--canvas-label', '#B3C2D6');
      var surface = readToken('--bg-surface', '#0D121B');
      var focusId = hoverId || activeId;

      ctx.clearRect(0, 0, width, height);

      // Subtle concentric drafting rings
      ctx.save();
      ctx.strokeStyle = edgeBase;
      ctx.globalAlpha = 0.25;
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
        ctx.strokeStyle = related && focusId ? ice : edgeBase;
        ctx.globalAlpha = related ? (focusId ? 0.85 : 0.48) : 0.14;
        ctx.lineWidth = related && focusId ? 1.8 : 1;
        ctx.stroke();

        if (!paused && related) {
          var t = (phase * 0.18 + i * 0.23) % 1;
          var px = pa.x + (pb.x - pa.x) * t;
          var py = pa.y + (pb.y - pa.y) * t;
          ctx.beginPath();
          ctx.arc(px, py, 2.6, 0, Math.PI * 2);
          ctx.fillStyle = focusId ? ice : brass;
          ctx.globalAlpha = 0.9;
          ctx.fill();
        }
        ctx.restore();
      });

      // Nodes
      nodes.forEach(function (n) {
        var p = nodeXY(n);
        var isFocus = n.id === focusId;
        var isActive = n.id === activeId;
        var connected = !focusId || isFocus || edges.some(function (e) {
          return (e.from === focusId && e.to === n.id) || (e.to === focusId && e.from === n.id);
        });
        var accent = n.tier === 1 ? live : (n.core ? brass : ice);

        ctx.save();
        ctx.globalAlpha = connected ? 1 : 0.28;
        if (isFocus || isActive) {
          ctx.beginPath();
          ctx.arc(p.x, p.y, 17, 0, Math.PI * 2);
          ctx.strokeStyle = accent;
          ctx.lineWidth = 1.4;
          ctx.stroke();
        }
        ctx.beginPath();
        ctx.arc(p.x, p.y, n.core ? 9.5 : 7, 0, Math.PI * 2);
        ctx.fillStyle = isFocus ? accent : surface;
        ctx.fill();
        ctx.strokeStyle = accent;
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.font = '500 11px "DM Mono", monospace';
        ctx.textAlign = 'center';
        ctx.fillStyle = isFocus ? accent : lblColor;
        ctx.fillText(n.code, p.x, p.y + (n.core ? 24 : 20));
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
      var best = 24;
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
      if (nid !== hoverId) { hoverId = nid; canvas.style.cursor = hit ? 'pointer' : 'default'; drawFrame(); }
    });
    canvas.addEventListener('mouseleave', function () { hoverId = null; drawFrame(); });
    canvas.addEventListener('click', function (ev) {
      var hit = findNode(ev);
      if (hit) openDossier(hit);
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

    window.addEventListener('ccs:polarity-change', drawFrame);
    window.addEventListener('ccs:blueprint-select', function (ev) {
      if (!ev.detail || !ev.detail.node) return;
      var match = nodes.find(function (n) { return n.id === ev.detail.node; });
      if (match) openDossier(match);
    });

    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        inView = entries[0].isIntersecting;
        if (inView) ensureLoop();
      }, { threshold: 0.05 });
      io.observe(host);
    }

    fetch('/data/compliance-graph.json')
      .then(function (r) { return r.json(); })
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
          // Spread focused nodes cleanly across canvas width
          nodes.forEach(function (n, idx) {
            var angle = (idx / Math.max(nodes.length, 1)) * Math.PI * 2 - Math.PI / 2;
            n._px = n.core ? 0.5 : 0.5 + Math.cos(angle) * 0.38;
            n._py = n.core ? 0.5 : 0.5 + Math.sin(angle) * 0.36;
          });
        } else {
          nodes = allNodes;
          edges = allEdges;
        }
        buildChips();
        resize();
        if (nodes.length) openDossier(nodes[0]);
        window.addEventListener('resize', resize, { passive: true });
        ensureLoop();
      })
      .catch(function () {
        if (dossier) dossier.textContent = 'Unable to load compliance dependency graph.';
      });
  }

  function init() {
    document.querySelectorAll('[data-constellation]').forEach(mount);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
