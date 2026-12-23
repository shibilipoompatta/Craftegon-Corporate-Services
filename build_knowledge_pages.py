# -*- coding: utf-8 -*-
"""
build_knowledge_pages.py
Compiles dedicated Sovereign Telemetry (v3) Knowledge Guide pages in Gazette polarity
into /knowledge/ from data/craftegon-knowledge-hub.json.
Generates:
  - /knowledge/index.html (with client-side filter/search wired to knowledge-hub.js)
  - 11 /knowledge/<slug>.html standalone statutory manuals
"""

import html
import json
import os
import re
from urllib.parse import quote

from shared_chrome import (
    BRAND,
    EMAIL,
    LEGAL_ENTITY,
    PHONE_DISPLAY,
    PHONE_HREF,
    WA_URL,
    render_footer,
    render_head,
    render_header,
)

CANONICAL_DOMAIN = "https://corporateservices.craftegon.com"

CATEGORY_HUBS = {
    "business-setup": {
        "name": "Business Setup & Formation",
        "short": "Business Setup",
        "hub_url": "/business-setup/",
        "code": "HUB-01",
    },
    "gst-advisory": {
        "name": "GST Advisory & Filings",
        "short": "GST Advisory",
        "hub_url": "/gst-advisory/",
        "code": "HUB-02",
    },
    "corporate-governance": {
        "name": "Corporate Governance & MCA",
        "short": "MCA & Governance",
        "hub_url": "/corporate-governance/",
        "code": "HUB-03",
    },
    "direct-tax": {
        "name": "Direct Tax & TDS Advisory",
        "short": "Direct Tax",
        "hub_url": "/direct-tax/",
        "code": "HUB-04",
    },
    "brand-protection": {
        "name": "Brand Protection & Trademarks",
        "short": "Trademark & IP",
        "hub_url": "/brand-protection/",
        "code": "HUB-05",
    },
    "workforce-digital": {
        "name": "Workforce & Digital Infrastructure",
        "short": "Workforce & DPDP",
        "hub_url": "/workforce-digital/",
        "code": "HUB-06",
    },
}

FILTER_CATEGORIES = [
    ("all", "All Manuals"),
    ("business-setup", "Business Setup"),
    ("gst-advisory", "GST Advisory"),
    ("corporate-governance", "MCA & Governance"),
    ("direct-tax", "Direct Tax"),
    ("brand-protection", "Trademark & IP"),
    ("workforce-digital", "Workforce & DPDP"),
]


def sanitize_text(text):
    """Strip emojis, replace em/en dashes, and normalize currency/quote typography."""
    if text is None:
        return ""
    s = str(text)
    s = s.replace("\u2014", " - ").replace("\u2013", " - ")
    s = s.replace("\u2018", "'").replace("\u2019", "'")
    s = s.replace("\u201c", '"').replace("\u201d", '"')
    s = s.replace("\u2026", "...")
    s = s.replace("\u20b9", "INR ")
    s = re.sub(
        r"[\U0001F000-\U0001FFFF\u2600-\u27BF\u2300-\u23FF\u2B00-\u2BFF\uFE0F\u200D]",
        "",
        s,
    )
    s = re.sub(r"  +", " ", s).strip()
    return s


def esc(text):
    return html.escape(sanitize_text(text), quote=True)


def build_wa_href(message):
    return f"{WA_URL}?text={quote(sanitize_text(message), safe='')}"


