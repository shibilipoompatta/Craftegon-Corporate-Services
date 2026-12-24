"""
CraftEgon Corporate Services - Shared Chrome & Template Helpers (v3.1)
Single source of truth for <head>, header (320px safe), mobile drawer,
command palette, 3-tier SVG guilloche trust strip, dual-office footer,
print brief chrome, mobile sticky bar, and strict CSP script includes.
Zero inline <script>, zero inline on*= attributes, zero external CDNs,
zero emojis, zero em/en dashes.
"""
from html import escape

ASSET_VER = "4"
BRAND = "CraftEgon Corporate Services"
LEGAL_ENTITY = "CraftEgon LLP"
OFFICE_HQ = "Markaz Knowledge City HQ, Kozhikode, Kerala 673580"
OFFICE_TECH = "Technopark Phase 1, Thiruvananthapuram, Kerala 695581"
PHONE_DISPLAY = "+91 86069 18247"
PHONE_HREF = "tel:+918606918247"
EMAIL = "support@craftegon.com"
EMAIL_HREF = "mailto:support@craftegon.com"
WA_URL = "https://wa.me/918606918247"

NAV_LINKS = [
    ("Setup", "/business-setup/", "business-setup"),
    ("GST", "/gst-advisory/", "gst-advisory"),
    ("MCA", "/corporate-governance/", "corporate-governance"),
    ("Tax", "/direct-tax/", "direct-tax"),
    ("IP", "/brand-protection/", "brand-protection"),
    ("Licenses", "/licenses.html", "licenses"),
    ("Knowledge", "/knowledge/", "knowledge"),
]


def render_head(title, description, canonical_url="", polarity="deck", extra_meta=""):
    """Render strict CSP <head> with self-hosted preloaded fonts and versioned CSS."""
    safe_pol = "gazette" if polarity == "gazette" else "deck"
    canon = f'  <link rel="canonical" href="{escape(canonical_url)}">\n' if canonical_url else ""
    return f"""<!DOCTYPE html>
<html lang="en-IN" data-polarity="{safe_pol}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(description)}">
{canon}  <link rel="icon" type="image/svg+xml" href="/assets/images/logo.svg">
  <link rel="preload" href="/assets/fonts/manrope-400-800-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/assets/fonts/cinzel-600-700-latin.woff2" as="font" type="font/woff2" crossorigin>
  <script src="/assets/js/polarity-init.js?v={ASSET_VER}"></script>
  <link rel="stylesheet" href="/assets/css/fonts.css?v={ASSET_VER}">
  <link rel="stylesheet" href="/assets/css/output.css?v={ASSET_VER}">
  <link rel="stylesheet" href="/assets/css/theme.css?v={ASSET_VER}">
{extra_meta}<!-- CCS_SEO_START -->
<!-- CCS_SEO_END -->
</head>"""


