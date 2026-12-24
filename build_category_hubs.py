# -*- coding: utf-8 -*-
"""
Generates all 6 Category Hub pages for CraftEgon Corporate Services
using the Sovereign Telemetry (v3) design system and shared_chrome.py.

Outputs:
  - business-setup/index.html
  - gst-advisory/index.html
  - corporate-governance/index.html
  - direct-tax/index.html
  - brand-protection/index.html
  - workforce-digital/index.html
"""
import json
import os
import re
from html import escape
from urllib.parse import quote

from shared_chrome import (
    LEGAL_ENTITY,
    PHONE_DISPLAY,
    PHONE_HREF,
    WA_URL,
    render_calculator_block,
    render_constellation_block,
    render_footer,
    render_guilloche_trust_strip,
    render_head,
    render_header,
)

BASE_URL = "https://corporateservices.craftegon.com"

CATEGORY_FOCUS = {
    "business-setup": "incorporation",
    "gst-advisory": "gst",
    "corporate-governance": "governance",
    "direct-tax": "tax",
    "brand-protection": "trademark",
    "workforce-digital": "workforce",
}

CATEGORY_NAV_LABEL = {
    "business-setup": "Business Setup",
    "gst-advisory": "GST Advisory",
    "corporate-governance": "Corporate Governance",
    "direct-tax": "Direct Tax",
    "brand-protection": "Brand Protection",
    "workforce-digital": "Workforce & Digital",
}

STATES = [
    "Kerala",
    "Maharashtra",
    "Karnataka",
    "Delhi",
    "Tamil Nadu",
    "Gujarat",
    "Telangana",
    "Uttar Pradesh",
    "West Bengal",
    "Rajasthan",
    "Haryana",
    "Punjab",
    "Other",
]

# Crisp inline geometric SVGs (20x20, stroke-based, zero external icon libs)
ICON_PATHS = {
    "building": '<path d="M4 21V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v16"/><path d="M9 21v-4h6v4"/><path d="M8 7h2M14 7h2M8 11h2M14 11h2"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M3 13h18"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
    "scale": '<path d="M12 3v18"/><path d="M5 7h14"/><path d="M6 7l-3 7h6l-3-7z"/><path d="M18 7l-3 7h6l-3-7z"/>',
    "receipt": '<path d="M5 3h14v18l-2.5-2-2.5 2-2-2-2 2-2.5-2L5 21V3z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
    "chart": '<path d="M4 19h16"/><path d="M7 16v-5"/><path d="M12 16V8"/><path d="M17 16v-8"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-1a5 5 0 0 1 10 0v1"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 20v-1a4 4 0 0 1 5.5-3.7"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18"/>',
    "award": '<circle cx="12" cy="9" r="5"/><path d="M8.5 13.5L7 21l5-2.5L17 21l-1.5-7.5"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>',
}

ICON_MAP = {
    "building": "building",
    "building-2": "building",
    "building-library": "building",
    "landmark": "building",
    "store": "building",
    "briefcase": "briefcase",
    "rocket": "award",
    "award": "award",
    "sprout": "award",
    "leaf": "award",
    "lightbulb": "award",
    "shield": "shield",
    "shield-check": "shield",
    "shield-alert": "shield",
    "lock": "lock",
    "scale": "scale",
    "receipt": "receipt",
    "calculator": "chart",
    "coins": "chart",
    "dollar-sign": "chart",
    "badge-percent": "chart",
    "line-chart": "chart",
    "trending-up": "chart",
    "user": "users",
    "user-check": "users",
    "user-plus": "users",
    "users": "users",
    "heart-handshake": "users",
    "globe": "globe",
    "globe-2": "globe",
    "map": "globe",
    "map-pin": "globe",
    "network": "globe",
    "calendar": "calendar",
    "history": "calendar",
}

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0000FE0F"
    "\U0000200D"
    "\U00002122"
    "\U000000AE"
    "]+",
    flags=re.UNICODE,
)


