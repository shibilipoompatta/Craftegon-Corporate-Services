# -*- coding: utf-8 -*-
"""
Builds ALL 60 dedicated service pages from data/services.json + data/service-content.json
using the Sovereign Telemetry design system and shared_chrome.py.
"""
import json
import os
import re
from html import escape
from urllib.parse import quote

from shared_chrome import (
    BRAND,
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

CATEGORY_AUTHORITY = {
    "business-setup": "Registrar of Companies (ROC) / MCA V3",
    "gst-advisory": "GST Common Portal / CBIC / State GST Officer",
    "corporate-governance": "Registrar of Companies (ROC) / MCA V3",
    "direct-tax": "CBDT / Income Tax e-Filing & TRACES Portal",
    "brand-protection": "CGPDTM / Trade Marks & IP India",
    "workforce-digital": "Statutory Contract / DPBI / Labour Authority",
}

SHARE_CAPITAL_STAMP_IDS = {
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
}

TIER_META = {
    1: (
        "Tier 1 | Direct Operations",
        "ccs-badge-live",
        "Coordinated directly by the CraftEgon Corporate Services (CCS) operations desk (administrative and portal filing support, non-attestation).",
    ),
    2: (
        "Tier 2 | Empanelled Professional",
        "ccs-badge-ice",
        "Statutory certifications, DSC-signed filings, tax audits, and IP submissions are executed independently by empanelled ICAI, ICSI, CMA, or registered IP Agent professionals (Tier 2).",
    ),
    3: (
        "Tier 3 | Enrolled Advocate Referral",
        "ccs-badge-brass",
        "Contested hearings, tribunal appearances, NCLT/GSTAT litigation, and formal legal opinions are referred exclusively to independent enrolled advocates under the Advocates Act, 1961 (INR 0 referral fee).",
    ),
}

STATES = [
    "Kerala", "Maharashtra", "Karnataka", "Delhi", "Tamil Nadu",
    "Gujarat", "Telangana", "Uttar Pradesh", "West Bengal", "Rajasthan",
    "Haryana", "Punjab", "Other",
]

EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0000FE0F\U0000200D\U00002122\U000000AE]+",
    flags=re.UNICODE,
)