def render_header(active=""):
    """Single-line precision header (64px mobile / 72px desktop; 320px safe)."""
    nav_html = []
    for label, href, key in NAV_LINKS:
        is_active = key == active
        cls = "text-ice" if is_active else "text-ink-secondary hover:text-ink-primary"
        aria = ' aria-current="page"' if is_active else ""
        nav_html.append(
            f'<a href="{href}"{aria} class="px-2.5 py-2 text-sm font-medium whitespace-nowrap transition-colors min-h-[44px] inline-flex items-center {cls}">{escape(label)}</a>'
        )
    nav_joined = "\n        ".join(nav_html)

    mobile_items = NAV_LINKS + [
        ("Workforce & DPDP", "/workforce-digital/", "workforce-digital"),
        ("Experts & Custody", "/experts.html", "experts"),
        ("Contact Desk", "/contact.html", "contact"),
        ("About", "/about.html", "about"),
    ]
    mobile_links = "\n        ".join(
        f'<a href="{href}" class="flex items-center justify-between px-4 py-3 min-h-[48px] border-b border-hairline text-base font-medium text-ink-primary hover:bg-elevated">{escape(label)}</a>'
        for label, href, _ in mobile_items
    )

    return f"""  <a href="#main-content" class="ccs-skip-link">Skip to main content</a>
  <div class="ccs-scroll-rule" aria-hidden="true"></div>

  <div class="ccs-print-only mb-4 pb-3 border-b border-hairline">
    <div class="flex items-center justify-between gap-4">
      <div>
        <p class="font-display text-lg font-bold tracking-wider">CRAFTEGON CORPORATE SERVICES</p>
        <p class="text-xs">{LEGAL_ENTITY} | {OFFICE_HQ} | {OFFICE_TECH}</p>
      </div>
      <div class="text-right text-xs font-mono">
        <p>{PHONE_DISPLAY} | {EMAIL}</p>
        <p data-print-timestamp></p>
      </div>
    </div>
  </div>

  <header class="sticky top-0 z-40 ccs-header-surface">
    <div class="ccs-container h-16 lg:h-[72px] flex items-center justify-between gap-2 sm:gap-3">
      <a href="/" class="flex items-center gap-2 shrink-0 min-h-[44px]" aria-label="CraftEgon Corporate Services Home">
        <img src="/assets/images/logo.svg" alt="CraftEgon" width="36" height="36" data-lcp="true" fetchpriority="high" class="w-8 h-8 sm:w-9 sm:h-9 shrink-0">
        <span class="flex flex-col leading-none">
          <span class="font-display text-[13px] sm:text-base font-bold text-ink-primary tracking-[0.04em] sm:tracking-[0.08em] whitespace-nowrap">CRAFTEGON</span>
          <span class="ccs-mono-tag text-brass mt-0.5 whitespace-nowrap">CCS</span>
        </span>
      </a>

      <nav class="hidden lg:flex items-center gap-0.5" aria-label="Primary navigation">
        {nav_joined}
      </nav>

      <div class="flex items-center gap-1.5 sm:gap-2 shrink-0">
        <button type="button" data-command-trigger aria-label="Open statutory command palette (Ctrl+K)" class="hidden min-[360px]:inline-flex items-center justify-center gap-2 min-w-[44px] min-h-[44px] px-2.5 border border-control rounded-md text-ink-secondary hover:text-ice hover:border-ice transition-colors">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
          <span class="hidden xl:inline ccs-mono-tag">Ctrl+K</span>
        </button>

        <button type="button" data-polarity-toggle aria-pressed="false" aria-label="Switch to Gazette light reading theme" class="inline-flex items-center justify-center gap-1.5 min-w-[44px] min-h-[44px] px-2.5 border border-control rounded-md text-ink-secondary hover:text-ice hover:border-ice transition-colors">
          <svg data-icon-sun width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>
          <svg data-icon-moon width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z"/></svg>
          <span class="hidden xl:inline ccs-mono-tag" data-polarity-label>Gazette</span>
        </button>

        <a href="{PHONE_HREF}" class="hidden xl:inline-flex items-center min-h-[44px] px-2 ccs-mono-tag text-ink-secondary hover:text-ice whitespace-nowrap">{PHONE_DISPLAY}</a>

        <a href="/contact.html" class="hidden sm:inline-flex ccs-btn-primary text-xs sm:text-sm whitespace-nowrap">Contact Desk</a>

        <button id="mobile-menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Toggle navigation menu" class="lg:hidden inline-flex items-center justify-center min-w-[44px] min-h-[44px] border border-control rounded-md text-ink-primary hover:border-ice shrink-0">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
        </button>
      </div>
    </div>
  </header>

  <div id="mobile-menu" role="dialog" aria-modal="true" aria-label="Mobile navigation" aria-hidden="true" class="hidden fixed inset-0 z-50 ccs-modal-backdrop lg:hidden">
    <div class="fixed inset-y-0 right-0 w-full max-w-xs bg-surface border-l border-hairline flex flex-col">
      <div class="h-16 px-4 flex items-center justify-between border-b border-hairline">
        <span class="font-display text-sm font-bold text-ink-primary tracking-wider">NAVIGATION</span>
        <button type="button" data-drawer-close aria-label="Close navigation menu" class="inline-flex items-center justify-center min-w-[44px] min-h-[44px] border border-control rounded-md text-ink-primary">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M18 6L6 18M6 6l12 12"/></svg>
        </button>
      </div>
      <div class="p-3 border-b border-hairline">
        <button type="button" data-command-trigger class="ccs-btn-ghost w-full text-xs">Search Services &amp; Forms</button>
      </div>
      <nav class="flex-1 overflow-y-auto" aria-label="Mobile navigation links">
        {mobile_links}
      </nav>
      <div class="p-4 border-t border-hairline space-y-2">
        <a href="{PHONE_HREF}" class="ccs-btn-ghost w-full text-xs">{PHONE_DISPLAY}</a>
        <a href="{WA_URL}" target="_blank" rel="noopener noreferrer" data-contextual-wa class="ccs-btn-primary w-full text-xs">WhatsApp Compliance Desk</a>
      </div>
    </div>
  </div>"""