def scrub_plain(value):
    """Scrub emojis, em/en dashes, rupee glyph (use INR), and promotional hype."""
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\u2014", " - ").replace("\u2013", " - ")
    text = text.replace("\u20b9", "INR ")
    text = text.replace("\u2122", " TM").replace("\u00ae", " (R)")
    text = text.replace("\u00b7", "|")
    text = EMOJI_RE.sub("", text)
    text = re.sub(r"\b20%\s*OFF\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bzero\s+late\s+filing\s+penalties\b", "structured compliance tracking", text, flags=re.IGNORECASE)
    text = re.sub(r"\brebuttal\s+guarantee\b", "rebuttal drafting support", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def sanitize_text(value):
    """Return HTML-escaped, scrubbed plain text safe for rendering."""
    return escape(scrub_plain(value), quote=True)


def extract_base_fee(service):
    """Extract numeric indicative baseline coordination fee if present."""
    pricing = service.get("pricing") or {}
    for key in ("base_professional_fee", "base_fee", "professional_fee"):
        val = pricing.get(key)
        if isinstance(val, (int, float)) and not isinstance(val, bool) and val > 0:
            return int(round(val))
    return None


def render_icon(icon_name):
    key = ICON_MAP.get(icon_name or "", "doc")
    paths = ICON_PATHS[key]
    return (
        '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">'
        f"{paths}</svg>"
    )


def json_ld_script(payload):
    raw = json.dumps(payload, ensure_ascii=True, indent=2).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{raw}\n  </script>\n'


def render_service_card(service, cat_slug):
    sid = scrub_plain(service.get("id", ""))
    title = sanitize_text(service.get("title", "Corporate Service"))
    short_desc = sanitize_text(service.get("short_description", ""))
    framework = sanitize_text(service.get("statutory_framework", ""))
    turnaround = sanitize_text(service.get("turnaround_time", "Indicative schedule"))
    icon_svg = render_icon(service.get("icon", "file-text"))
    is_phase_1 = service.get("phase") == 1
    product_path = service.get("product_path") or f"/{cat_slug}/{sid}/"
    base_fee = extract_base_fee(service)

    fee_line = (
        f"INR {base_fee:,}"
        if base_fee is not None
        else "Quote on brief"
    )
    is_govt_var = bool((service.get("pricing") or {}).get("is_govt_fee_variable"))
    govt_note = "+ Govt Fees at Actuals + Taxes" if is_govt_var else "+ Applicable Taxes"

    tier = int(service.get("tier") or 2)
    tier_label = "TIER 1 | DIRECT OPS" if tier == 1 else ("TIER 3 | ADVOCATE" if tier == 3 else "TIER 2 | CA / CS / IP")
    tier_cls = "ccs-badge-live" if tier == 1 else ("ccs-badge-brass" if tier == 3 else "ccs-badge-ice")
    tier_badge = f'<span class="ccs-mono-tag {tier_cls}">{tier_label}</span>'

    primary_href = escape(product_path, quote=True)
    primary_label = "View Full Details"

    wa_raw = service.get("whatsapp_message_template") or f"Hi CraftEgon Desk, I need guidance on {service.get('title', 'corporate compliance')}."
    wa_text = scrub_plain(wa_raw)
    wa_href = f"{WA_URL}?text={quote(wa_text, safe='')}"

    return f"""        <article class="ccs-frame rounded-md p-6 flex flex-col justify-between gap-5 transition-colors hover:border-ice">
          <div>
            <div class="flex items-start justify-between gap-3 mb-4">
              <span class="w-11 h-11 rounded-md bg-ice-soft border border-hairline text-ice inline-flex items-center justify-center shrink-0">
                {icon_svg}
              </span>
              <div class="flex flex-col items-end gap-1.5">
                {tier_badge}
                <span class="ccs-mono-tag text-ink-muted text-right">{turnaround} (indicative)</span>
              </div>
            </div>

            <h3 class="text-lg font-bold text-ink-primary leading-snug">{title}</h3>
            <p class="text-sm text-ink-secondary mt-2 leading-relaxed">{short_desc}</p>
            <p class="ccs-mono-tag text-ink-muted mt-3 pt-3 border-t border-hairline leading-relaxed">{framework}</p>
          </div>

          <div class="space-y-3 pt-3 border-t border-hairline">
            <div class="flex items-baseline justify-between gap-2">
              <span class="ccs-mono-tag text-ink-muted">Indicative Fee</span>
              <span class="font-mono text-sm font-medium text-brass tabular-nums">{fee_line}</span>
            </div>
            <p class="text-xs text-ink-muted">{govt_note}</p>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1">
              <a href="{primary_href}" class="ccs-btn-primary text-xs w-full text-center">{primary_label}</a>
              <a href="{wa_href}" target="_blank" rel="noopener noreferrer" class="ccs-btn-ghost text-xs w-full text-center">WhatsApp Desk</a>
            </div>
          </div>
        </article>"""


def render_package_card(pkg, cat_title):
    name = sanitize_text(pkg["name"])
    tier = sanitize_text(pkg["tier"])
    desc = sanitize_text(pkg["description"])
    price = int(pkg["price"])
    period = sanitize_text(pkg["period"])
    featured = bool(pkg.get("featured"))
    badge_html = (
        '<span class="ccs-mono-tag ccs-badge-ice">COMPREHENSIVE</span>'
        if featured
        else f'<span class="ccs-mono-tag ccs-badge-brass">{tier}</span>'
    )
    frame_cls = "ccs-frame border-ice" if featured else "ccs-frame"
    btn_cls = "ccs-btn-primary w-full text-xs" if featured else "ccs-btn-ghost w-full text-xs"
    features_html = "\n".join(
        f'              <li class="flex items-start gap-2.5 text-sm text-ink-secondary"><span class="ccs-mono-tag text-live-ink mt-0.5 shrink-0" aria-hidden="true">[+]</span><span>{sanitize_text(feat)}</span></li>'
        for feat in pkg["features"]
    )
    wa_msg = scrub_plain(f"Hi CraftEgon Desk, I would like a written scope for the {pkg['name']} bundle under {cat_title}.")
    wa_href = f"{WA_URL}?text={quote(wa_msg, safe='')}"

    return f"""        <article class="{frame_cls} rounded-md p-6 flex flex-col justify-between gap-6">
          <div>
            <div class="flex items-center justify-between gap-2 mb-3">
              {badge_html}
              <span class="ccs-mono-tag text-ink-muted">{tier}</span>
            </div>
            <h3 class="font-display text-xl font-bold text-ink-primary tracking-wide">{name}</h3>
            <p class="text-sm text-ink-secondary mt-2 leading-relaxed">{desc}</p>

            <div class="mt-5 py-4 border-y border-hairline">
              <div class="flex items-baseline gap-2 flex-wrap">
                <span class="font-mono text-2xl font-medium text-ink-primary tabular-nums">INR {price:,}</span>
                <span class="ccs-mono-tag text-ink-muted">{period}</span>
              </div>
              <p class="text-xs text-ink-muted mt-1">Indicative coordination fee + actual govt disbursements + GST.</p>
            </div>

            <ul class="mt-5 space-y-2.5">
{features_html}
            </ul>
          </div>

          <div class="space-y-2">
            <a href="#inquiry" class="{btn_cls}">Request Scope Brief</a>
            <a href="{wa_href}" target="_blank" rel="noopener noreferrer" class="ccs-link text-xs font-semibold min-h-[44px] w-full inline-flex items-center justify-center">Confirm Bundle on WhatsApp</a>
          </div>
        </article>"""


def render_category_hub(cat_slug, title, subtitle, badges, hero_disclaimer, intro_text, services, packages, faqs, calc_base_fee):
    focus = CATEGORY_FOCUS[cat_slug]
    nav_label = CATEGORY_NAV_LABEL[cat_slug]
    clean_title = scrub_plain(title)
    clean_subtitle = scrub_plain(subtitle)
    clean_intro = scrub_plain(intro_text)
    canonical = f"{BASE_URL}/{cat_slug}/"

    faq_entities = [
        {
            "@type": "Question",
            "name": scrub_plain(q),
            "acceptedAnswer": {"@type": "Answer", "text": scrub_plain(a)},
        }
        for q, a in faqs
    ]
    breadcrumb_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": nav_label, "item": canonical},
        ],
    }
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": faq_entities,
    }
    extra_meta = json_ld_script(breadcrumb_schema) + json_ld_script(faq_schema)

    head_html = render_head(
        title=f"{clean_title} | CraftEgon Corporate Services",
        description=clean_subtitle,
        canonical_url=canonical,
        polarity="deck",
        extra_meta=extra_meta,
    )
    header_html = render_header(active=cat_slug)
    constellation_html = render_constellation_block(
        focus=focus,
        section_num="03",
        title=f"{nav_label} Dependency Topology",
    )
    primary_svc = services[0] if services else {}
    primary_id = primary_svc.get("id", "")
    primary_title = primary_svc.get("title", nav_label)
    primary_fee = (primary_svc.get("pricing") or {}).get("base_professional_fee", calc_base_fee)
    stamp_eligible = primary_id in (
        "private-limited-company-incorporation",
        "one-person-company-registration",
        "public-limited-company-incorporation",
        "nidhi-company-registration",
        "section-8-ngo-company",
        "foreign-subsidiary-setup-india",
        "llp-to-company-conversion",
        "proprietorship-to-company",
        "producer-company-registration",
        "increase-authorized-capital",
    )
    calculator_html = render_calculator_block(
        base_fee=primary_fee,
        title=f"{primary_title}: Indicative Fee Estimate",
        section_num="04",
        stamp_duty=stamp_eligible,
        service_id=primary_id,
        service_title=primary_title,
        scope=cat_slug,
    )
    trust_html = render_guilloche_trust_strip()
    footer_html = render_footer(include_constellation=True, include_calculator=True)

    badges_html = "\n          ".join(
        f'<span class="ccs-mono-tag ccs-badge-ice">{sanitize_text(b)}</span>' for b in badges
    )

    disclaimer_html = ""
    if hero_disclaimer:
        disclaimer_html = f"""        <div class="mt-6 rounded-md bg-brass-soft border border-hairline p-4 max-w-3xl">
          <p class="ccs-mono-tag text-brass mb-1">STATUTORY PRACTICE NOTICE</p>
          <p class="text-sm text-ink-secondary leading-relaxed">{sanitize_text(hero_disclaimer)}</p>
        </div>"""

    services_grid_html = "\n".join(render_service_card(s, cat_slug) for s in services)
    packages_grid_html = "\n".join(render_package_card(p, clean_title) for p in packages)

    faq_items = []
    for idx, (q, a) in enumerate(faqs):
        pid = f"faq-{cat_slug}-{idx}"
        faq_items.append(
            f"""        <div class="ccs-frame rounded-md overflow-hidden">
          <button type="button" data-faq-target="{pid}" aria-expanded="false" aria-controls="{pid}" class="w-full text-left px-5 py-4 min-h-[52px] flex items-center justify-between gap-4 font-semibold text-sm sm:text-base text-ink-primary hover:text-ice transition-colors">
            <span>{sanitize_text(q)}</span>
            <span data-faq-icon class="ccs-mono-tag text-ice text-base leading-none shrink-0" aria-hidden="true">+</span>
          </button>
          <div id="{pid}" class="ccs-faq-panel px-5 pb-5 pt-1 text-sm text-ink-secondary leading-relaxed border-t border-hairline" hidden>
            {sanitize_text(a)}
          </div>
        </div>"""
        )
    faqs_html = "\n".join(faq_items)

    state_options = "\n                ".join(
        f'<option value="{escape(st)}">{escape(st)}</option>' for st in STATES
    )

    hub_wa = f"{WA_URL}?text={quote(scrub_plain(f'Hi CraftEgon Desk, I need assistance with {clean_title}.'), safe='')}"
    deep_count = sum(1 for s in services if s.get("phase") == 1)

    return f"""{head_html}
<body class="bg-void text-ink-primary ccs-grid-backdrop font-sans antialiased min-h-screen flex flex-col">
{header_html}

  <main id="main-content" class="flex-1">
    <section class="py-12 lg:py-16 border-b border-hairline">
      <div class="ccs-container">
        <nav aria-label="Breadcrumb" class="mb-6">
          <ol class="flex flex-wrap items-center gap-2 ccs-mono-tag text-ink-muted">
            <li><a href="/" class="hover:text-ice min-h-[44px] inline-flex items-center">Home</a></li>
            <li aria-hidden="true">/</li>
            <li aria-current="page" class="text-ice">{sanitize_text(nav_label)}</li>
          </ol>
        </nav>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div class="lg:col-span-8">
            <div class="flex flex-wrap gap-2 mb-5">
              {badges_html}
            </div>
            <h1 class="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-ink-primary tracking-tight leading-tight">
              {sanitize_text(clean_title)}
            </h1>
            <p class="text-base sm:text-lg text-ink-secondary mt-4 max-w-3xl leading-relaxed">
              {sanitize_text(clean_subtitle)}
            </p>
            <p class="text-sm text-ink-muted mt-3 max-w-3xl leading-relaxed">
              {sanitize_text(clean_intro)}
            </p>
{disclaimer_html}
            <div class="mt-8 flex flex-wrap gap-3">
              <a href="#services" class="ccs-btn-primary text-sm">Browse All {len(services)} Services</a>
              <a href="#packages" class="ccs-btn-ghost text-sm">View Retainer Bundles</a>
              <a href="#inquiry" class="ccs-btn-ghost text-sm">Consult Compliance Desk</a>
            </div>
          </div>

          <aside class="lg:col-span-4 ccs-frame rounded-md p-6 space-y-4">
            <p class="ccs-mono-tag text-brass">HUB SUMMARY: {sanitize_text(cat_slug.upper())}</p>
            <div class="grid grid-cols-2 gap-3 pt-2 border-t border-hairline">
              <div>
                <p class="ccs-mono-tag text-ink-muted">Catalog Modules</p>
                <p class="font-mono text-2xl font-medium text-ink-primary tabular-nums mt-1">{len(services)}</p>
              </div>
              <div>
                <p class="ccs-mono-tag text-ink-muted">Deep Dossiers</p>
                <p class="font-mono text-2xl font-medium text-ice tabular-nums mt-1">{deep_count}</p>
              </div>
            </div>
            <div class="pt-3 border-t border-hairline space-y-2 text-xs text-ink-secondary leading-relaxed">
              <p><strong class="text-ink-primary">Pricing Formula:</strong> Total = Coordination Fee + Actual Government Disbursements + Taxes.</p>
              <p><strong class="text-ink-primary">Timelines:</strong> All processing windows are indicative estimates subject to portal and officer review.</p>
            </div>
            <div class="flex flex-wrap gap-2 pt-2">
              <a href="{hub_wa}" target="_blank" rel="noopener noreferrer" class="ccs-btn-primary text-xs flex-1">WhatsApp Desk</a>
              <a href="{PHONE_HREF}" class="ccs-btn-ghost text-xs flex-1">{PHONE_DISPLAY}</a>
            </div>
          </aside>
        </div>
      </div>
    </section>

    <section id="services" aria-labelledby="services-heading" class="py-14">
      <div class="ccs-container">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-8">
          <div>
            <div class="flex items-center gap-3">
              <span class="ccs-section-num">01</span>
              <span class="ccs-mono-tag text-brass">A LA CARTE STATUTORY FILINGS</span>
            </div>
            <h2 id="services-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">{sanitize_text(nav_label)} Service Catalog</h2>
          </div>
          <p class="text-xs text-ink-muted max-w-md">Published figures are indicative coordination fees before applicable GST and actual government portal disbursements.</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
{services_grid_html}
        </div>
      </div>
    </section>

    <section id="packages" aria-labelledby="packages-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-8">
          <div>
            <div class="flex items-center gap-3">
              <span class="ccs-section-num">02</span>
              <span class="ccs-mono-tag text-brass">COORDINATED RETAINER BUNDLES</span>
            </div>
            <h2 id="packages-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Structured Execution Bundles</h2>
          </div>
          <p class="text-xs text-ink-muted max-w-md">Every bundle follows: Total = Coordination Fee + Actual Government Disbursements + Taxes. Final scope confirmed in writing.</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
{packages_grid_html}
        </div>
      </div>
    </section>

{constellation_html}

{calculator_html}

    <section id="faq" aria-labelledby="faq-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container max-w-4xl">
        <div class="mb-8">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">05</span>
            <span class="ccs-mono-tag text-brass">STATUTORY CLARIFICATIONS</span>
          </div>
          <h2 id="faq-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Frequently Asked Questions</h2>
        </div>

        <div class="space-y-3">
{faqs_html}
        </div>
      </div>
    </section>

    <section id="inquiry" aria-labelledby="inquiry-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container max-w-3xl">
        <div class="ccs-frame rounded-md p-6 sm:p-8">
          <div class="mb-6">
            <p class="ccs-mono-tag text-brass">DIRECT DISPATCH CONSOLE</p>
            <h2 id="inquiry-heading" class="text-2xl font-bold text-ink-primary mt-1">Initiate a {sanitize_text(nav_label)} Brief</h2>
            <p class="text-sm text-ink-secondary mt-2">Validate your details locally in this tab and dispatch your brief via WhatsApp, email, or clipboard. No server storage occurs on submit.</p>
          </div>

          <form data-ccs-form="hub_dispatch" data-service="{sanitize_text(clean_title)}" data-tier="2" class="space-y-4" novalidate>
            <input type="text" name="website_url_check" tabindex="-1" autocomplete="off" class="sr-only" aria-hidden="true">

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label for="hub-name-{cat_slug}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Full Legal Name *</label>
                <input id="hub-name-{cat_slug}" type="text" name="name" required autocomplete="name" placeholder="Full name" class="ccs-control">
              </div>
              <div>
                <label for="hub-email-{cat_slug}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Work Email *</label>
                <input id="hub-email-{cat_slug}" type="email" name="email" required autocomplete="email" data-validate="email" placeholder="name@company.com" class="ccs-control">
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label for="hub-phone-{cat_slug}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Indian Mobile / WhatsApp *</label>
                <input id="hub-phone-{cat_slug}" type="tel" name="phone" required autocomplete="tel" data-validate="phone" placeholder="+91 98765 43210" class="ccs-control">
              </div>
              <div>
                <label for="hub-state-{cat_slug}" class="block ccs-mono-tag text-ink-secondary mb-1.5">State / Jurisdiction *</label>
                <select id="hub-state-{cat_slug}" name="state" required class="ccs-control">
                {state_options}
                </select>
              </div>
            </div>

            <div>
              <label for="hub-notes-{cat_slug}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Requirement Summary</label>
              <textarea id="hub-notes-{cat_slug}" name="notes" rows="3" placeholder="Share entity type, filing period, or specific statutory forms needed..." class="ccs-control"></textarea>
            </div>

            <div class="flex flex-wrap items-center gap-3 pt-2">
              <button type="submit" class="ccs-btn-primary text-sm">Prepare Dispatch Brief</button>
              <a href="{hub_wa}" target="_blank" rel="noopener noreferrer" class="ccs-btn-ghost text-sm">Open WhatsApp Directly</a>
            </div>
            <p class="text-xs text-ink-muted">By continuing, you acknowledge {LEGAL_ENTITY} acts as a coordination platform, not a law firm or CA/CS practice. See <a href="/terms.html" class="ccs-link">Terms</a> and <a href="/privacy.html" class="ccs-link">Privacy Policy</a>.</p>
          </form>
        </div>
      </div>
    </section>

{trust_html}
  </main>

{footer_html}
"""