def render_related_guides(current_guide, all_guides):
    """Render up to 3 related statutory manuals prioritizing the same category."""
    cur_slug = current_guide.get("slug", "")
    cur_cat = current_guide.get("category", "")
    same_cat = [g for g in all_guides if g.get("slug") != cur_slug and g.get("category") == cur_cat]
    other_cat = [g for g in all_guides if g.get("slug") != cur_slug and g.get("category") != cur_cat]
    picks = (same_cat + other_cat)[:3]
    if not picks:
        return ""

    cards = []
    for g in picks:
        cat_info = CATEGORY_HUBS.get(g.get("category", ""), {"short": "Statutory Manual"})
        g_slug = g.get("slug", "")
        cards.append(
            f"""          <article class="ccs-frame p-5 flex flex-col justify-between gap-3">
            <div>
              <div class="flex items-center justify-between gap-2 mb-2">
                <span class="ccs-mono-tag ccs-badge-ice">{esc(cat_info['short'])}</span>
                <span class="ccs-mono-tag text-ink-muted">{esc(g.get('read_time', '6 min read'))}</span>
              </div>
              <h3 class="text-base font-bold text-ink-primary leading-snug">
                <a href="/knowledge/{esc(g_slug)}.html" class="hover:text-ice transition-colors">{esc(g.get('title', ''))}</a>
              </h3>
            </div>
            <a href="/knowledge/{esc(g_slug)}.html" class="ccs-link text-xs font-semibold min-h-[44px] inline-flex items-center">Read Manual</a>
          </article>"""
        )

    return f"""    <section aria-labelledby="related-heading" class="py-12 border-t border-hairline">
      <div class="ccs-container">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-6">
          <div>
            <p class="ccs-mono-tag text-brass">CROSS-REFERENCE INDEX</p>
            <h2 id="related-heading" class="text-2xl font-bold text-ink-primary mt-1">Related Statutory Manuals</h2>
          </div>
          <a href="/knowledge/" class="ccs-link text-xs font-semibold min-h-[44px] inline-flex items-center">View All {len(all_guides)} Manuals</a>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
{chr(10).join(cards)}
        </div>
      </div>
    </section>"""