def render_guilloche_trust_strip():
    """SVG Guilloche 3-tier delivery boundary strip."""
    return """  <section aria-labelledby="custody-heading" class="py-14 border-t border-hairline">
    <div class="ccs-container">
      <div class="flex flex-wrap items-end justify-between gap-4 mb-8">
        <div>
          <p class="ccs-mono-tag text-brass">STATUTORY BOUNDARIES</p>
          <h2 id="custody-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Three-Tier Delivery Framework</h2>
        </div>
        <a href="/experts.html" class="ccs-link text-sm font-semibold min-h-[44px] inline-flex items-center">See Who Handles Each Filing</a>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
        <article class="ccs-guilloche-seal rounded-md p-6">
          <div class="flex items-center justify-between gap-2 mb-4">
            <span class="ccs-mono-tag ccs-badge-live"><span class="ccs-dot-live" aria-hidden="true"></span>Tier 1</span>
            <svg width="34" height="34" viewBox="0 0 36 36" fill="none" aria-hidden="true">
              <circle cx="18" cy="18" r="15" stroke="var(--status-live-dot)" stroke-width="1" stroke-dasharray="2 2"/>
              <circle cx="18" cy="18" r="9" stroke="var(--status-live-dot)" stroke-width="1.2"/>
              <circle cx="18" cy="18" r="2.5" fill="var(--status-live-dot)"/>
            </svg>
          </div>
          <h3 class="font-display text-lg font-semibold text-ink-primary tracking-wide">Direct Ops Desk</h3>
          <p class="text-sm text-ink-secondary mt-2 leading-relaxed">Administrative onboarding, documentation checklists, and portal submissions such as Udyam MSME coordination handled by the CraftEgon desk.</p>
        </article>

        <article class="ccs-guilloche-seal rounded-md p-6">
          <div class="flex items-center justify-between gap-2 mb-4">
            <span class="ccs-mono-tag ccs-badge-ice">Tier 2</span>
            <svg width="34" height="34" viewBox="0 0 36 36" fill="none" aria-hidden="true">
              <polygon points="18,3 31,10.5 31,25.5 18,33 5,25.5 5,10.5" stroke="var(--accent-ice)" stroke-width="1.2"/>
              <polygon points="18,9 26,13.5 26,22.5 18,27 10,22.5 10,13.5" stroke="var(--accent-ice)" stroke-width="0.9" stroke-dasharray="2 2"/>
              <circle cx="18" cy="18" r="2.5" fill="var(--accent-ice)"/>
            </svg>
          </div>
          <h3 class="font-display text-lg font-semibold text-ink-primary tracking-wide">ICAI / ICSI / IP Agent</h3>
          <p class="text-sm text-ink-secondary mt-2 leading-relaxed">Statutory attestations, DSC-signed MCA V3 filings, tax audits, GST reconciliations, and TM-A applications executed by empanelled professionals.</p>
        </article>

        <article class="ccs-guilloche-seal rounded-md p-6">
          <div class="flex items-center justify-between gap-2 mb-4">
            <span class="ccs-mono-tag ccs-badge-brass">Tier 3</span>
            <svg width="34" height="34" viewBox="0 0 36 36" fill="none" aria-hidden="true">
              <rect x="6" y="6" width="24" height="24" transform="rotate(45 18 18)" stroke="var(--accent-brass)" stroke-width="1.1"/>
              <circle cx="18" cy="18" r="8" stroke="var(--accent-brass)" stroke-width="1.2"/>
              <circle cx="18" cy="18" r="2.5" fill="var(--accent-brass)"/>
            </svg>
          </div>
          <h3 class="font-display text-lg font-semibold text-ink-primary tracking-wide">Enrolled Advocate</h3>
          <p class="text-sm text-ink-secondary mt-2 leading-relaxed">Litigation, tribunals (NCLT, High Court), and formal legal representation referred solely to enrolled advocates under the Advocates Act, 1961 (INR 0 referral fee).</p>
        </article>
      </div>
    </div>
  </section>"""