def scrub_plain(value):
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\u2014", " - ").replace("\u2013", " - ")
    text = text.replace("\u20b9", "INR ")
    text = text.replace("\u2122", " TM").replace("\u00ae", " (R)").replace("\u00b7", "|")
    text = EMOJI_RE.sub("", text)
    text = re.sub(r"\b20%\s*OFF\b", "", text, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", text).strip()


def sanitize_text(value):
    return escape(scrub_plain(value), quote=True)


def extract_base_fee(service):
    pricing = service.get("pricing") or {}
    val = pricing.get("base_professional_fee")
    if isinstance(val, (int, float)) and not isinstance(val, bool) and val > 0:
        return int(round(val))
    return None


def json_ld_script(payload):
    raw = json.dumps(payload, ensure_ascii=True, indent=2).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{raw}\n  </script>\n'


def render_product_page(service, content_map, siblings):
    sid = scrub_plain(service["id"])
    cat = scrub_plain(service["category"])
    focus = CATEGORY_FOCUS[cat]
    cat_label = CATEGORY_NAV_LABEL[cat]
    hub_path = service.get("hub_path") or f"/{cat}/"
    product_path = service.get("product_path") or f"/{cat}/{sid}/"
    title = scrub_plain(service["title"])
    short_desc = scrub_plain(service.get("short_description", ""))
    framework = scrub_plain(service.get("statutory_framework", ""))
    turnaround = scrub_plain(service.get("turnaround_time", "Indicative schedule"))
    authority = CATEGORY_AUTHORITY[cat]
    canonical = f"{BASE_URL}{product_path}"

    tier = int(service.get("tier") or 2)
    tier_label, tier_cls, custody_note = TIER_META.get(tier, TIER_META[2])

    base_fee = extract_base_fee(service)
    calc_fee = base_fee if base_fee is not None else 7999
    main_price_attr = f' data-service-price="{base_fee}"' if base_fee is not None else ""
    is_govt_var = bool((service.get("pricing") or {}).get("is_govt_fee_variable"))

    enriched = content_map.get(sid, {})
    overview_para = enriched.get("overview") or short_desc
    points = enriched.get("points") or []
    deadlines_data = enriched.get("deadlines") or service.get("post_registration_deadlines") or []
    faqs = service.get("faqs") or []

    breadcrumb_schema = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": cat_label, "item": f"{BASE_URL}{hub_path}"},
            {"@type": "ListItem", "position": 3, "name": title, "item": canonical},
        ],
    }
    service_schema = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": title,
        "description": short_desc,
        "provider": {"@type": "Organization", "name": BRAND, "url": f"{BASE_URL}/"},
        "areaServed": {"@type": "Country", "name": "India"},
        "serviceType": cat_label,
        "url": canonical,
    }
    extra_meta = json_ld_script(breadcrumb_schema) + json_ld_script(service_schema)

    head_html = render_head(
        title=f"{title} | CraftEgon Corporate Services (CCS)",
        description=short_desc,
        canonical_url=canonical,
        polarity="deck",
        extra_meta=extra_meta,
    )
    header_html = render_header(active=cat)
    constellation_html = render_constellation_block(
        focus=focus,
        section_num="06",
        title=f"{cat_label} Dependency Map",
    )
    calculator_html = render_calculator_block(
        base_fee=calc_fee,
        title=f"{title}: Indicative Fee Estimate",
        section_num="07",
        stamp_duty=(sid in SHARE_CAPITAL_STAMP_IDS),
        service_id=sid,
        service_title=title,
        scope=cat,
    )
    trust_html = render_guilloche_trust_strip()
    footer_html = render_footer(include_constellation=True, include_calculator=True)

    wa_raw = service.get("whatsapp_message_template") or f"Hi CraftEgon Desk, I need assistance with {title}."
    wa_href = f"{WA_URL}?text={quote(scrub_plain(wa_raw), safe='')}"
    state_options = "\n                    ".join(f'<option value="{escape(st)}">{escape(st)}</option>' for st in STATES)
    fee_badge = f'<span class="ccs-mono-tag ccs-badge-brass">Indicative Fee: INR {base_fee:,}</span>' if base_fee else '<span class="ccs-mono-tag ccs-badge-brass">Quote on Brief</span>'

    # 01 Statutory Framework
    pts_html = ""
    if points:
        li = "\n".join(f"<li><strong>{sanitize_text(p['title'])}:</strong> {sanitize_text(p['detail'])}</li>" for p in points)
        pts_html = f"\n              <ul>\n{li}\n              </ul>"
    framework_prose_html = f"<p>{sanitize_text(overview_para)}</p>{pts_html}"

    # 02 Eligibility
    eligibility_html = "\n".join(
        f"""          <li class="ccs-frame rounded-md p-4 flex items-start gap-3">
            <span class="ccs-mono-tag text-live-ink shrink-0 mt-0.5" aria-hidden="true">[+]</span>
            <span class="text-sm text-ink-secondary leading-relaxed">{sanitize_text(item)}</span>
          </li>"""
        for item in service.get("eligibility", [])
    )

    # 03 Documents
    docs_dict = service.get("documents_required") or {}
    doc_cards = []
    for group_key, doc_list in docs_dict.items():
        group_label = sanitize_text(group_key.replace("_", " ").title())
        items_html = "\n".join(
            f'                <li class="flex items-start gap-2.5 py-2 border-b border-hairline last:border-b-0 text-sm text-ink-secondary"><span class="ccs-mono-tag text-ice shrink-0 mt-0.5" aria-hidden="true">-</span><span>{sanitize_text(d)}</span></li>'
            for d in doc_list
        )
        doc_cards.append(
            f"""          <div class="ccs-frame rounded-md p-6">
            <h3 class="ccs-mono-tag text-ice mb-4">{group_label} Checklist</h3>
            <ul>
{items_html}
            </ul>
          </div>"""
        )
    docs_html = "\n".join(doc_cards)

    # 04 Execution steps
    steps = service.get("execution_steps") or []
    step_cols = "lg:grid-cols-5" if len(steps) >= 5 else ("lg:grid-cols-4" if len(steps) == 4 else "lg:grid-cols-3")
    steps_html = "\n".join(
        f"""          <li class="ccs-frame rounded-md p-5 flex flex-col gap-3">
            <span class="ccs-mono-tag ccs-badge-ice self-start">STEP {int(st.get('step', idx + 1)):02d}</span>
            <h3 class="text-sm font-bold text-ink-primary leading-snug">{sanitize_text(st.get('title', ''))}</h3>
            <p class="text-xs text-ink-muted mt-auto">Tracked through digital submission and official portal acknowledgement.</p>
          </li>"""
        for idx, st in enumerate(steps)
    )

    # 05 Deadlines
    deadlines_rows = "\n".join(
        f"""              <tr class="border-b border-hairline last:border-b-0">
                <td class="py-3.5 px-4 font-mono text-xs text-ink-primary whitespace-nowrap">{sanitize_text(row.get('timeline', ''))}</td>
                <td class="py-3.5 px-4 text-sm text-ink-secondary">{sanitize_text(row.get('action', ''))}</td>
                <td class="py-3.5 px-4 font-mono text-xs text-ice whitespace-nowrap">{sanitize_text(row.get('rule', framework))}</td>
                <td class="py-3.5 px-4 text-xs text-ink-muted">{sanitize_text(row.get('risk', 'Per statutory provisions'))}</td>
              </tr>"""
        for row in deadlines_data
    )

    # 08 Related Services (up to 4 siblings in same category)
    rel_chunks = []
    for rel in siblings[:4]:
        rel_href = escape(rel.get("product_path") or f"/{cat}/{rel['id']}/", quote=True)
        rel_chunks.append(
            f"""          <a href="{rel_href}" class="ccs-frame rounded-md p-5 hover:border-ice transition-colors flex flex-col justify-between gap-3">
            <div>
              <span class="ccs-mono-tag text-brass">{sanitize_text(cat_label)}</span>
              <h3 class="text-base font-bold text-ink-primary mt-1.5 leading-snug">{sanitize_text(rel['title'])}</h3>
              <p class="text-xs text-ink-secondary mt-2 leading-relaxed">{sanitize_text((rel.get('short_description') or '')[:120])}...</p>
            </div>
            <span class="ccs-mono-tag text-ice">INR {extract_base_fee(rel) or 0:,} | View Details</span>
          </a>"""
        )
    related_cards = "\n".join(rel_chunks)

    # 09 FAQs
    faq_items = "\n".join(
        f"""          <div class="ccs-frame rounded-md overflow-hidden">
            <button type="button" data-faq-target="faq-{sid}-{idx}" aria-expanded="false" aria-controls="faq-{sid}-{idx}" class="w-full px-5 py-4 flex items-center justify-between gap-4 text-left font-semibold text-ink-primary hover:bg-elevated min-h-[48px]">
              <span>{sanitize_text(faq['question'])}</span>
              <span data-faq-icon class="font-mono text-ice text-lg shrink-0" aria-hidden="true">+</span>
            </button>
            <div id="faq-{sid}-{idx}" class="ccs-faq-panel px-5 pb-5 pt-1 text-sm text-ink-secondary leading-relaxed" hidden>
              <p>{sanitize_text(faq['answer'])}</p>
            </div>
          </div>"""
        for idx, faq in enumerate(faqs)
    )

    govt_fee_label = "Variable by state/slab (at actuals)" if is_govt_var else "Per applicable portal challan (at actuals)"

    return f"""{head_html}
<body class="bg-void text-ink-primary ccs-grid-backdrop font-sans antialiased min-h-screen flex flex-col">
{header_html}

  <main id="main-content"{main_price_attr} class="flex-1">
    <section class="py-12 lg:py-16 border-b border-hairline">
      <div class="ccs-container">
        <nav aria-label="Breadcrumb" class="mb-6">
          <ol class="flex flex-wrap items-center gap-2 ccs-mono-tag text-ink-muted">
            <li><a href="/" class="hover:text-ice min-h-[44px] inline-flex items-center">Home</a></li>
            <li aria-hidden="true">/</li>
            <li><a href="{escape(hub_path, quote=True)}" class="hover:text-ice min-h-[44px] inline-flex items-center">{sanitize_text(cat_label)}</a></li>
            <li aria-hidden="true">/</li>
            <li aria-current="page" class="text-ice">{sanitize_text(title)}</li>
          </ol>
        </nav>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div class="lg:col-span-7">
            <div class="flex flex-wrap items-center gap-2 mb-5">
              <span class="ccs-mono-tag {tier_cls}">{tier_label}</span>
              {fee_badge}
              <span class="ccs-mono-tag text-ink-muted">Indicative estimate: {sanitize_text(turnaround)}</span>
            </div>

            <h1 class="text-3xl sm:text-4xl lg:text-5xl font-extrabold text-ink-primary tracking-tight leading-tight">
              {sanitize_text(title)}
            </h1>

            <p class="text-base sm:text-lg text-ink-secondary mt-4 leading-relaxed">
              {sanitize_text(short_desc)}
            </p>

            <p class="ccs-mono-tag text-ink-muted mt-4">
              Total = Coordination Fee + Actual Government Disbursements + Taxes
            </p>
            <p class="text-xs text-ink-muted mt-1">
              Processing duration is an indicative processing estimate (subject to portal/officer review).
            </p>

            <div class="mt-6 rounded-md bg-brass-soft border border-hairline p-4">
              <p class="ccs-mono-tag text-brass mb-1">STATUTORY CUSTODY NOTICE</p>
              <p class="text-sm text-ink-secondary leading-relaxed">{sanitize_text(custody_note)}</p>
            </div>

            <div class="mt-7 flex flex-wrap gap-3">
              <a href="#calculator" class="ccs-btn-primary text-sm">Open Fee Estimator</a>
              <a href="{wa_href}" target="_blank" rel="noopener noreferrer" class="ccs-btn-ghost text-sm">WhatsApp Desk</a>
              <a href="{PHONE_HREF}" class="ccs-btn-ghost text-sm">{PHONE_DISPLAY}</a>
            </div>
          </div>

          <aside class="lg:col-span-5 ccs-frame rounded-md p-6 sm:p-7">
            <p class="ccs-mono-tag text-brass">SERVICE INQUIRY FORM</p>
            <h2 class="text-xl font-bold text-ink-primary mt-1">Request Scope &amp; Checklist</h2>
            <p class="text-xs text-ink-muted mt-1.5 mb-5">Validated locally in your browser tab. Dispatch via WhatsApp, email, or clipboard.</p>

            <form data-ccs-form="product_dispatch" data-service="{sanitize_text(title)}" data-tier="{tier}" class="space-y-4" novalidate>
              <input type="text" name="website_url_check" tabindex="-1" autocomplete="off" class="sr-only" aria-hidden="true">

              <div>
                <label for="hero-name-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Full Legal Name *</label>
                <input id="hero-name-{sid}" type="text" name="name" required autocomplete="name" placeholder="Full name" class="ccs-control">
              </div>

              <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label for="hero-email-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Work Email *</label>
                  <input id="hero-email-{sid}" type="email" name="email" required autocomplete="email" data-validate="email" placeholder="name@company.com" class="ccs-control">
                </div>
                <div>
                  <label for="hero-phone-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Mobile / WhatsApp *</label>
                  <input id="hero-phone-{sid}" type="tel" name="phone" required autocomplete="tel" data-validate="phone" placeholder="+91 98765 43210" class="ccs-control">
                </div>
              </div>

              <div>
                <label for="hero-state-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">State / Jurisdiction *</label>
                <select id="hero-state-{sid}" name="state" required class="ccs-control">
                    {state_options}
                </select>
              </div>

              <button type="submit" class="ccs-btn-primary w-full text-sm">Prepare Dispatch Brief</button>
              <p class="text-xs text-ink-muted">No automated server storage. Coordination platform disclaimer applies.</p>
            </form>
          </aside>
        </div>
      </div>
    </section>

    <section id="framework" aria-labelledby="framework-heading" class="py-14 border-b border-hairline">
      <div class="ccs-container">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          <div class="lg:col-span-8">
            <div class="flex items-center gap-3 mb-2">
              <span class="ccs-section-num">01</span>
              <span class="ccs-mono-tag text-brass">STATUTORY PROVISIONS</span>
            </div>
            <h2 id="framework-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mb-5">Legal Framework &amp; Regulatory Mandate</h2>
            <div class="ccs-prose">
              {framework_prose_html}
            </div>
          </div>

          <aside class="lg:col-span-4 ccs-frame rounded-md p-6 space-y-4">
            <p class="ccs-mono-tag text-ice">STATUTORY METADATA</p>
            <dl class="space-y-3 text-sm">
              <div class="pb-3 border-b border-hairline">
                <dt class="ccs-mono-tag text-ink-muted">Governing Framework</dt>
                <dd class="text-ink-primary font-semibold mt-1">{sanitize_text(framework)}</dd>
              </div>
              <div class="pb-3 border-b border-hairline">
                <dt class="ccs-mono-tag text-ink-muted">Portal / Authority</dt>
                <dd class="text-ink-primary font-semibold mt-1">{sanitize_text(authority)}</dd>
              </div>
              <div class="pb-3 border-b border-hairline">
                <dt class="ccs-mono-tag text-ink-muted">Indicative Processing Estimate</dt>
                <dd class="text-ink-primary font-semibold mt-1">{sanitize_text(turnaround)} (subject to portal/officer review)</dd>
              </div>
              <div>
                <dt class="ccs-mono-tag text-ink-muted">Government Disbursements</dt>
                <dd class="text-ink-primary font-semibold mt-1">{sanitize_text(govt_fee_label)}</dd>
              </div>
            </dl>
          </aside>
        </div>
      </div>
    </section>

    <section id="eligibility" aria-labelledby="eligibility-heading" class="py-14 border-b border-hairline">
      <div class="ccs-container">
        <div class="mb-8">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">02</span>
            <span class="ccs-mono-tag text-brass">PREREQUISITES</span>
          </div>
          <h2 id="eligibility-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Eligibility Criteria &amp; Applicability</h2>
        </div>

        <ul class="grid grid-cols-1 md:grid-cols-2 gap-4">
{eligibility_html}
        </ul>
      </div>
    </section>

    <section id="documents" aria-labelledby="documents-heading" class="py-14 border-b border-hairline">
      <div class="ccs-container">
        <div class="mb-8">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">03</span>
            <span class="ccs-mono-tag text-brass">VERIFICATION CHECKLIST</span>
          </div>
          <h2 id="documents-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Mandatory Document Checklist</h2>
          <p class="text-sm text-ink-secondary mt-2">Prepare clear, legible, self-attested scans matching statutory records to reduce portal resubmission queries.</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
{docs_html}
        </div>
      </div>
    </section>

    <section id="workflow" aria-labelledby="workflow-heading" class="py-14 border-b border-hairline">
      <div class="ccs-container">
        <div class="mb-8">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">04</span>
            <span class="ccs-mono-tag text-brass">EXECUTION STEPS</span>
          </div>
          <h2 id="workflow-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Statutory Execution Workflow</h2>
        </div>

        <ol class="grid grid-cols-1 sm:grid-cols-2 {step_cols} gap-4">
{steps_html}
        </ol>
      </div>
    </section>

    <section id="schedule" aria-labelledby="schedule-heading" class="py-14 border-b border-hairline">
      <div class="ccs-container">
        <div class="mb-8">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">05</span>
            <span class="ccs-mono-tag text-brass">ONGOING GOVERNANCE</span>
          </div>
          <h2 id="schedule-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Post-Filing Deadlines &amp; Obligations</h2>
          <p class="text-sm text-ink-secondary mt-2">Indicative statutory filing windows subject to MCA, GSTN, CBDT, or IP India circular notifications.</p>
        </div>

        <div class="ccs-frame rounded-md overflow-x-auto">
          <table class="w-full text-left border-collapse min-w-[640px]">
            <thead>
              <tr class="border-b border-hairline bg-elevated">
                <th scope="col" class="py-3.5 px-4 ccs-mono-tag text-ink-secondary">Statutory Timeline</th>
                <th scope="col" class="py-3.5 px-4 ccs-mono-tag text-ink-secondary">Compliance Action</th>
                <th scope="col" class="py-3.5 px-4 ccs-mono-tag text-ink-secondary">Section / Form</th>
                <th scope="col" class="py-3.5 px-4 ccs-mono-tag text-ink-secondary">Key Exposure</th>
              </tr>
            </thead>
            <tbody>
{deadlines_rows}
            </tbody>
          </table>
        </div>
      </div>
    </section>

{constellation_html}

{calculator_html}

    <section id="related" aria-labelledby="related-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-6">
          <div>
            <div class="flex items-center gap-3">
              <span class="ccs-section-num">08</span>
              <span class="ccs-mono-tag text-brass">RELATED SERVICES</span>
            </div>
            <h2 id="related-heading" class="text-2xl font-bold text-ink-primary mt-1">More in {sanitize_text(cat_label)}</h2>
          </div>
          <a href="{escape(hub_path, quote=True)}" class="ccs-btn-ghost text-xs">All {sanitize_text(cat_label)} Services</a>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
{related_cards}
        </div>
      </div>
    </section>

    <section id="faq" aria-labelledby="faq-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container max-w-4xl">
        <div class="mb-6">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">09</span>
            <span class="ccs-mono-tag text-brass">FREQUENTLY ASKED QUESTIONS</span>
          </div>
          <h2 id="faq-heading" class="text-2xl font-bold text-ink-primary mt-1">{sanitize_text(title)} FAQs</h2>
        </div>
        <div class="space-y-3">
{faq_items}
        </div>
      </div>
    </section>

    <section id="inquiry" aria-labelledby="inquiry-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container max-w-3xl">
        <div class="ccs-frame rounded-md p-6 sm:p-8">
          <div class="mb-6">
            <div class="flex items-center gap-3">
              <span class="ccs-section-num">10</span>
              <span class="ccs-mono-tag text-brass">DIRECT DISPATCH CONSOLE</span>
            </div>
            <h2 id="inquiry-heading" class="text-2xl font-bold text-ink-primary mt-1">Initiate {sanitize_text(title)}</h2>
            <p class="text-sm text-ink-secondary mt-2">Share basic parameters to prepare a formatted brief for the {BRAND} desk.</p>
          </div>

          <form data-ccs-form="product_dispatch" data-service="{sanitize_text(title)}" data-tier="{tier}" class="space-y-4" novalidate>
            <input type="text" name="website_url_check" tabindex="-1" autocomplete="off" class="sr-only" aria-hidden="true">

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label for="inq-name-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Full Legal Name *</label>
                <input id="inq-name-{sid}" type="text" name="name" required autocomplete="name" placeholder="Full name" class="ccs-control">
              </div>
              <div>
                <label for="inq-email-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Work Email *</label>
                <input id="inq-email-{sid}" type="email" name="email" required autocomplete="email" data-validate="email" placeholder="name@company.com" class="ccs-control">
              </div>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label for="inq-phone-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Indian Mobile / WhatsApp *</label>
                <input id="inq-phone-{sid}" type="tel" name="phone" required autocomplete="tel" data-validate="phone" placeholder="+91 98765 43210" class="ccs-control">
              </div>
              <div>
                <label for="inq-state-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">State / Jurisdiction *</label>
                <select id="inq-state-{sid}" name="state" required class="ccs-control">
                    {state_options}
                </select>
              </div>
            </div>

            <div>
              <label for="inq-notes-{sid}" class="block ccs-mono-tag text-ink-secondary mb-1.5">Case Notes / Existing Registrations</label>
              <textarea id="inq-notes-{sid}" name="notes" rows="3" placeholder="Share proposed entity names, GSTIN/DIN status, or filing period details..." class="ccs-control"></textarea>
            </div>

            <div class="flex flex-wrap items-center gap-3 pt-2">
              <button type="submit" class="ccs-btn-primary text-sm">Prepare Dispatch Brief</button>
              <a href="{wa_href}" target="_blank" rel="noopener noreferrer" class="ccs-btn-ghost text-sm">Open WhatsApp Directly</a>
            </div>
            <p class="text-xs text-ink-muted">{LEGAL_ENTITY} is a compliance coordination platform, not a law firm or CA/CS practice. See <a href="/experts.html" class="ccs-link">3-Tier Custody Model</a> and <a href="/terms.html" class="ccs-link">Terms</a>.</p>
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
        services = json.load(f)["services"]
    with open("data/service-content.json", encoding="utf-8") as f:
        content_map = json.load(f)["content"]

    by_cat = {}
    for s in services:
        by_cat.setdefault(s["category"], []).append(s)

    print(f"Generating {len(services)} dedicated service pages...")
    for s in services:
        cat = s["category"]
        sid = s["id"]
        siblings = [x for x in by_cat.get(cat, []) if x["id"] != sid]
        target_dir = os.path.join(cat, sid)
        os.makedirs(target_dir, exist_ok=True)
        target_file = os.path.join(target_dir, "index.html")
        with open(target_file, "w", encoding="utf-8") as f:
            f.write(render_product_page(s, content_map, siblings))

    print(f"TOTAL PRODUCT PAGES: {len(services)}")


if __name__ == "__main__":
    main()