def generate_guide_page(guide, all_guides):
    raw_title = sanitize_text(guide.get("title", "Statutory Manual"))
    title = esc(raw_title)
    meta_desc = sanitize_text(guide.get("meta_description", ""))
    slug = guide.get("slug", "")
    cat_key = guide.get("category", "business-setup")
    cat_info = CATEGORY_HUBS.get(
        cat_key,
        {"name": "Corporate Compliance", "short": "Compliance", "hub_url": "/business-setup/", "code": "HUB-00"},
    )
    hub_name = esc(cat_info["name"])
    hub_short = esc(cat_info["short"])
    hub_url = cat_info["hub_url"]
    hub_code = esc(cat_info["code"])
    read_time = esc(guide.get("read_time", "6 min read"))
    last_updated = esc(guide.get("last_updated", "2026-10-31"))
    sections = guide.get("detailed_sections", {})
    overview = esc(sections.get("overview", ""))
    canonical_url = f"{CANONICAL_DOMAIN}/knowledge/{slug}.html"
    wa_href = build_wa_href(f"Hi CraftEgon, I have a question regarding: {raw_title}")

    # 01 Eligibility
    eligibility_items = []
    for item in sections.get("eligibility", []):
        eligibility_items.append(
            f"""              <li class="flex items-start gap-3">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" class="text-ice shrink-0 mt-1" aria-hidden="true"><path d="M5 13l4 4L19 7"/></svg>
                <span class="text-sm text-ink-secondary leading-relaxed">{esc(item)}</span>
              </li>"""
        )
    eligibility_html = "\n".join(eligibility_items)

    # 02 Step-by-Step Procedure
    step_cards = []
    for s in sections.get("step_by_step_procedure", []):
        step_num = f"{int(s.get('step', 0)):02d}"
        step_cards.append(
            f"""              <article class="ccs-frame-elevated rounded-md p-5 flex items-start gap-4">
                <span class="ccs-mono-tag ccs-badge-brass shrink-0 mt-0.5 tabular-nums">STEP {step_num}</span>
                <div class="min-w-0">
                  <h3 class="text-base font-bold text-ink-primary">{esc(s.get('title', ''))}</h3>
                  <p class="text-sm text-ink-secondary leading-relaxed mt-1.5">{esc(s.get('detail', ''))}</p>
                </div>
              </article>"""
        )
    steps_html = "\n".join(step_cards)

    # 03 Mandatory Documents
    doc_cards = []
    for idx, doc_item in enumerate(sections.get("required_documents", []), start=1):
        doc_cards.append(
            f"""              <li class="ccs-frame-elevated rounded-md p-4 flex items-start gap-3">
                <span class="ccs-mono-tag text-ice shrink-0 mt-0.5 tabular-nums">D{idx:02d}</span>
                <span class="text-sm text-ink-secondary leading-relaxed">{esc(doc_item)}</span>
              </li>"""
        )
    docs_html = "\n".join(doc_cards)

    # 04 Compliance Timeline Table
    compliance_rows = []
    for item in sections.get("compliance_checklist", []):
        compliance_rows.append(
            f"""                  <tr class="border-b border-hairline">
                    <td class="py-3 px-4 font-mono text-xs text-ink-primary whitespace-nowrap tabular-nums">{esc(item.get('timeline', ''))}</td>
                    <td class="py-3 px-4 text-sm text-ink-secondary leading-relaxed">{esc(item.get('compliance', ''))}</td>
                  </tr>"""
        )
    compliance_html = "\n".join(compliance_rows)

    # 05 FAQs (delegated data-faq-target accordion - zero inline onclick)
    faq_blocks = []
    for idx, faq in enumerate(guide.get("faqs", [])):
        panel_id = f"faq-{slug}-{idx}"
        faq_blocks.append(
            f"""              <div class="ccs-frame rounded-md overflow-hidden">
                <button type="button" data-faq-target="{esc(panel_id)}" aria-expanded="false" aria-controls="{esc(panel_id)}" class="w-full text-left px-5 py-4 min-h-[48px] flex items-center justify-between gap-4 text-sm font-semibold text-ink-primary hover:bg-elevated transition-colors">
                  <span>{esc(faq.get('question', ''))}</span>
                  <span data-faq-icon class="ccs-mono-tag text-ice shrink-0" aria-hidden="true">+</span>
                </button>
                <div id="{esc(panel_id)}" class="ccs-faq-panel px-5 pb-4 pt-3 border-t border-hairline text-sm text-ink-secondary leading-relaxed" hidden>
                  {esc(faq.get('answer', ''))}
                </div>
              </div>"""
        )
    faqs_html = "\n".join(faq_blocks)

    head = render_head(
        title=f"{raw_title} | CraftEgon Knowledge Hub",
        description=meta_desc,
        canonical_url=canonical_url,
        polarity="gazette",
    )
    header = render_header(active="knowledge")
    related = render_related_guides(guide, all_guides)
    footer = render_footer(include_knowledge=False)

    return f"""{head}
<body class="ccs-grid-backdrop min-h-screen flex flex-col">
{header}

  <main id="main-content" class="flex-grow">
    <section class="py-10 md:py-14 border-b border-hairline">
      <div class="ccs-container">
        <nav aria-label="Breadcrumb" class="mb-6">
          <ol class="flex flex-wrap items-center gap-2 text-xs font-mono text-ink-muted">
            <li><a href="/" class="hover:text-ice transition-colors">Home</a></li>
            <li aria-hidden="true">/</li>
            <li><a href="/knowledge/" class="hover:text-ice transition-colors">Knowledge Hub</a></li>
            <li aria-hidden="true">/</li>
            <li><a href="{hub_url}" class="hover:text-ice transition-colors">{hub_short}</a></li>
            <li aria-hidden="true">/</li>
            <li aria-current="page" class="text-ink-primary truncate max-w-xs">{title}</li>
          </ol>
        </nav>

        <div class="ccs-frame ccs-strata-plate rounded-md p-6 sm:p-10">
          <div class="flex flex-wrap items-center gap-2.5 mb-5">
            <span class="ccs-mono-tag ccs-badge-ice">{hub_code} | {hub_short}</span>
            <span class="ccs-mono-tag ccs-badge-brass">UPDATED {last_updated}</span>
            <span class="ccs-mono-tag text-ink-muted">{read_time}</span>
          </div>

          <h1 class="text-2xl sm:text-3xl md:text-4xl font-extrabold text-ink-primary tracking-tight leading-tight max-w-4xl">{title}</h1>

          <div class="ccs-prose mt-4">
            <p class="text-base text-ink-secondary">{overview}</p>
          </div>

          <div class="mt-6 pt-6 border-t border-hairline flex flex-wrap items-center justify-between gap-4">
            <div class="text-xs text-ink-muted">
              <p class="font-semibold text-ink-primary">{BRAND} Reference Desk</p>
              <p class="mt-0.5">Informational statutory summary. Regulated filings are executed by empaneled ICAI / ICSI / IP professionals.</p>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <a href="#dispatch" class="ccs-btn-primary text-xs">Coordinate Filing</a>
              <a href="{wa_href}" target="_blank" rel="noopener noreferrer" data-contextual-wa class="ccs-btn-ghost text-xs">Ask Desk on WhatsApp</a>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="py-10 md:py-14">
      <div class="ccs-container">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-10 items-start">
          <div class="lg:col-span-8 space-y-10 min-w-0">
            <nav aria-label="In this manual" class="ccs-frame rounded-md p-6">
              <p class="ccs-mono-tag text-brass mb-3">TABLE OF CONTENTS</p>
              <ol class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm font-medium">
                <li><a href="#eligibility" class="ccs-link min-h-[44px] inline-flex items-center gap-2"><span class="ccs-mono-tag text-ink-muted">01</span>Eligibility &amp; Prerequisites</a></li>
                <li><a href="#procedure" class="ccs-link min-h-[44px] inline-flex items-center gap-2"><span class="ccs-mono-tag text-ink-muted">02</span>Step-by-Step Procedure</a></li>
                <li><a href="#documents" class="ccs-link min-h-[44px] inline-flex items-center gap-2"><span class="ccs-mono-tag text-ink-muted">03</span>Mandatory Documents</a></li>
                <li><a href="#compliance" class="ccs-link min-h-[44px] inline-flex items-center gap-2"><span class="ccs-mono-tag text-ink-muted">04</span>Compliance Windows</a></li>
                <li><a href="#faqs" class="ccs-link min-h-[44px] inline-flex items-center gap-2"><span class="ccs-mono-tag text-ink-muted">05</span>Frequently Asked Questions</a></li>
                <li><a href="#dispatch" class="ccs-link min-h-[44px] inline-flex items-center gap-2"><span class="ccs-mono-tag text-ink-muted">06</span>Direct Coordination Brief</a></li>
              </ol>
            </nav>

            <section id="eligibility" class="scroll-mt-24 ccs-frame rounded-md p-6 sm:p-8">
              <div class="flex items-center gap-3 mb-4">
                <span class="ccs-section-num">01</span>
                <span class="ccs-mono-tag text-brass">PREREQUISITES</span>
              </div>
              <h2 class="text-xl sm:text-2xl font-bold text-ink-primary">Eligibility Criteria &amp; Statutory Requirements</h2>
              <div class="ccs-prose mt-3">
                <p>Verify the following statutory requirements before initiating electronic filings on MCA V3, GSTN, CBDT, FoSCoS, or IP India portals.</p>
              </div>
              <ul class="space-y-3 mt-5">
{eligibility_html}
              </ul>
            </section>

            <section id="procedure" class="scroll-mt-24 space-y-4">
              <div class="flex items-center gap-3">
                <span class="ccs-section-num">02</span>
                <span class="ccs-mono-tag text-brass">EXECUTION SEQUENCE</span>
              </div>
              <h2 class="text-xl sm:text-2xl font-bold text-ink-primary">Step-by-Step Filing Procedure</h2>
              <div class="ccs-prose">
                <p>Standard electronic filing sequence used by our coordination desk and empaneled professionals to reduce avoidable resubmission queries.</p>
              </div>
              <div class="space-y-3 pt-1">
{steps_html}
              </div>
            </section>

            <section id="documents" class="scroll-mt-24 ccs-frame rounded-md p-6 sm:p-8">
              <div class="flex items-center gap-3 mb-4">
                <span class="ccs-section-num">03</span>
                <span class="ccs-mono-tag text-brass">DOSSIER INPUTS</span>
              </div>
              <h2 class="text-xl sm:text-2xl font-bold text-ink-primary">Mandatory Document Checklist</h2>
              <div class="ccs-prose mt-3">
                <p>Keep clear, legible PDF or JPEG scans ready for identity verification and portal attachment. Never share passwords over unencrypted channels.</p>
              </div>
              <ul class="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-5">
{docs_html}
              </ul>
            </section>

            <section id="compliance" class="scroll-mt-24 ccs-frame rounded-md p-6 sm:p-8">
              <div class="flex items-center gap-3 mb-4">
                <span class="ccs-section-num">04</span>
                <span class="ccs-mono-tag text-brass">POST-APPROVAL SCHEDULE</span>
              </div>
              <h2 class="text-xl sm:text-2xl font-bold text-ink-primary">Post-Registration Compliance Windows</h2>
              <div class="ccs-prose mt-3">
                <p>Standard statutory timelines referenced below are indicative and subject to official circulars or portal extensions issued by the respective authority.</p>
              </div>
              <div class="overflow-x-auto border border-hairline rounded-md mt-5">
                <table class="w-full text-left border-collapse">
                  <thead>
                    <tr class="bg-elevated border-b border-hairline">
                      <th scope="col" class="py-3 px-4 font-mono text-xs uppercase tracking-wider text-ink-muted">Standard Timeline</th>
                      <th scope="col" class="py-3 px-4 font-mono text-xs uppercase tracking-wider text-ink-muted">Compliance Obligation</th>
                    </tr>
                  </thead>
                  <tbody>
{compliance_html}
                  </tbody>
                </table>
              </div>
            </section>

            <section id="faqs" class="scroll-mt-24 space-y-4">
              <div class="flex items-center gap-3">
                <span class="ccs-section-num">05</span>
                <span class="ccs-mono-tag text-brass">CLARIFICATIONS</span>
              </div>
              <h2 class="text-xl sm:text-2xl font-bold text-ink-primary">Frequently Asked Questions</h2>
              <div class="space-y-3 pt-1">
{faqs_html}
              </div>
            </section>

            <section class="ccs-frame-elevated rounded-md p-6 sm:p-8">
              <p class="ccs-mono-tag text-brass mb-2">FEE &amp; CUSTODY DISCLOSURE</p>
              <h2 class="text-lg font-bold text-ink-primary">Transparent Statutory Billing Structure</h2>
              <div class="ccs-prose mt-2">
                <p class="text-sm">Published fees across CraftEgon are indicative coordination fees: <strong>Total = Coordination Fee + Actual Government Disbursements + Taxes</strong>. Statutory attestations and portal signatures are handled strictly by empaneled professionals under Tier-02 custody; litigation and tribunal matters are referred to enrolled advocates under the Advocates Act, 1961 (INR 0 referral fee).</p>
              </div>
              <div class="flex flex-wrap gap-3 mt-5">
                <a href="{hub_url}" class="ccs-btn-primary text-xs">Open {hub_short} Hub</a>
                <a href="/experts.html" class="ccs-btn-ghost text-xs">Inspect 3-Tier Framework</a>
              </div>
            </section>
          </div>

          <aside id="dispatch" class="lg:col-span-4 lg:sticky lg:top-28 space-y-5 scroll-mt-24">
            <div class="ccs-frame rounded-md p-6">
              <div class="flex items-center justify-between gap-2 mb-4">
                <span class="ccs-mono-tag ccs-badge-ice">DIRECT DISPATCH</span>
                <span class="ccs-mono-tag ccs-badge-live"><span class="ccs-dot-live" aria-hidden="true"></span>DESK OPEN</span>
              </div>

              <h2 class="text-lg font-bold text-ink-primary">Request Coordination Brief</h2>
              <p class="text-xs text-ink-muted mt-1 leading-relaxed">Prepare a local inquiry brief for this topic. Choose WhatsApp or Email after validation to dispatch directly to {LEGAL_ENTITY}.</p>

              <form data-ccs-form="guide_dispatch" data-service="{title}" data-tier="2" class="space-y-4 mt-5" novalidate>
                <div class="sr-only" aria-hidden="true">
                  <label for="website_url_check_{esc(slug)}">Leave this field empty</label>
                  <input id="website_url_check_{esc(slug)}" type="text" name="website_url_check" tabindex="-1" autocomplete="off">
                </div>

                <div>
                  <label for="guide-name" class="block ccs-mono-tag text-ink-secondary mb-1.5">Full Name *</label>
                  <input id="guide-name" type="text" name="name" required autocomplete="name" placeholder="Applicant or Director Name" class="ccs-control">
                </div>

                <div>
                  <label for="guide-phone" class="block ccs-mono-tag text-ink-secondary mb-1.5">Mobile / WhatsApp *</label>
                  <input id="guide-phone" type="tel" name="phone" required data-validate="phone" autocomplete="tel" placeholder="+91 98765 43210" class="ccs-control">
                </div>

                <div>
                  <label for="guide-email" class="block ccs-mono-tag text-ink-secondary mb-1.5">Email (Optional)</label>
                  <input id="guide-email" type="email" name="email" data-validate="email" autocomplete="email" placeholder="name@company.com" class="ccs-control">
                </div>

                <div>
                  <label for="guide-service" class="block ccs-mono-tag text-ink-secondary mb-1.5">Reference Topic</label>
                  <input id="guide-service" type="text" name="service" readonly value="{title}" class="ccs-control text-ink-muted">
                </div>

                <button type="submit" class="ccs-btn-primary w-full text-xs">Prepare Direct Dispatch</button>
              </form>

              <div class="mt-5 pt-4 border-t border-hairline text-xs text-ink-muted space-y-2">
                <p>Indicative billing: Total = Coordination Fee + Actual Government Disbursements + Taxes.</p>
                <p class="font-mono"><a href="{PHONE_HREF}" class="ccs-link">{PHONE_DISPLAY}</a> | <a href="mailto:{EMAIL}" class="ccs-link">{EMAIL}</a></p>
              </div>
            </div>

            <div class="ccs-frame-elevated rounded-md p-5">
              <p class="ccs-mono-tag text-brass mb-2">RELATED PRACTICE HUB</p>
              <p class="text-sm font-semibold text-ink-primary">{hub_name}</p>
              <div class="flex flex-col gap-2 mt-3">
                <a href="{hub_url}" class="ccs-link text-xs font-semibold min-h-[44px] inline-flex items-center">Browse {hub_short} Services</a>
                <a href="/licenses.html" class="ccs-link text-xs font-semibold min-h-[44px] inline-flex items-center">Statutory Licenses Directory</a>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </section>

{related}
  </main>

{footer}"""