def render_command_palette():
    """Global Ctrl+K / Cmd+K / '/' ARIA combobox command palette."""
    return """  <div id="ccs-command-palette" role="dialog" aria-modal="true" aria-labelledby="ccs-palette-title" aria-hidden="true" class="hidden fixed inset-0 z-50 ccs-modal-backdrop p-4 sm:p-8 flex items-start justify-center pt-[10vh]">
    <div class="w-full max-w-xl ccs-frame rounded-md overflow-hidden">
      <div class="p-3 border-b border-hairline flex items-center gap-2">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-ice shrink-0" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <h2 id="ccs-palette-title" class="sr-only">Statutory Command Palette</h2>
        <label for="ccs-palette-input" class="sr-only">Search statutory forms, services, and guides</label>
        <input id="ccs-palette-input" type="search" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="ccs-palette-results" placeholder="Search SPICe+, INC-20A, GSTR-3B, states, guides..." autocomplete="off" class="w-full bg-transparent text-ink-primary placeholder-ink-muted text-sm focus:outline-none min-h-[44px]">
        <button type="button" data-command-close class="ccs-mono-tag text-ink-muted hover:text-ink-primary border border-control rounded px-2 min-w-[44px] min-h-[44px] inline-flex items-center justify-center">ESC</button>
      </div>
      <div id="ccs-palette-status" role="status" aria-live="polite" class="px-4 py-2 text-xs font-mono text-ink-muted border-b border-hairline">Search services, statutory forms, states, and guides.</div>
      <ul id="ccs-palette-results" role="listbox" aria-label="Search results" class="max-h-[52vh] overflow-y-auto p-2 space-y-1"></ul>
    </div>
  </div>"""


