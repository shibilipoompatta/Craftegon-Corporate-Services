# -*- coding: utf-8 -*-
"""
build_legal_pages.py
Generates Sovereign Telemetry (v3) legal & institutional pages in Gazette polarity:
  1. terms.html + terms/index.html (Terms & Conditions)
  2. privacy.html + privacy/index.html (Privacy Policy)
  3. data-policy.html + data-policy/index.html (Data Protection Policy - DPDP Act 2023)
  4. about.html + about/index.html (About CraftEgon LLP + 3-Tier Guilloche trust strip)
Total: 8 HTML files.
"""

import html
import os
import re

from shared_chrome import (
    BRAND,
    EMAIL,
    EMAIL_HREF,
    LEGAL_ENTITY,
    OFFICE_HQ,
    OFFICE_TECH,
    PHONE_DISPLAY,
    PHONE_HREF,
    WA_URL,
    render_footer,
    render_guilloche_trust_strip,
    render_head,
    render_header,
)

CANONICAL_DOMAIN = "https://corporateservices.craftegon.com"

LEGAL_NAV = [
    ("About CraftEgon", "/about.html", "about"),
    ("Terms & Conditions", "/terms.html", "terms"),
    ("Privacy Policy", "/privacy.html", "privacy"),
    ("Data Policy (DPDP)", "/data-policy.html", "data-policy"),
    ("3-Tier Custody", "/experts.html", "experts"),
    ("Contact Desk", "/contact.html", "contact"),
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


def render_legal_page(
    slug,
    title,
    meta_desc,
    kicker,
    heading,
    subtitle,
    meta_pairs,
    toc_items,
    body_html,
    article_footer_html="",
    after_main_section="",
):
    canonical_url = f"{CANONICAL_DOMAIN}/{slug}.html"
    head = render_head(
        title=f"{sanitize_text(title)} | {BRAND}",
        description=sanitize_text(meta_desc),
        canonical_url=canonical_url,
        polarity="gazette",
    )
    header = render_header(active="")
    footer = render_footer(include_constellation=False, include_calculator=False, include_knowledge=False)

    meta_cells = "\n".join(
        f"""            <div>
              <dt class="ccs-mono-tag text-ink-muted">{esc(label)}</dt>
              <dd class="text-xs font-semibold text-ink-primary mt-1">{esc(val)}</dd>
            </div>"""
        for label, val in meta_pairs
    )

    toc_links = "\n".join(
        f'                <li><a href="#{esc(sec_id)}" class="flex items-start gap-2.5 py-2 min-h-[44px] text-xs font-medium text-ink-secondary hover:text-ice transition-colors border-b border-hairline"><span class="ccs-mono-tag text-brass shrink-0 mt-0.5 tabular-nums">{idx:02d}</span><span>{esc(label)}</span></a></li>'
        for idx, (sec_id, label) in enumerate(toc_items, start=1)
    )

    sibling_rows = []
    for label, href, key in LEGAL_NAV:
        aria_attr = ' aria-current="page"' if key == slug else ""
        cls = "text-ice font-semibold" if key == slug else "text-ink-secondary hover:text-ice transition-colors"
        sibling_rows.append(
            f'                <li><a href="{href}"{aria_attr} class="min-h-[44px] inline-flex items-center text-xs font-medium {cls}">{esc(label)}</a></li>'
        )
    sibling_links = "\n".join(sibling_rows)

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
            <li><span>Institutional &amp; Legal</span></li>
            <li aria-hidden="true">/</li>
            <li aria-current="page" class="text-ink-primary">{esc(heading)}</li>
          </ol>
        </nav>

        <div class="max-w-4xl">
          <p class="ccs-mono-tag ccs-badge-brass mb-4">{esc(kicker)}</p>
          <h1 class="text-3xl sm:text-4xl font-extrabold text-ink-primary tracking-tight leading-tight">{esc(heading)}</h1>
          <div class="ccs-prose mt-4">
            <p class="text-base text-ink-secondary">{esc(subtitle)}</p>
          </div>
        </div>

        <dl class="ccs-frame rounded-md p-5 sm:p-6 mt-8 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
{meta_cells}
        </dl>
      </div>
    </section>

    <section class="py-10 md:py-14">
      <div class="ccs-container">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-10 items-start">
          <aside class="lg:col-span-4 lg:sticky lg:top-28 space-y-5">
            <nav aria-label="Document sections" class="ccs-frame rounded-md p-5">
              <p class="ccs-mono-tag text-brass mb-2">DOCUMENT INDEX</p>
              <ol>
{toc_links}
              </ol>
            </nav>

            <nav aria-label="Legal & institutional directory" class="ccs-frame-elevated rounded-md p-5">
              <p class="ccs-mono-tag text-brass mb-2">GOVERNANCE ARCHIVE</p>
              <ul class="space-y-0.5">
{sibling_links}
              </ul>
            </nav>
          </aside>

          <article class="lg:col-span-8 min-w-0 ccs-frame rounded-md p-6 sm:p-10">
            <div class="ccs-prose space-y-8">
{body_html}
            </div>
{article_footer_html}
          </article>
        </div>
      </div>
    </section>

{after_main_section}
  </main>

{footer}"""


def dual_office_card(title="Grievance & Compliance Desk"):
    return f"""              <div class="ccs-frame-elevated rounded-md p-5 space-y-2 text-sm text-ink-secondary">
                <p class="ccs-mono-tag text-brass">{esc(title)}</p>
                <p><strong class="text-ink-primary">Entity:</strong> {LEGAL_ENTITY} ({BRAND})</p>
                <p><strong class="text-ink-primary">HQ:</strong> {OFFICE_HQ}</p>
                <p><strong class="text-ink-primary">Tech Office:</strong> {OFFICE_TECH}</p>
                <p><strong class="text-ink-primary">Email:</strong> <a href="{EMAIL_HREF}" class="ccs-link font-mono">{EMAIL}</a></p>
                <p><strong class="text-ink-primary">Phone / WhatsApp:</strong> <a href="{PHONE_HREF}" class="ccs-link font-mono">{PHONE_DISPLAY}</a></p>
              </div>"""


def generate_terms():
    toc = [
        ("acceptance", "Acceptance of Terms"),
        ("positioning", "Platform Role & Non-Litigation Boundary"),
        ("scope", "Scope of Coordination Services"),
        ("client-duties", "Client Responsibilities & Authenticity"),
        ("pricing", "Indicative Fee Structure & Disbursements"),
        ("resubmissions", "Resubmissions & Portal Discretion"),
        ("liability", "Limitation of Liability & Force Majeure"),
        ("jurisdiction", "Governing Law & Jurisdiction"),
    ]
    body = f"""              <section id="acceptance" class="scroll-mt-24">
                <h2>1. Acceptance of Terms &amp; Digital Engagement</h2>
                <p>By accessing <code>corporateservices.craftegon.com</code>, submitting an inquiry brief, or engaging coordination services offered by {LEGAL_ENTITY} operating as {BRAND} ("CCS"), you ("Client", "User", "Data Principal") agree to these Terms and Conditions. If you do not accept these terms, please refrain from using the platform.</p>
              </section>

              <section id="positioning" class="scroll-mt-24">
                <h2>2. Platform Role &amp; Non-Litigation Boundary</h2>
                <div class="ccs-frame-elevated rounded-md p-5 my-4">
                  <p class="ccs-mono-tag text-brass mb-2">MANDATORY STATUTORY BOUNDARY</p>
                  <p class="text-sm text-ink-secondary mb-0"><strong>CraftEgon Corporate Services is a coordination platform, not a law firm and not a CA/CS practice.</strong> CCS does not maintain a statutory law practice and does not provide judicial advocacy, court appearances, or litigation representation before Courts of Law or Tribunals (NCLT, NCLAT, High Courts, or the Supreme Court).</p>
                </div>
                <p>All litigation, tribunal representation, and formal legal advocacy are referred solely to independent, enrolled advocates governed by the Advocates Act, 1961 (INR 0 referral fee). Statutory audits under the Companies Act, 2013, tax audits under Section 44AB of the Income Tax Act, 1961, secretarial audits, DSC-signed MCA V3 filings, and trademark filings are executed by independent practicing Chartered Accountants (ICAI), Company Secretaries (ICSI), and registered IP Agents.</p>
              </section>

              <section id="scope" class="scroll-mt-24">
                <h2>3. Scope of Coordination Services</h2>
                <p>CCS provides digital intake workflows, documentation checklists, indicative fee estimators, and coordination across Indian statutory portals including the Ministry of Corporate Affairs (MCA V3), GST Portal (GSTN), Income Tax e-filing / TRACES, IP India (CGPDTM), and FoSCoS.</p>
                <p>Government portal processing times, name reservations, examiner queries, and certificate issuances depend strictly on statutory authorities and are not guaranteed by CCS.</p>
              </section>

              <section id="client-duties" class="scroll-mt-24">
                <h2>4. Client Responsibilities &amp; Document Authenticity</h2>
                <p>Clients are solely responsible for ensuring that identity records (PAN, Aadhaar, Passport), registered office proofs (utility bills, property tax receipts, NOCs, lease deeds), and corporate records supplied for filing are authentic, accurate, and legally valid. Neither CCS nor empaneled professionals assume liability for departmental notices, penalties, or rejections arising from misstated, incomplete, or unauthorized client submissions.</p>
              </section>

              <section id="pricing" class="scroll-mt-24">
                <h2>5. Indicative Fee Structure &amp; Government Disbursements</h2>
                <p>Published figures on this platform are indicative coordination fees structured as:</p>
                <p><strong>Total = Coordination Fee + Actual Government Disbursements + Taxes</strong></p>
                <ul>
                  <li><strong>Coordination Fee:</strong> Remuneration for onboarding, checklist preparation, documentation coordination, and workflow support (plus applicable GST).</li>
                  <li><strong>Government Filing Fees:</strong> Statutory fees remitted to the Central Government, MCA V3, GSTN, IP India, or municipal authorities at actuals.</li>
                  <li><strong>State Stamp Duty:</strong> Determined by the applicable State Stamp Act and authorized share capital or instrument schedule at actuals.</li>
                </ul>
                <p>Any revision to statutory fee schedules or stamp duties notified by government authorities applies at actuals.</p>
              </section>

              <section id="resubmissions" class="scroll-mt-24">
                <h2>6. Resubmissions &amp; Examiner Queries</h2>
                <p>Standard government portal resubmissions for curable documentation queries are coordinated as part of the engagement scope. Outright name rejections, client-initiated restructuring changes, or hearing representation involving contested objections require a fresh written fee schedule agreed in advance.</p>
              </section>

              <section id="liability" class="scroll-mt-24">
                <h2>7. Limitation of Liability &amp; Force Majeure</h2>
                <p>To the extent permitted by Indian law, {LEGAL_ENTITY} is not liable for indirect, incidental, or consequential losses resulting from government portal outages (MCA V3, GSTN, TRACES, IP India), statutory rule amendments, or third-party infrastructure disruptions. Aggregate liability for any coordinated mandate is limited to the coordination fee actually received by {LEGAL_ENTITY} for that specific engagement.</p>
              </section>

              <section id="jurisdiction" class="scroll-mt-24">
                <h2>8. Governing Law, Jurisdiction &amp; Contact</h2>
                <p>These terms are governed by the laws of the Republic of India. Disputes arising out of or connected with these terms are subject to the jurisdiction of competent courts in Kerala, India.</p>
{dual_office_card("Institutional Correspondence Desk")}
              </section>"""

    return render_legal_page(
        slug="terms",
        title="Terms & Conditions",
        meta_desc="Terms and Conditions governing CraftEgon LLP (CraftEgon Corporate Services): three-tier custody model, indicative fee structure, non-litigation boundary, and jurisdiction.",
        kicker="STATUTORY USER AGREEMENT",
        heading="Terms & Conditions",
        subtitle="Operational covenants, three-tier professional custody boundaries, and indicative fee disclosures governing engagements coordinated by CraftEgon LLP.",
        meta_pairs=[
            ("Legal Entity", LEGAL_ENTITY),
            ("Effective Edition", "2026 Gazette Edition"),
            ("Governing Law", "Republic of India"),
            ("Primary Contact", EMAIL),
        ],
        toc_items=toc,
        body_html=body,
    )


def generate_privacy():
    toc = [
        ("commitment", "Privacy Commitment & Minimal Data"),
        ("collected", "Information Collected"),
        ("purpose", "Purpose & Lawful Basis"),
        ("sharing", "Sharing & Non-Commercial Covenant"),
        ("security", "Security Safeguards & Local-First Forms"),
        ("grievance", "Grievance & Privacy Contact Desk"),
    ]
    body = f"""              <section id="commitment" class="scroll-mt-24">
                <h2>1. Privacy Commitment &amp; Minimal-Data Principle</h2>
                <p>{LEGAL_ENTITY} ({BRAND}) respects the privacy of clients, directors, partners, and visitors. In alignment with the Information Technology Act, 2000 (including applicable SPDI rules) and the Digital Personal Data Protection Act, 2023 (DPDP Act), we collect only the minimum personal data strictly required to coordinate your requested statutory filing or inquiry.</p>
                <p>Inquiry forms on this website validate locally in your browser tab without background tracking scripts or silent server-side profile storage. You explicitly choose whether to dispatch your brief via WhatsApp or Email.</p>
              </section>

              <section id="collected" class="scroll-mt-24">
                <h2>2. Information Collected During Engagements</h2>
                <p>Depending on the statutory filing coordinated after engagement confirmation, we or the assigned empaneled professional may handle:</p>
                <ul>
                  <li><strong>Contact Data:</strong> Name, phone or WhatsApp number, email address, and business location.</li>
                  <li><strong>Identity &amp; KYC Records:</strong> PAN, Aadhaar, Passport, Voter ID, photographs, and DIN/DPIN where mandated by law for MCA V3, GSTN, or IP India submissions.</li>
                  <li><strong>Entity &amp; Premises Records:</strong> Proposed names, shareholding or partner ratios, MOA/AOA drafts, utility bills, lease agreements, and owner NOCs.</li>
                  <li><strong>Financial &amp; Tax Inputs:</strong> Cancelled cheque, bank statement excerpts, GSTIN, turnover records, and tax filings required strictly for the engagement.</li>
                </ul>
              </section>

              <section id="purpose" class="scroll-mt-24">
                <h2>3. Purpose of Processing &amp; Lawful Basis</h2>
                <p>Personal data is processed exclusively for fulfilling the specific compliance or advisory coordination requested by you, including:</p>
                <ul>
                  <li>Preparing documentation checklists and coordinating MCA V3 forms (SPICe+, FiLLiP, INC-20A, DIR-3 KYC, AOC-4, MGT-7).</li>
                  <li>Coordinating GST registrations (REG-01), returns (GSTR-1, GSTR-3B), Income Tax (ITR, TDS), and IP India filings (TM-A).</li>
                  <li>Issuing invoices, maintaining statutory accounting records, and responding to client inquiries or grievances.</li>
                </ul>
              </section>

              <section id="sharing" class="scroll-mt-24">
                <h2>4. Sharing &amp; Zero Commercial Data Selling</h2>
                <p><strong>Zero Commercial Selling:</strong> {LEGAL_ENTITY} does not sell, rent, or trade personal or corporate KYC data to advertisers, data brokers, or third-party telemarketers.</p>
                <p>Data is shared solely on a need-to-know basis with:</p>
                <ul>
                  <li><strong>Government &amp; Statutory Portals:</strong> MCA V3, GSTN, CBDT / TRACES, IP India, EPFO, ESIC, or FoSCoS strictly for filing execution.</li>
                  <li><strong>Assigned Independent Professionals:</strong> Empaneled Chartered Accountants, Company Secretaries, IP Agents, or enrolled advocates executing your specific mandate.</li>
                </ul>
              </section>

              <section id="security" class="scroll-mt-24">
                <h2>5. Security Safeguards &amp; Responsible Handling</h2>
                <p>This website loads zero third-party advertising trackers and self-hosts all stylesheets, scripts, and font assets under a strict Content Security Policy. Client engagement documents are restricted to role-based access during active mandate handling. Clients are advised never to send banking passwords or unrequested OTPs through general inquiry channels.</p>
              </section>

              <section id="grievance" class="scroll-mt-24">
                <h2>6. Grievance &amp; Privacy Contact Desk</h2>
                <p>Questions, correction requests, or privacy grievances regarding personal data handled by {LEGAL_ENTITY} may be addressed directly to our Grievance &amp; Data Privacy Desk:</p>
{dual_office_card("Grievance & Data Privacy Desk")}
              </section>"""

    return render_legal_page(
        slug="privacy",
        title="Privacy Policy",
        meta_desc="Privacy Policy of CraftEgon LLP detailing minimal-data intake, DPDP Act 2023 alignment, zero commercial data selling, and Grievance Desk contact details.",
        kicker="DATA PRIVACY STANDARD",
        heading="Privacy Policy",
        subtitle="How CraftEgon LLP minimizes, safeguards, and handles personal and corporate records across website inquiries and coordinated statutory filings.",
        meta_pairs=[
            ("Data Fiduciary", LEGAL_ENTITY),
            ("Statutory Basis", "IT Act 2000 & DPDP Act 2023"),
            ("Data Selling", "Strictly Prohibited"),
            ("Privacy Contact", EMAIL),
        ],
        toc_items=toc,
        body_html=body,
    )


def generate_data_policy():
    toc = [
        ("dpdp", "DPDP Act, 2023 Alignment"),
        ("minimization", "Minimal-Data Intake Commitment"),
        ("roles", "Data Fiduciary & Processor Roles"),
        ("consent", "Itemized Notice & Consent"),
        ("retention", "Retention vs. Statutory Override"),
        ("rights", "Data Principal Rights"),
        ("contact", "Data Privacy Contact Desk"),
    ]
    body = f"""              <section id="dpdp" class="scroll-mt-24">
                <h2>1. Digital Personal Data Protection Act, 2023 Alignment</h2>
                <p>This Data Policy outlines how {LEGAL_ENTITY} ({BRAND}) structures personal data governance in alignment with India's <strong>Digital Personal Data Protection Act, 2023 (DPDP Act)</strong> for directors, promoters, partners, employees, and website visitors.</p>
              </section>

              <section id="minimization" class="scroll-mt-24">
                <h2>2. Explicit Minimal-Data Commitment</h2>
                <div class="ccs-frame-elevated rounded-md p-5 my-4">
                  <p class="ccs-mono-tag text-brass mb-2">DATA MINIMIZATION STANDARD</p>
                  <p class="text-sm text-ink-secondary mb-0">CraftEgon collects only the personal data strictly necessary for the stated compliance task. Website intake consoles operate with local-first browser validation, zero ad-tech pixels, and zero cross-site behavioral profiling. KYC documents are requested only after a written scope is confirmed.</p>
                </div>
              </section>

              <section id="roles" class="scroll-mt-24">
                <h2>3. Roles: Data Fiduciary &amp; Data Processor</h2>
                <ul>
                  <li><strong>Data Fiduciary:</strong> {LEGAL_ENTITY} acts as Data Fiduciary when determining the purpose and means of handling inquiry, billing, and account records submitted directly to the platform.</li>
                  <li><strong>Data Processor:</strong> When coordinating documentation workflows on behalf of corporate clients (for example, employee agreement templates or statutory compliance checklists), processing follows documented client instructions.</li>
                </ul>
              </section>

              <section id="consent" class="scroll-mt-24">
                <h2>4. Itemized Notice &amp; Affirmative Consent</h2>
                <p>Before collecting engagement-level personal data, clear notice is provided specifying:</p>
                <ul>
                  <li>The specific data categories required (such as PAN, address proof, or entity records).</li>
                  <li>The exact statutory filing or coordination purpose for each item.</li>
                  <li>How to withdraw consent or exercise statutory rights via {EMAIL}.</li>
                </ul>
              </section>

              <section id="retention" class="scroll-mt-24">
                <h2>5. Retention vs. Statutory Legal Override</h2>
                <p>Under Section 8(7) of the DPDP Act, 2023, personal data is erased when the specified purpose is fulfilled or consent is withdrawn, unless retention is mandated by another law in force.</p>
                <p>Where corporate or tax records are required to be preserved under the <strong>Companies Act, 2013</strong> (books and filings), the <strong>Income Tax Act, 1961</strong> (assessment records), or applicable anti-money-laundering statutes, those specific records must be retained strictly for the mandated statutory period and restricted from secondary use.</p>
              </section>

              <section id="rights" class="scroll-mt-24">
                <h2>6. Data Principal Rights</h2>
                <p>Every Data Principal interacting with {LEGAL_ENTITY} may exercise the following rights under the DPDP Act, 2023:</p>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 my-4">
                  <div class="ccs-frame-elevated rounded-md p-4">
                    <h3 class="text-sm font-bold text-ink-primary mt-0 mb-1">Right to Access</h3>
                    <p class="text-xs text-ink-secondary mb-0">Request a summary of personal data processed and the statutory or professional recipients with whom it was shared.</p>
                  </div>
                  <div class="ccs-frame-elevated rounded-md p-4">
                    <h3 class="text-sm font-bold text-ink-primary mt-0 mb-1">Right to Correction &amp; Erasure</h3>
                    <p class="text-xs text-ink-secondary mb-0">Request correction of inaccurate records or erasure of non-statutorily-mandated personal data.</p>
                  </div>
                  <div class="ccs-frame-elevated rounded-md p-4">
                    <h3 class="text-sm font-bold text-ink-primary mt-0 mb-1">Right to Grievance Redressal</h3>
                    <p class="text-xs text-ink-secondary mb-0">Submit a written privacy concern to our desk for structured review prior to escalating to the Data Protection Board of India.</p>
                  </div>
                  <div class="ccs-frame-elevated rounded-md p-4">
                    <h3 class="text-sm font-bold text-ink-primary mt-0 mb-1">Right to Nominate</h3>
                    <p class="text-xs text-ink-secondary mb-0">Nominate another individual to exercise rights on your behalf in the event of death or incapacity.</p>
                  </div>
                </div>
              </section>

              <section id="contact" class="scroll-mt-24">
                <h2>7. Data Privacy Contact Desk</h2>
                <p>To exercise rights or raise a DPDP Act, 2023 inquiry with {LEGAL_ENTITY}, write directly to our designated contact desk:</p>
{dual_office_card("DPDP Act Compliance & Privacy Desk")}
              </section>"""

    return render_legal_page(
        slug="data-policy",
        title="Data Protection Policy (DPDP Act, 2023)",
        meta_desc="CraftEgon LLP Data Protection Policy aligned with India's Digital Personal Data Protection Act 2023: minimal-data intake, Data Principal rights, and statutory retention rules.",
        kicker="DPDP ACT, 2023 FRAMEWORK",
        heading="Data Protection Policy",
        subtitle="Minimal-data commitments, consent principles, statutory retention boundaries, and Data Principal rights upheld by CraftEgon LLP.",
        meta_pairs=[
            ("Entity", LEGAL_ENTITY),
            ("Statute", "DPDP Act, 2023 (India)"),
            ("Tracking Posture", "Zero Ad-Tech Pixels"),
            ("Contact Desk", EMAIL),
        ],
        toc_items=toc,
        body_html=body,
    )


def generate_about():
    toc = [
        ("overview", "Platform Mission"),
        ("pillars", "Operating Principles"),
        ("positioning", "Regulatory Positioning"),
        ("offices", "Dual-Office Presence & Contact"),
    ]
    body = f"""              <section id="overview" class="scroll-mt-24">
                <h2>1. Structured Statutory Coordination for Indian Businesses</h2>
                <p>{BRAND}, operated by {LEGAL_ENTITY}, is a corporate compliance coordination platform designed to help Indian founders, SMEs, and growing enterprises navigate MCA V3, GSTN, CBDT, IP India, and statutory licensing workflows with clarity.</p>
                <p>We publish structured checklists, dependency maps, and indicative fee breakdowns so decision-makers understand what a filing entails before committing resources.</p>
              </section>

              <section id="pillars" class="scroll-mt-24">
                <h2>2. Operating Principles</h2>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 my-4">
                  <div class="ccs-frame-elevated rounded-md p-5">
                    <p class="ccs-mono-tag text-brass mb-2">PRINCIPLE 01</p>
                    <h3 class="text-base font-bold text-ink-primary mt-0 mb-1">Indicative Fee Clarity</h3>
                    <p class="text-xs text-ink-secondary mb-0">Every published estimate follows one rule: Total = Coordination Fee + Actual Government Disbursements + Taxes. State stamp duties and portal fees are shown separately.</p>
                  </div>
                  <div class="ccs-frame-elevated rounded-md p-5">
                    <p class="ccs-mono-tag text-brass mb-2">PRINCIPLE 02</p>
                    <h3 class="text-base font-bold text-ink-primary mt-0 mb-1">Three-Tier Custody</h3>
                    <p class="text-xs text-ink-secondary mb-0">Administrative coordination, statutory attestations by ICAI / ICSI / IP professionals, and advocate referrals under the Advocates Act, 1961 remain clearly separated.</p>
                  </div>
                  <div class="ccs-frame-elevated rounded-md p-5">
                    <p class="ccs-mono-tag text-brass mb-2">PRINCIPLE 03</p>
                    <h3 class="text-base font-bold text-ink-primary mt-0 mb-1">Minimal-Data Privacy</h3>
                    <p class="text-xs text-ink-secondary mb-0">Strict CSP, self-hosted typography, zero ad-tech scripts, and local-first inquiry validation aligned with DPDP Act, 2023 principles.</p>
                  </div>
                  <div class="ccs-frame-elevated rounded-md p-5">
                    <p class="ccs-mono-tag text-brass mb-2">PRINCIPLE 04</p>
                    <h3 class="text-base font-bold text-ink-primary mt-0 mb-1">Readable Statutory Manuals</h3>
                    <p class="text-xs text-ink-secondary mb-0">Every practice hub and Knowledge Hub guide documents eligibility, filing steps, document lists, and standard compliance windows without marketing hype.</p>
                  </div>
                </div>
              </section>

              <section id="positioning" class="scroll-mt-24">
                <h2>3. Institutional Regulatory Positioning</h2>
                <p>{LEGAL_ENTITY} ({BRAND}) is a corporate compliance coordination platform. It is not a law firm and not a CA/CS practice. Statutory audits, certifications, DSC-signed MCA V3 filings, tax audits, and IP filings are executed by independent empaneled Chartered Accountants (ICAI), Company Secretaries (ICSI), and registered IP Agents.</p>
                <p>Court litigation, tribunal appearances (NCLT, High Court), and formal legal representation are referred solely to independent enrolled advocates under the Advocates Act, 1961 (INR 0 referral fee).</p>
              </section>

              <section id="offices" class="scroll-mt-24">
                <h2>4. Dual-Office Presence &amp; Direct Desk</h2>
                <p>Our coordination desk operates across two Kerala offices, supporting businesses across Indian states and union territories:</p>
{dual_office_card("Dual-Office Coordination Desk")}
              </section>"""

    about_footer = f"""            <div class="flex flex-wrap gap-3 mt-6 pt-6 border-t border-hairline">
              <a href="/contact.html" class="ccs-btn-primary text-xs">Open Contact Desk</a>
              <a href="{WA_URL}" target="_blank" rel="noopener noreferrer" data-contextual-wa class="ccs-btn-ghost text-xs">WhatsApp Desk</a>
            </div>"""

    return render_legal_page(
        slug="about",
        title="About CraftEgon Corporate Services (CCS)",
        meta_desc="About CraftEgon LLP (CraftEgon Corporate Services (CCS)): dual Kerala offices at Markaz Knowledge City Kozhikode and Technopark Phase 1 Thiruvananthapuram, three-tier custody model, and transparent coordination.",
        kicker="INSTITUTIONAL PROFILE",
        heading="About CraftEgon Corporate Services (CCS)",
        subtitle="CraftEgon LLP coordinates Indian corporate setup, GST, MCA V3 governance, direct tax, IP filings, and DPDP readiness through a transparent three-tier delivery framework.",
        meta_pairs=[
            ("Legal Entity", LEGAL_ENTITY),
            ("HQ Office", "Kozhikode, Kerala 673580"),
            ("Tech Office", "Thiruvananthapuram, Kerala 695581"),
            ("Direct Desk", PHONE_DISPLAY),
        ],
        toc_items=toc,
        body_html=body,
        article_footer_html=about_footer,
        after_main_section=render_guilloche_trust_strip(),
    )


def write_pair(slug, content):
    root_path = f"{slug}.html"
    dir_path = os.path.join(slug, "index.html")
    os.makedirs(slug, exist_ok=True)
    with open(root_path, "w", encoding="utf-8") as f:
        f.write(content)
    with open(dir_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated: {root_path} and {dir_path}")


def main():
    print("Compiling Sovereign Telemetry (v3) Legal & Institutional Pages (Gazette polarity)...")
    write_pair("terms", generate_terms())
    write_pair("privacy", generate_privacy())
    write_pair("data-policy", generate_data_policy())
    write_pair("about", generate_about())
    print("Done: 4 root pages + 4 directory mirrors (8 total HTML files).")


if __name__ == "__main__":
    main()