def generate_knowledge_index(guides):
    filter_buttons = []
    for key, label in FILTER_CATEGORIES:
        is_all = key == "all"
        pressed = "true" if is_all else "false"
        active_cls = " is-active" if is_all else ""
        filter_buttons.append(
            f'          <button type="button" data-knowledge-filter="{esc(key)}" aria-pressed="{pressed}" class="ccs-chip{active_cls}">{esc(label)}</button>'
        )

    fallback_cards = []
    for g in guides:
        cat_key = g.get("category", "business-setup")
        cat_info = CATEGORY_HUBS.get(cat_key, {"short": "Statutory Manual"})
        g_slug = g.get("slug", "")
        fallback_cards.append(
            f"""        <article class="ccs-frame p-6 flex flex-col justify-between gap-4">
          <div>
            <div class="flex items-center justify-between gap-2 mb-3">
              <span class="ccs-mono-tag ccs-badge-ice">{esc(cat_info['short'])}</span>
              <span class="ccs-mono-tag text-ink-muted">{esc(g.get('read_time', '6 min read'))}</span>
            </div>
            <h3 class="text-lg font-bold text-ink-primary leading-snug mb-2">
              <a href="/knowledge/{esc(g_slug)}.html" class="hover:text-ice transition-colors">{esc(g.get('title', ''))}</a>
            </h3>
            <p class="text-sm text-ink-secondary leading-relaxed">{esc(g.get('meta_description', ''))}</p>
          </div>
          <div class="pt-4 border-t border-hairline flex items-center justify-between gap-2">
            <a href="/knowledge/{esc(g_slug)}.html" class="text-xs font-semibold text-ice hover:underline min-h-[44px] inline-flex items-center">Read Manual</a>
            <span class="ccs-mono-tag text-ink-muted">{esc(cat_key.upper())}</span>
          </div>
        </article>"""
        )

    hub_tiles = []
    for key, info in CATEGORY_HUBS.items():
        count = sum(1 for g in guides if g.get("category") == key)
        hub_tiles.append(
            f"""        <a href="{info['hub_url']}" class="ccs-frame p-5 hover:border-ice transition-colors block min-h-[44px]">
          <div class="flex items-center justify-between gap-2 mb-2">
            <span class="ccs-mono-tag text-brass">{esc(info['code'])}</span>
            <span class="ccs-mono-tag text-ink-muted">{count} manual{'s' if count != 1 else ''}</span>
          </div>
          <p class="text-sm font-bold text-ink-primary">{esc(info['name'])}</p>
        </a>"""
        )

    head = render_head(
        title="Statutory Manuals & Compliance Knowledge Hub | CraftEgon Corporate Services",
        description="Reference manuals covering Private Limited and LLP incorporation, GST registration and returns, Trademark filings, Annual ROC compliance, Corporate ITR, and DPDP Act 2023 in India.",
        canonical_url=f"{CANONICAL_DOMAIN}/knowledge/",
        polarity="gazette",
    )
    header = render_header(active="knowledge")
    footer = render_footer(include_knowledge=True)

    return f"""{head}
<body class="ccs-grid-backdrop min-h-screen flex flex-col">
{header}

  <main id="main-content" class="flex-grow">
    <section class="py-10 md:py-16 border-b border-hairline">
      <div class="ccs-container">
        <nav aria-label="Breadcrumb" class="mb-6">
          <ol class="flex flex-wrap items-center gap-2 text-xs font-mono text-ink-muted">
            <li><a href="/" class="hover:text-ice transition-colors">Home</a></li>
            <li aria-hidden="true">/</li>
            <li aria-current="page" class="text-ink-primary">Knowledge Hub</li>
          </ol>
        </nav>

        <div class="max-w-3xl">
          <p class="ccs-mono-tag text-brass mb-3">GAZETTE ARCHIVE // {len(guides)} STATUTORY MANUALS</p>
          <h1 class="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight leading-tight">Statutory Manuals &amp; Compliance Guides</h1>
          <div class="ccs-prose mt-4">
            <p class="text-base text-ink-secondary">Structured reference manuals covering eligibility thresholds, MCA V3 / GSTN / IP India filing sequences, document checklists, and post-registration compliance windows across Indian corporate law.</p>
          </div>
        </div>
      </div>
    </section>

    <section aria-labelledby="catalog-heading" class="py-10 md:py-14">
      <div class="ccs-container">
        <h2 id="catalog-heading" class="sr-only">Filter Statutory Manuals</h2>

        <div class="ccs-frame rounded-md p-5 sm:p-6 mb-8 space-y-4">
          <div class="grid grid-cols-1 lg:grid-cols-12 gap-4 items-end">
            <div class="lg:col-span-5">
              <label for="ccs-knowledge-search" class="block ccs-mono-tag text-ink-secondary mb-1.5">Search Manuals</label>
              <input id="ccs-knowledge-search" type="search" placeholder="Search SPICe+, GSTR-3B, TM-A, AOC-4, DPDP..." autocomplete="off" class="ccs-control">
            </div>
            <div class="lg:col-span-7 flex flex-wrap items-center justify-between gap-2">
              <p id="ccs-knowledge-status" role="status" aria-live="polite" class="ccs-mono-tag text-ink-muted">{len(guides)} statutory manuals shown</p>
              <span class="ccs-mono-tag ccs-badge-brass">GAZETTE READING EDITION</span>
            </div>
          </div>

          <div class="flex flex-wrap gap-2 pt-3 border-t border-hairline" role="group" aria-label="Filter manuals by statutory hub">
{chr(10).join(filter_buttons)}
          </div>
        </div>

        <div id="ccs-knowledge-grid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
{chr(10).join(fallback_cards)}
        </div>
      </div>
    </section>

    <section aria-labelledby="hubs-heading" class="py-12 border-t border-hairline">
      <div class="ccs-container">
        <div class="flex items-center gap-3 mb-2">
          <span class="ccs-section-num">01</span>
          <span class="ccs-mono-tag text-brass">PRACTICE DIRECTORY</span>
        </div>
        <h2 id="hubs-heading" class="text-2xl font-bold text-ink-primary mb-6">Explore by Practice Hub</h2>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
{chr(10).join(hub_tiles)}
        </div>
      </div>
    </section>
  </main>

{footer}"""


def main():
    print("Compiling Sovereign Telemetry (v3) Knowledge Pages (Gazette polarity)...")
    with open("data/craftegon-knowledge-hub.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    guides = data.get("guides", [])
    os.makedirs("knowledge", exist_ok=True)

    for guide in guides:
        slug = guide["slug"]
        filepath = os.path.join("knowledge", f"{slug}.html")
        with open(filepath, "w", encoding="utf-8") as out_f:
            out_f.write(generate_guide_page(guide, guides))
        print(f"Generated: {filepath}")

    index_path = os.path.join("knowledge", "index.html")
    with open(index_path, "w", encoding="utf-8") as out_f:
        out_f.write(generate_knowledge_index(guides))
    print(f"Generated: {index_path}")

    print(f"Done: 1 index + {len(guides)} guide pages ({1 + len(guides)} total HTML files).")


if __name__ == "__main__":
    main()