def render_footer(include_constellation=False, include_calculator=False, include_knowledge=False):
    """Canonical dual-office footer, sticky mobile bar (no overlapping desktop pill), and CSP scripts."""
    scripts = [
        f'<script src="/assets/js/config.js?v={ASSET_VER}" defer></script>',
        f'<script src="/assets/js/forms.js?v={ASSET_VER}" defer></script>',
        f'<script src="/assets/js/main.js?v={ASSET_VER}" defer></script>',
        f'<script src="/assets/js/hud-engine.js?v={ASSET_VER}" defer></script>',
        f'<script src="/assets/js/analytics.js?v={ASSET_VER}" defer></script>',
    ]
    if include_constellation:
        scripts.append(f'<script src="/assets/js/constellation.js?v={ASSET_VER}" defer></script>')
    if include_calculator:
        scripts.append(f'<script src="/assets/js/calculator.js?v={ASSET_VER}" defer></script>')
    if include_knowledge:
        scripts.append(f'<script src="/assets/js/knowledge-hub.js?v={ASSET_VER}" defer></script>')
    scripts_html = "\n  ".join(scripts)

    return f"""  <footer class="border-t border-hairline bg-surface mt-12 pb-24 md:pb-0">
    <div class="ccs-container py-12">
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
        <div>
          <p class="font-display text-base font-bold text-ink-primary tracking-[0.08em]">CRAFTEGON</p>
          <p class="ccs-mono-tag text-brass mt-1">{LEGAL_ENTITY} | CORPORATE SERVICES</p>
          <p class="text-xs text-ink-muted mt-3 leading-relaxed">Statutory compliance coordination across MCA V3, GSTN, CBDT, and IP India. Published fees are indicative coordination fees: Total = Coordination Fee + Actual Government Disbursements + Taxes.</p>
        </div>

        <div>
          <h3 class="ccs-mono-tag text-ink-primary mb-3">Practice Hubs</h3>
          <ul class="space-y-1.5 text-sm text-ink-secondary">
            <li><a href="/business-setup/" class="hover:text-ice">Business Setup</a></li>
            <li><a href="/gst-advisory/" class="hover:text-ice">GST Advisory</a></li>
            <li><a href="/corporate-governance/" class="hover:text-ice">Corporate Governance</a></li>
            <li><a href="/direct-tax/" class="hover:text-ice">Direct Tax &amp; TDS</a></li>
            <li><a href="/brand-protection/" class="hover:text-ice">Brand Protection &amp; IP</a></li>
            <li><a href="/workforce-digital/" class="hover:text-ice">Workforce &amp; DPDP</a></li>
          </ul>
        </div>

        <div>
          <h3 class="ccs-mono-tag text-ink-primary mb-3">Resources &amp; Legal</h3>
          <ul class="space-y-1.5 text-sm text-ink-secondary">
            <li><a href="/licenses.html" class="hover:text-ice">Statutory Licenses</a></li>
            <li><a href="/knowledge/" class="hover:text-ice">Knowledge Hub</a></li>
            <li><a href="/experts.html" class="hover:text-ice">3-Tier Delivery Model</a></li>
            <li><a href="/about.html" class="hover:text-ice">About CraftEgon</a></li>
            <li><a href="/privacy.html" class="hover:text-ice">Privacy Policy</a></li>
            <li><a href="/terms.html" class="hover:text-ice">Terms &amp; Disclaimers</a></li>
            <li><a href="/data-policy.html" class="hover:text-ice">Data Policy</a></li>
          </ul>
        </div>

        <div>
          <h3 class="ccs-mono-tag text-ink-primary mb-3">Dual-Office Desk</h3>
          <p class="text-xs text-ink-secondary leading-relaxed"><strong class="text-ink-primary">HQ:</strong> {OFFICE_HQ}</p>
          <p class="text-xs text-ink-secondary leading-relaxed mt-2"><strong class="text-ink-primary">Tech Office:</strong> {OFFICE_TECH}</p>
          <div class="mt-3 space-y-1 text-xs font-mono">
            <p><a href="{PHONE_HREF}" class="text-ice hover:underline">{PHONE_DISPLAY}</a></p>
            <p><a href="{EMAIL_HREF}" class="text-ice hover:underline">{EMAIL}</a></p>
            <p><a href="{WA_URL}" target="_blank" rel="noopener noreferrer" data-contextual-wa class="text-live-ink hover:underline">WhatsApp Desk</a></p>
          </div>
          <p class="text-xs text-ink-muted mt-2">Mon to Sat, 09:00 to 19:00 IST</p>
        </div>
      </div>

      <div class="mt-10 pt-6 border-t border-hairline flex flex-wrap items-center justify-between gap-3 text-xs text-ink-muted">
        <p>&copy; 2026 {LEGAL_ENTITY}. CraftEgon Corporate Services is a coordination platform, not a law firm or CA/CS practice.</p>
        <p class="ccs-mono-tag">MCA V3 | GSTN | CBDT | IP INDIA</p>
      </div>
    </div>
  </footer>

  <div id="ccs-mobile-sticky-bar" class="md:hidden fixed bottom-0 inset-x-0 z-30 bg-surface border-t border-hairline px-3 pt-2 flex items-center gap-2">
    <a href="{PHONE_HREF}" class="ccs-btn-ghost flex-1 text-xs">Call Desk</a>
    <a href="{WA_URL}" target="_blank" rel="noopener noreferrer" data-contextual-wa data-track="mobile_sticky_wa" class="ccs-btn-primary flex-1 text-xs">WhatsApp</a>
  </div>

{render_command_palette()}

  {scripts_html}
</body>
</html>"""


def render_constellation_block(focus="all", section_num="01", title="Compliance Dependency Map"):
    """Reusable full or scoped Canvas 2D Compliance Dependency Map + keyboard DOM mirror."""
    return f"""  <section id="constellation" aria-labelledby="constellation-heading" class="py-14 border-t border-hairline" data-constellation data-graph-focus="{escape(focus)}">
    <div class="ccs-container">
      <div class="flex flex-wrap items-end justify-between gap-4 mb-6">
        <div>
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">{escape(section_num)}</span>
            <span class="ccs-mono-tag text-brass">STATUTORY DEPENDENCIES</span>
          </div>
          <h2 id="constellation-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">{escape(title)}</h2>
        </div>
        <div class="flex items-center gap-2 ccs-no-print">
          <button type="button" data-motion-toggle aria-pressed="false" class="ccs-btn-ghost text-xs">Pause Motion</button>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 items-stretch">
        <div class="lg:col-span-8 ccs-constellation-wrap rounded-md overflow-hidden">
          <canvas class="ccs-constellation-canvas" width="800" height="410" aria-label="Interactive statutory compliance dependency diagram. Use the node buttons below for keyboard navigation."></canvas>
          <noscript>
            <p class="p-6 text-sm text-ink-secondary">Interactive dependency diagram requires JavaScript. Explore the statutory hubs directly via the navigation links above.</p>
          </noscript>
        </div>

        <aside class="lg:col-span-4 ccs-frame rounded-md p-6 flex flex-col justify-between" aria-live="polite" data-constellation-dossier>
          <div>
            <p class="ccs-mono-tag text-brass">SELECTED FILING DETAILS</p>
            <h3 class="text-lg font-bold text-ink-primary mt-2">Select a Statutory Node</h3>
            <p class="text-sm text-ink-secondary mt-2 leading-relaxed">Click any node on the diagram or use the keyboard chip selector below to inspect filing dependencies, governing Acts, and delivery tiers.</p>
          </div>
        </aside>
      </div>

      <div class="mt-4 flex flex-wrap gap-2 ccs-no-print" role="group" aria-label="Dependency node selector" data-constellation-chips></div>
    </div>
  </section>"""