def main():
    with open("data/services.json", encoding="utf-8") as f:
        data = json.load(f)

    services_by_cat = {}
    for s in data["services"]:
        services_by_cat.setdefault(s["category"], []).append(s)

    hubs = [
        (
            "business-setup",
            "Business Setup & Company Incorporation",
            "Corporate formation coordination under the Companies Act, 2013 and LLP Act, 2008: Private Limited, LLP, OPC, Foreign Subsidiary, and DPIIT Startup Recognition.",
            ["Companies Act 2013", "SPICe+ MCA V3", "e-MOA / e-AOA", "AGILE-PRO-S", "DPIIT"],
            "",
            "Structured incorporation workflows with transparent indicative coordination fees. Actual stamp duties and portal fees vary by state and authorized capital.",
            [
                {"name": "Starter Incorporation", "tier": "Startup", "price": 5999, "period": "+ govt fees & taxes", "description": "Core incorporation coordination for bootstrapped founders.", "features": ["Name Approval (RUN)", "SPICe+ Part B Filing Coordination", "DIN Allotment for 2 Directors", "e-MOA & e-AOA Drafting Support", "PAN & TAN Allocation Tracking", "Bank Account Opening Documentation"]},
                {"name": "Growth Startup Bundle", "tier": "Scale", "price": 14999, "period": "+ govt fees & taxes", "featured": True, "description": "Integrated statutory onboarding for growing teams.", "features": ["All Starter Bundle Items", "GST Registration Filing Coordination", "MSME / Udyam Certificate Coordination", "Startup India DPIIT Application Support", "Trademark Search & Class Filing Coordination", "First Board Minutes & ADT-1 Checklist"]},
                {"name": "Enterprise Corporate Setup", "tier": "Enterprise", "price": 29999, "period": "+ govt fees & taxes", "description": "Multi-director entities, subsidiaries, and ongoing governance.", "features": ["All Growth Bundle Items", "Foreign Inward Remittance (FC-GPR) Coordination", "Shareholder Agreement Drafting Referral", "Annual ROC Secretarial Coordination (1 Year)", "Dedicated Coordination Manager"]},
            ],
            [
                ("What is SPICe+ and how does it work?", "SPICe+ (INC-32) is the integrated web form on MCA V3 combining Name Reservation (RUN), DIN Allotment, Incorporation (e-MOA/AOA), PAN/TAN, EPFO/ESIC, and bank account setup in a single submission."),
                ("How long does Private Limited Company incorporation take?", "Processing duration is an indicative estimate (typically 7 to 10 working days) and depends on MCA V3 portal availability, name approval, and officer review."),
                ("What is the minimum capital required?", "Under the Companies (Amendment) Act, 2015, there is no mandatory minimum paid-up capital requirement. INR 1 Lakh or INR 10 Lakhs authorized capital is commonly chosen."),
                ("Can non-resident foreign citizens be directors?", "Yes, provided at least one director on the board is a Resident of India (stayed 182 or more days in India in the relevant calendar year)."),
                ("What is Form INC-20A?", "Declaration of Commencement of Business, filed within 180 days of incorporation confirming that subscribers have deposited their share subscription capital."),
            ],
            7999,
        ),
        (
            "gst-advisory",
            "GST Registration, Returns & Indirect Tax Advisory",
            "Indirect tax compliance coordination aligned with the CGST/SGST Act, 2017, e-invoicing mandates, and GSTR-2B reconciliations.",
            ["CGST / SGST Act 2017", "GSTR-1 & 3B", "E-Invoicing IRN", "GSTR-9 & 9C", "ITC Rule 36(4)"],
            "Departmental appeals before the Appellate Authority for Advance Rulings (AAAR) and High Courts are handled exclusively by independent licensed advocates and Chartered Accountants.",
            "End-to-end GST lifecycle coordination from registration and QRMP setup to annual reconciliation packs.",
            [
                {"name": "Starter GST Desk", "tier": "Essential", "price": 2499, "period": "/ month + taxes", "description": "Monthly return coordination for early-stage and service entities.", "features": ["Monthly GSTR-1 & GSTR-3B Filing Coordination", "GSTR-2B ITC Matching Review", "PMT-06 Challan Preparation Support", "Annual GSTR-9 Data Preparation"]},
                {"name": "Growth E-Commerce & Invoicing", "tier": "Scale", "price": 5999, "period": "/ month + taxes", "featured": True, "description": "Structured indirect tax ops for mid-market and multi-state vendors.", "features": ["All Starter Desk Items", "E-Invoicing & IRN Process Coordination", "Rule 36(4) Vendor Mismatch Tracking", "Notice Response Coordination (up to 2 notices/yr)", "LUT Export Filing for Zero-Rated Supply"]},
                {"name": "Enterprise Indirect Tax Retainer", "tier": "Enterprise", "price": 11999, "period": "/ month + taxes", "description": "Multi-GSTIN coordination and statutory reconciliation support.", "features": ["All Growth Items Included", "Form GSTR-9C CA Reconciliation Coordination", "Departmental Audit Data Pack Support", "Advance Ruling Research Coordination", "Dedicated Indirect Tax Coordinator"]},
            ],
            [
                ("Who is mandatorily required to register under GST?", "Under Section 22 of the CGST Act, 2017, registration is compulsory when annual aggregate turnover exceeds INR 40 Lakhs for goods (INR 20 Lakhs in Special Category States) or INR 20 Lakhs for services."),
                ("What is the difference between GSTR-1 and GSTR-3B?", "GSTR-1 is the outward supplies statement (standard due date: 11th of the following month for monthly filers). GSTR-3B is the summary tax return and liability settlement (standard due date: 20th)."),
                ("What is E-Invoicing and who must comply?", "Under Rule 48(4), e-invoicing via the IRP portal applies to B2B transactions of registered businesses whose aggregate turnover exceeds INR 5 Crore in any preceding financial year."),
                ("What is Rule 36(4) ITC matching?", "Input Tax Credit may be availed only when corresponding vendor invoices are furnished by suppliers and reflected in the auto-drafted Form GSTR-2B statement."),
                ("When is the GSTR-9 Annual Return due?", "Required for eligible registered taxpayers with turnover above INR 2 Crore, with a standard due date of December 31 following the close of the financial year, subject to government extensions."),
            ],
            2499,
        ),
        (
            "corporate-governance",
            "Corporate Governance & MCA / ROC Secretarial Compliance",
            "Annual MCA filings (AOC-4 and MGT-7/7A), Director KYC, board resolutions, MOA alterations, and statutory registers under the Companies Act, 2013.",
            ["Companies Act 2013", "Form AOC-4", "Form MGT-7 / 7A", "DIR-3 KYC", "MCA V3"],
            "Secretarial attestations and statutory audit reports are signed independently by empaneled Company Secretaries and Chartered Accountants under ICSI and ICAI guidelines.",
            "Year-round secretarial calendar tracking and MCA V3 filing coordination with transparent indicative fees.",
            [
                {"name": "Basic ROC Pack", "tier": "Essential", "price": 9999, "period": "/ year + govt fees", "description": "Core annual statutory filings for private limited companies.", "features": ["Form AOC-4 Financials Filing Coordination", "Form MGT-7A Annual Return Coordination", "DIR-3 KYC for 2 Directors", "AGM Notice & Minutes Templates"]},
                {"name": "Corporate Governance Retainer", "tier": "Scale", "price": 19999, "period": "/ year + govt fees", "featured": True, "description": "Ongoing secretarial calendar and event-based filing coordination.", "features": ["All Basic ROC Items", "Statutory Register Maintenance Support", "4 Quarterly Board Meeting Resolution Packs", "Director Appointment / Resignation Coordination", "ACTIVE INC-22A Status Check"]},
                {"name": "Enterprise Secretarial Retainer", "tier": "Enterprise", "price": 49999, "period": "/ year + govt fees", "description": "Full governance coordination for funded and multi-subsidiary entities.", "features": ["All Governance Retainer Items", "EGM & Special Resolution Filings (MGT-14)", "FEMA / RBI Reporting Coordination", "ESOP Pool & Capital Expansion Paperwork", "Dedicated CS Coordination Liaison"]},
            ],
            [
                ("What forms are required for annual ROC filing?", "Every private limited company files Form AOC-4 (Financial Statements, within 30 days of AGM) and Form MGT-7 or MGT-7A (Annual Return, within 60 days of AGM)."),
                ("What is DIR-3 KYC and when is it due?", "Mandatory annual director credential verification under Rule 12A, due by September 30 each year. Non-filing results in DIN deactivation and a statutory INR 5,000 reactivation fee."),
                ("What happens if annual ROC filings are missed?", "Additional statutory fees apply per day per delayed form as notified by MCA. Timely calendar tracking helps avoid avoidable statutory penalties."),
                ("How is a company's registered office changed?", "Within the same city via Form INC-22; across cities or ROC jurisdictions with Regional Director approval via Form INC-23."),
                ("What is the procedure for director appointment?", "Obtain written consent in Form DIR-2, pass the board or shareholder resolution, and file Form DIR-12 with the ROC within 30 days."),
            ],
            9999,
        ),
        (
            "direct-tax",
            "Direct Tax, Corporate ITR & TDS Compliance",
            "Income Tax Act, 1961 filing coordination, Form ITR-6 corporate returns, quarterly TDS withholding returns, and Form 3CD audit pack preparation.",
            ["Income Tax Act 1961", "Form ITR-6", "Section 115BAA", "Form 3CD Audit", "TDS Form 26Q"],
            "Statutory Tax Audits under Section 44AB and Certifications (such as Form 15CB) are issued exclusively by qualified, independent Chartered Accountants in compliance with ICAI regulations.",
            "Structured direct tax computation, withholding reconciliation, and electronic filing coordination for companies and LLPs.",
            [
                {"name": "Startup Direct Tax Retainer", "tier": "Essential", "price": 14999, "period": "/ year + taxes", "description": "Annual corporate income tax and quarterly TDS coordination.", "features": ["Corporate Form ITR-6 Filing Coordination", "Quarterly TDS (24Q & 26Q) Coordination", "Advance Tax Computation (4 Quarters)", "Form 26AS & AIS Reconciliation"]},
                {"name": "Growth Corporate Tax Desk", "tier": "Scale", "price": 24999, "period": "/ year + taxes", "featured": True, "description": "Built for funded startups and mid-market corporate taxpayers.", "features": ["All Startup Tax Items", "Form 3CD Tax Audit Data Coordination", "TDS Certificates (Form 16 / 16A) Issuance Support", "Income Tax Notice Response Coordination", "Section 115BAA Regime Review Support"]},
                {"name": "Enterprise Cross-Border Tax", "tier": "Enterprise", "price": 49999, "period": "/ year + taxes", "description": "Coordination for transfer pricing packs and foreign remittances.", "features": ["All Growth Items Included", "Transfer Pricing Documentation Coordination", "Form 15CA / 15CB Remittance Certification Liaison", "Permanent Establishment Review Coordination", "Dedicated Tax Coordination Specialist"]},
            ],
            [
                ("Which ITR form applies to Private Limited Companies?", "Private and Public Limited companies file Form ITR-6 electronically (with Class 3 DSC) under Section 139(1) of the Income Tax Act, 1961."),
                ("What are domestic corporate income tax rates?", "Under Section 115BAA, eligible domestic companies may opt for a concessional base rate of 22% (effective 25.17% including applicable surcharge and cess), subject to prescribed conditions."),
                ("When is a Tax Audit under Section 44AB mandatory?", "Generally when business turnover exceeds INR 1 Crore (or INR 10 Crore where cash receipts and payments each stay within 5% of total receipts and payments)."),
                ("What are quarterly TDS return deadlines?", "Standard due dates for Form 24Q/26Q are July 31 (Q1), October 31 (Q2), January 31 (Q3), and May 31 (Q4), subject to CBDT notifications."),
                ("What is Form 15CA and Form 15CB?", "Online remittance declarations (Form 15CA) and independent CA certificates (Form 15CB, where required) for specified foreign outbound remittances under Section 195."),
            ],
            7999,
        ),
        (
            "brand-protection",
            "Brand Protection, Trademarks & Intellectual Property",
            "Intellectual property filing coordination under the Trade Marks Act, 1999, Copyright Act, 1957, and Industrial Designs framework.",
            ["Trade Marks Act 1999", "Nice Classification", "Form TM-A", "Section 9 & 11 Replies", "Copyright Act 1957"],
            "Trademark opposition hearings before the Trade Marks Registry and court appeals are represented exclusively by independent licensed trademark advocates and registered IP agents.",
            "Clearance searches, Form TM-A filing coordination, examination replies, and renewal tracking for Indian brands.",
            [
                {"name": "Brand Inception Pack", "tier": "Essential", "price": 6999, "period": "/ mark + govt fees", "description": "Single-class filing coordination with prior conflict search.", "features": ["IP India Database Conflict Search", "Goods / Services Class Description Drafting", "Form TM-A Filing Coordination", "TM Symbol Usage Guidance Post-Filing", "Application Status Tracking"]},
                {"name": "Complete Brand Armor", "tier": "Scale", "price": 14999, "period": "/ mark + govt fees", "featured": True, "description": "Dual-class filing with examination reply drafting coordination.", "features": ["Filing Across 2 Nice Classes", "Section 9 / 11 Examination Reply Drafting Support", "Acquired Distinctiveness Evidence Compilation", "Copyright Filing Coordination for Logo / Artwork", "Trademark Journal Watch (12 Months)"]},
                {"name": "Enterprise IP Portfolio Desk", "tier": "Enterprise", "price": 39999, "period": "/ portfolio + govt fees", "description": "Multi-class IP portfolio coordination for product and tech ventures.", "features": ["Up to 5 Trademark Classes Coordinated", "Patent Search Process Advisory", "Industrial Design Filing Coordination (1 Product)", "Assignment & Licensing Deed Coordination", "Dedicated IP Coordination Manager"]},
            ],
            [
                ("What is the legal difference between TM and R symbols?", "TM indicates a pending or unregistered mark claimed by the applicant. The registered symbol (R) may only be used after the Trade Marks Registry issues a Certificate of Registration."),
                ("How does Nice Classification operate?", "Trademarks are grouped into 45 international classes: Classes 1 to 34 cover goods, and Classes 35 to 45 cover services."),
                ("What is a Section 9 vs Section 11 objection?", "Section 9 objections relate to absolute grounds (such as lack of distinctiveness or descriptive terms). Section 11 objections relate to relative grounds (similarity with earlier pending or registered marks)."),
                ("What is the statutory opposition window?", "After acceptance and publication in the Trade Marks Journal, a statutory 4-month period is open for public opposition before final registration."),
                ("How long does trademark protection remain valid?", "Registration remains valid for 10 years from the application date and may be renewed every 10 years via Form TM-R."),
            ],
            6999,
        ),
        (
            "workforce-digital",
            "Workforce Governance, Labour Compliance & DPDP Act",
            "Employment agreements, POSH policies, EPFO/ESIC onboarding coordination, and DPDP Act, 2023 privacy readiness frameworks.",
            ["DPDP Act 2023", "POSH Act 2013", "Contract Act 1872", "EPFO & ESIC", "AI Governance"],
            "Labour tribunal appearances and judicial data privacy proceedings are handled exclusively by independent licensed advocates under the Advocates Act, 1961.",
            "Documented workforce agreements, statutory HR registrations, and operational privacy controls for modern Indian enterprises.",
            [
                {"name": "Foundational HR Pack", "tier": "Essential", "price": 9999, "period": "/ one-time + taxes", "description": "Core contractual documentation templates for growing teams.", "features": ["Executive & Employee Agreement Drafting Support", "Unilateral & Mutual NDA Templates", "Proprietary Information & Invention Assignment (PIIA)", "Offer Letter & Relieving Documentation", "Workplace Code of Conduct"]},
                {"name": "Scale-Up Governance & POSH", "tier": "Scale", "price": 24999, "period": "/ one-time + taxes", "featured": True, "description": "Compliance documentation for workplaces crossing 10+ personnel.", "features": ["All Foundational Pack Documents", "POSH Policy & IC Constitution Order Support", "EPFO & ESIC Registration Coordination", "DPDP Act Readiness Gap Review", "Shop & Establishment Application Coordination"]},
                {"name": "Enterprise Digital Trust Retainer", "tier": "Enterprise", "price": 59999, "period": "/ one-time + taxes", "description": "Privacy governance, AI acceptable use policies, and ESG frameworks.", "features": ["DPDP Act Privacy Program Coordination", "Enterprise AI Acceptable Use Policy", "ESG Sustainability Charter & BRSR Outline", "Co-Founder & Shareholders Agreement Referral", "Dedicated Governance Coordinator"]},
            ],
            [
                ("What are core obligations under the DPDP Act, 2023?", "Data Fiduciaries must furnish clear consent notices, process personal data for lawful declared purposes, maintain reasonable security safeguards, and notify breaches as prescribed by notified rules."),
                ("What penalties are specified under the DPDP Act?", "The statutory schedule prescribes monetary penalties of up to INR 250 Crore for failure to take reasonable security safeguards to prevent personal data breaches."),
                ("Is a POSH Internal Committee (IC) mandatory?", "Yes. Under Section 4 of the POSH Act, 2013, every workplace with 10 or more employees is required to constitute an Internal Committee."),
                ("Are post-employment non-compete clauses enforceable in India?", "Under Section 27 of the Indian Contract Act, 1872, agreements in restraint of trade are generally void. Confidentiality, IP assignment, and tailored non-solicitation covenants are commonly used instead."),
                ("When is an establishment required to register with EPFO and ESIC?", "EPFO generally applies at 20 or more employees, and ESIC applies to covered establishments with 10 or more employees earning up to INR 21,000 per month in notified areas."),
            ],
            4999,
        ),
    ]

    total_cards = 0
    for cat_slug, title, subtitle, badges, hero_disclaimer, intro_text, packages, faqs, calc_base in hubs:
        cat_services = services_by_cat.get(cat_slug, [])
        total_cards += len(cat_services)
        os.makedirs(cat_slug, exist_ok=True)
        out_path = os.path.join(cat_slug, "index.html")
        html = render_category_hub(
            cat_slug=cat_slug,
            title=title,
            subtitle=subtitle,
            badges=badges,
            hero_disclaimer=hero_disclaimer,
            intro_text=intro_text,
            services=cat_services,
            packages=packages,
            faqs=faqs,
            calc_base_fee=calc_base,
        )
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"Generated {out_path} ({len(cat_services)} service cards)")

    print(f"TOTAL HUBS: {len(hubs)} | TOTAL SERVICE CARDS: {total_cards}")


if __name__ == "__main__":
    main()