def render_calculator_block(base_fee=7999, title="Private Limited Company Incorporation: Indicative Fee Estimate", section_num="02", stamp_duty=True, service_id="", service_title="", scope="all"):
    """Reusable service-aware mount point hydrated by /assets/js/calculator.js."""
    sd_attr = "true" if stamp_duty else "false"
    svc_title = service_title or title
    svc_id_attr = f' data-service-id="{escape(service_id)}"' if service_id else ""
    return f"""  <section id="calculator" aria-labelledby="calculator-heading" class="py-14 border-t border-hairline">
    <div class="ccs-container">
      <div class="flex items-center gap-3 mb-4">
        <span class="ccs-section-num">{escape(section_num)}</span>
        <span class="ccs-mono-tag text-brass">INDICATIVE ESTIMATOR</span>
      </div>
      <h2 id="calculator-heading" class="sr-only">{escape(title)}</h2>
      <div id="ccs-fee-calculator" data-ccs-calculator="true"{svc_id_attr} data-service-title="{escape(svc_title)}" data-calc-scope="{escape(scope)}" data-base-fee="{int(base_fee)}" data-stamp-duty="{sd_attr}" data-calc-title="{escape(title)}">
        <noscript>
          <div class="ccs-frame p-6">
            <p class="text-sm text-ink-secondary">{escape(svc_title)} indicative baseline coordination fee: INR {int(base_fee):,} + 18% GST + government portal fees at actuals. Contact {PHONE_DISPLAY} for a written schedule.</p>
          </div>
        </noscript>
      </div>
    </div>
  </section>"""


def render_fy_horizon_block(section_num="03"):
    """FY Statutory Horizon strip computed client-side from explicit calendar dates."""
    return f"""  <section id="horizon" aria-labelledby="horizon-heading" class="py-14 border-t border-hairline">
    <div class="ccs-container">
      <div class="flex flex-wrap items-end justify-between gap-4 mb-6">
        <div>
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">{escape(section_num)}</span>
            <span class="ccs-mono-tag text-brass">FY STATUTORY SCHEDULE</span>
          </div>
          <h2 id="horizon-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Upcoming Standard Filing Windows</h2>
        </div>
        <p class="text-xs text-ink-muted max-w-md">Indicative standard statutory schedule reference; subject to MCA and CBDT circular extensions.</p>
      </div>
      <div id="ccs-fy-horizon" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3">
        <a href="/gst-advisory/monthly-quarterly-gst-return-filing/" class="ccs-frame p-4 block"><span class="ccs-mono-tag text-ice">GSTR-1 / 3B</span><p class="text-xs font-semibold text-ink-primary mt-1">Monthly GST Cycle</p></a>
        <a href="/direct-tax/tds-registration-quarterly-returns/" class="ccs-frame p-4 block"><span class="ccs-mono-tag text-ice">TDS 24Q/26Q</span><p class="text-xs font-semibold text-ink-primary mt-1">Quarterly Returns</p></a>
        <a href="/corporate-governance/annual-mca-roc-filings/" class="ccs-frame p-4 block"><span class="ccs-mono-tag text-ice">AOC-4 / MGT-7</span><p class="text-xs font-semibold text-ink-primary mt-1">Annual ROC Filings</p></a>
      </div>
    </div>
  </section>"""
