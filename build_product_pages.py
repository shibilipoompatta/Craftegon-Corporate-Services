# -*- coding: utf-8 -*-
"""
Builds the 12 Phase 1 deep product pages (phase == 1 in data/services.json)
using the Sovereign Telemetry (v3) design system and shared_chrome.py.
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
    "brand-protection": "CGPDTM / Trade Marks Registry (IP India)",
    "workforce-digital": "Statutory Contract / DPBI / Labour Authority",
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


def json_ld_script(payload):
    raw = json.dumps(payload, ensure_ascii=True, indent=2).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{raw}\n  </script>\n'


# Structured statutory details (plain text paragraphs + bullet tuples -> escaped safely at render time)
PRODUCT_DETAILS = {
    "private-limited-company-incorporation": {
        "statutory_badge_note": "DSC-signed incorporation certifications (SPICe+ INC-32, e-MOA, e-AOA) are executed by empaneled CA/CS/CMA professionals (Tier-02).",
        "paragraphs": [
            "Under Section 7 of the Companies Act, 2013 and Rule 12 of the Companies (Incorporation) Rules, 2014, incorporation of a Private Limited Company is processed electronically through the Ministry of Corporate Affairs (MCA) V3 portal via the integrated web form SPICe+ (INC-32).",
        ],
        "points": [
            ("Part A (RUN)", "Reservation of company name through the Reserve Unique Name web service."),
            ("Part B (SPICe+)", "Unified statutory application covering incorporation, DIN allotment, mandatory e-MOA (INC-33), and e-AOA (INC-34)."),
            ("AGILE-PRO-S (INC-35)", "Simultaneous application integration for GSTIN, EPFO, ESIC, applicable Professional Tax, bank account setup, and Shops & Establishment registration."),
            ("PAN & TAN", "Automated allocation through NSDL/CBDT integration embedded with the Certificate of Incorporation (COI)."),
        ],
        "deadlines_table": [
            ("Within 30 Days", "First Board Meeting of Directors", "Section 173(1)", "Mandatory minutes maintenance"),
            ("Within 30 Days", "Appointment of First Statutory Auditor", "Form ADT-1 (Section 139)", "Additional statutory filing fees on delay"),
            ("Within 180 Days", "Declaration of Commencement of Business", "Form INC-20A (Section 10A)", "Borrowing restrictions and strike-off risk"),
            ("Annual (30 days from AGM)", "Filing Financial Statements", "Form AOC-4 (Section 137)", "INR 100 per day continuing statutory fee"),
            ("Annual (60 days from AGM)", "Filing Annual Return", "Form MGT-7A (Section 92)", "INR 100 per day continuing statutory fee"),
        ],
    },
    "llp-registration": {
        "statutory_badge_note": "FiLLiP attestations and Form 3 LLP Agreement filings are executed through empaneled CA/CS professionals (Tier-02).",
        "paragraphs": [
            "Limited Liability Partnerships in India are governed by the Limited Liability Partnership Act, 2008 as amended by the LLP (Amendment) Act, 2021, which decriminalized minor procedural defaults.",
            "Incorporation is executed via the FiLLiP (Form for Incorporation of Limited Liability Partnership) web form on the MCA V3 portal.",
        ],
        "points": [
            ("Name Reservation", "RUN-LLP service allowing two proposed name choices aligned with permitted business activities."),
            ("DPIN / DIN Allocation", "Up to two Designated Partners can obtain DPIN directly within FiLLiP without a prior standalone filing."),
            ("LLP Agreement (Form 3)", "Governed by Section 23 of the LLP Act; drafted, stamped per applicable state stamp law, and filed within 30 days of incorporation."),
            ("Permanent Identification", "Issuance of LLPIN, PAN, and TAN upon incorporation approval."),
        ],
        "deadlines_table": [
            ("Within 30 Days", "Filing of LLP Agreement with ROC", "Form 3 (Section 23)", "INR 100 per day additional fee"),
            ("By May 30 Annually", "Annual Return of LLP", "Form 11 (Section 35)", "INR 100 per day additional fee"),
            ("By October 30 Annually", "Statement of Account & Solvency", "Form 8 (Section 34)", "Audit applies if turnover > INR 40L or capital > INR 25L"),
        ],
    },
    "gst-registration": {
        "statutory_badge_note": "GST appellate proceedings before the Appellate Tribunal or High Court are handled exclusively by independent licensed advocates (Tier-03).",
        "paragraphs": [
            "Goods and Services Tax registration is regulated under Chapter VI (Sections 22 to 30) of the Central Goods and Services Tax (CGST) Act, 2017 read with Chapter III of the CGST Rules, 2017.",
        ],
        "points": [
            ("Threshold Limits (Section 22)", "INR 40 Lakhs for exclusive supply of goods (INR 20 Lakhs in Special Category States) and INR 20 Lakhs for services (INR 10 Lakhs in Special Category States)."),
            ("Compulsory Registration (Section 24)", "Applies regardless of turnover for inter-state taxable supplies, casual taxable persons, reverse charge cases, non-resident taxable persons, and notified e-commerce suppliers/operators."),
            ("Aadhaar Authentication", "Mandated under Rule 8 for promoters/partners. Non-authentication or risk flags can trigger biometric or physical premise verification under Rule 9."),
            ("Form GST REG-01", "Part A (TRN generation) and Part B (business premises, bank account, HSN/SAC, and authorized signatory submission)."),
        ],
        "deadlines_table": [
            ("Within 30 Days of Liability", "Application for GST Registration", "Form GST REG-01", "Loss of ITC eligibility; Section 122 penalty exposure"),
            ("Monthly by 11th", "Outward Supplies Statement", "Form GSTR-1", "Late fee per day (lower for Nil returns)"),
            ("Monthly by 20th", "Summary Return & Tax Settlement", "Form GSTR-3B", "Statutory interest on delayed net cash tax"),
        ],
    },
    "monthly-quarterly-gst-return-filing": {
        "statutory_badge_note": "Reconciliation statements (Form GSTR-9C) and statutory certifications are handled independently by qualified Chartered Accountants (Tier-02).",
        "paragraphs": [
            "Recurring indirect tax compliance is governed by Sections 37, 38, and 39 of the CGST Act, 2017 and applicable Central Tax notification rules.",
        ],
        "points": [
            ("Form GSTR-1 (Section 37)", "Invoice-wise reporting of B2B outward supplies, exports, debit/credit notes, and HSN summary tables."),
            ("GSTR-2B Reconciliation", "Static monthly auto-drafted ITC statement reflecting eligible and ineligible credits under Rule 36(4)."),
            ("Form GSTR-3B (Section 39)", "Summary declaration of outward liability, eligible ITC, reverse charge obligations, and cash ledger settlement via PMT-06 challans."),
            ("QRMP Scheme", "Quarterly Return Monthly Payment option for eligible taxpayers with aggregate annual turnover up to INR 5 Crore."),
        ],
        "deadlines_table": [
            ("11th of every month", "GSTR-1 Monthly Outward Supply", "Section 37 / Rule 59", "E-Way Bill restrictions after consecutive defaults"),
            ("20th of every month", "GSTR-3B Monthly Return & Payment", "Section 39 / Rule 61", "Late fee per day plus statutory interest on cash tax"),
            ("December 31 Annually", "Annual Return Filing", "Form GSTR-9 (Section 44)", "Late fee subject to turnover-based statutory cap"),
        ],
    },
    "annual-mca-roc-filings": {
        "statutory_badge_note": "Statutory audit reports underlying Form AOC-4 are issued independently by qualified Chartered Accountants (Tier-02).",
        "paragraphs": [
            "Every company registered under the Companies Act, 2013 must maintain statutory registers, convene an Annual General Meeting (AGM), and file audited financial statements and annual returns with the Registrar of Companies (ROC).",
        ],
        "points": [
            ("Form AOC-4 (Section 137)", "Audited financial statements, balance sheet, profit and loss account, auditor report, and board report filed within 30 days of AGM."),
            ("Form MGT-7 / MGT-7A (Section 92)", "Annual return covering shareholding structure, directorship changes, indebtedness, and meeting disclosures within 60 days of AGM."),
            ("DIR-3 KYC (Rule 12A)", "Annual director credential verification due by September 30 via web form or e-Form with OTP/DSC."),
            ("Secretarial Standards", "Alignment with SS-1 (Board Meetings) and SS-2 (General Meetings) notified by ICSI."),
        ],
        "deadlines_table": [
            ("By September 30", "Annual General Meeting (AGM)", "Section 96(1)", "Required within 6 months of FY close"),
            ("By September 30", "Director DIR-3 KYC Filing", "Rule 12A", "DIN deactivation; INR 5,000 reactivation fee"),
            ("Within 30 Days of AGM", "Filing Financial Statements (AOC-4)", "Section 137", "INR 100 per day additional filing fee"),
            ("Within 60 Days of AGM", "Filing Annual Return (MGT-7/7A)", "Section 92", "INR 100 per day additional filing fee"),
        ],
    },
    "director-kyc-appointment-resignation": {
        "statutory_badge_note": "MCA V3 DIR-series filings requiring professional certification are executed by empaneled CA/CS professionals (Tier-02).",
        "paragraphs": [
            "Board composition, director onboarding, annual credential maintenance, and resignations are governed under Chapter XI (Sections 149 to 172) of the Companies Act, 2013 and the Companies (Appointment and Qualification of Directors) Rules, 2014.",
        ],
        "points": [
            ("DIR-3 KYC Web / e-Form", "Rule 12A annual verification of contact details and DSC. Non-filing marks DIN as deactivated."),
            ("Director Appointment (DIR-12)", "Consent in DIR-2, non-disqualification declaration in DIR-8, MBP-1 interest disclosure, and ROC filing within 30 days."),
            ("Director Resignation (DIR-11 & DIR-12)", "Individual notice by the resigning director in DIR-11 and company filing with board resolution in DIR-12."),
            ("Board Quorum", "Maintain minimum 2 directors for a Private Limited Company and 3 for a Public Limited Company."),
        ],
        "deadlines_table": [
            ("September 30 Annually", "Annual DIR-3 KYC Filing", "Rule 12A", "DIN deactivation; INR 5,000 reactivation fee"),
            ("Within 30 Days of Event", "Intimation of Appointment / Resignation", "Form DIR-12 (Section 152/168)", "Additional MCA late filing slab fees"),
            ("Within 30 Days of Resignation", "Director Individual Resignation Notice", "Form DIR-11 (Section 168)", "Individual statutory intimation record"),
        ],
    },
    "corporate-income-tax-return-filing": {
        "statutory_badge_note": "Tax Audits under Section 44AB and Transfer Pricing reports are issued exclusively by qualified, independent Chartered Accountants (Tier-02).",
        "paragraphs": [
            "Corporate income tax computation and annual return filing are governed by the Income Tax Act, 1961 and applicable Finance Acts.",
        ],
        "points": [
            ("Form ITR-6", "Electronic filing applicable to registered companies in India, digitally verified using a Class 3 DSC of the authorized signatory."),
            ("Section 115BAA Regime", "Optional concessional corporate base tax rate of 22% (effective 25.17% with surcharge and cess) subject to prescribed statutory conditions."),
            ("Minimum Alternate Tax (MAT)", "Section 115JB applies to eligible companies outside concessional regimes where normal tax falls below 15% of book profits."),
            ("Advance Tax (Sections 208-211)", "Four quarterly installments (June 15, September 15, December 15, March 15) to avoid statutory interest under Sections 234B and 234C."),
        ],
        "deadlines_table": [
            ("October 31 of AY", "ITR-6 Filing for Audited Companies", "Section 139(1)", "Interest under Section 234A and fee under 234F"),
            ("Quarterly (15th Jun/Sep/Dec/Mar)", "Advance Tax Installments (15%, 45%, 75%, 100%)", "Section 211", "Interest under Sections 234B and 234C"),
            ("December 31 of AY", "Belated or Revised Return Cutoff", "Section 139(4) & 139(5)", "Revisions unavailable past statutory deadline"),
        ],
    },
    "tds-registration-quarterly-returns": {
        "statutory_badge_note": "TDS reconciliation reviews and statutory advisory sign-offs are coordinated with empaneled Chartered Accountants (Tier-02).",
        "paragraphs": [
            "Withholding tax obligations are regulated under Chapter XVII-B (Sections 192 to 206CCA) of the Income Tax Act, 1961 and Rule 31A of the Income Tax Rules, 1962.",
        ],
        "points": [
            ("TAN Allotment (Form 49B)", "Mandatory 10-digit alphanumeric Tax Deduction and Collection Account Number for deducting and remitting TDS."),
            ("Common Deduction Sections", "Section 192 (Salaries), 194C (Contractors), 194J (Professional / Technical Fees), 194I (Rent), and 194Q (Purchase of Goods)."),
            ("Quarterly Statements", "Form 24Q (salaries), Form 26Q (non-salary domestic payments), and Form 27Q (non-resident payments)."),
            ("TRACES Certificates", "System-generated Form 16 (annual salary) and Form 16A (quarterly non-salary) issued to deductees."),
        ],
        "deadlines_table": [
            ("7th of following month", "Monthly TDS Deposit (ITNS 281)", "Section 200(1)", "Statutory interest at 1.5% per month on late deposit"),
            ("July 31, Oct 31, Jan 31, May 31", "Quarterly TDS Returns (24Q/26Q)", "Rule 31A", "Late fee of INR 200 per day under Section 234E"),
            ("Within 15 days of filing", "Issuance of Form 16A Certificates", "Section 203", "Penalty exposure under Section 272A(2)(g)"),
        ],
    },
    "trademark-registration-filing": {
        "statutory_badge_note": "Trademark opposition proceedings and court appeals are represented exclusively by independent licensed trademark advocates (Tier-03).",
        "paragraphs": [
            "Brand registration and exclusive statutory mark rights in India are governed by the Trade Marks Act, 1999 and the Trade Marks Rules, 2017 administered by CGPDTM (IP India).",
        ],
        "points": [
            ("Prior Art Conflict Search", "Clearance review on the public IP India register across applicable Nice Classification classes (1 to 45)."),
            ("Form TM-A Filing", "Electronic filing containing applicant identity, mark representation, goods/services specification, and user affidavit where prior use is claimed."),
            ("Statutory Govt Fee Concession", "50% lower official government filing fee applies to eligible MSME (Udyam) and DPIIT-recognized startup applicants."),
            ("Examination & Publication", "Review under Sections 9 (absolute grounds) and 11 (relative grounds), followed by a 4-month Journal opposition window."),
        ],
        "deadlines_table": [
            ("Post-Filing", "Allocation of TM Application Number", "Form TM-A", "Allows use of the TM symbol for pending mark"),
            ("Within 30 Days of Notice", "Response to Examination Report (if objected)", "Sections 9 & 11", "Application risks abandonment if unanswered"),
            ("Every 10 Years", "Renewal of Registered Trademark", "Form TM-R (Section 25)", "Removal from register if renewal lapses"),
        ],
    },
    "trademark-examination-reply-objection": {
        "statutory_badge_note": "Formal oral show-cause hearings before the Registrar of Trade Marks are argued by qualified independent trademark advocates (Tier-03).",
        "paragraphs": [
            "When an application is flagged by the Trade Marks Registry, an Examination Report is issued citing statutory objections under the Trade Marks Act, 1999.",
        ],
        "points": [
            ("Section 9 (Absolute Grounds)", "Objections based on distinctiveness, descriptive character, or generic terms. Addressed using evidence of acquired distinctiveness and commercial use."),
            ("Section 11 (Relative Grounds)", "Objections citing phonetic, visual, or conceptual similarity with earlier marks. Addressed by distinguishing goods/services, trade channels, and visual elements."),
            ("Written Reply Submission", "Structured written response accompanied by turnover documentation, invoices, usage evidence, and relevant legal citations."),
            ("Show Cause Hearing", "Attended if the Registrar schedules verbal clarification before deciding acceptance or refusal."),
        ],
        "deadlines_table": [
            ("Within 30 Days of Dispatch", "Filing Formal Written Reply", "Rule 33", "Application marked Abandoned if deadline lapses"),
            ("Prior to Hearing Date", "Hearing Attendance / Adjournment Request", "Form TM-M", "Ex-parte refusal order possible if absent"),
        ],
    },
    "employment-agreements-ndas-noncompete": {
        "statutory_badge_note": "Labour tribunal appearances and formal employment litigation are handled exclusively by independent licensed advocates (Tier-03).",
        "paragraphs": [
            "Employment documentation in India operates across the Indian Contract Act, 1872, the Specific Relief Act, 1963, the Information Technology Act, 2000, and applicable state Shops & Commercial Establishments Acts.",
        ],
        "points": [
            ("Section 27 Contract Act", "Agreements in restraint of trade are generally void in India. Post-employment non-compete clauses face strict enforceability limits; protection relies on confidentiality, IP assignment, and tailored non-solicitation."),
            ("IP Assignment (PIIA)", "Clear assignment to the corporate entity of source code, designs, inventions, and works created during employment."),
            ("Confidentiality & Trade Secrets", "Defined scope of proprietary records, client lists, and technical assets with continuing non-disclosure duties."),
            ("DPDP Act Alignment", "Employee privacy notice and lawful data handling provisions mapped to DPDP Act, 2023 requirements."),
        ],
        "deadlines_table": [
            ("Prior to Onboarding", "Execution of Employment Agreement & PIIA", "Section 10 Contract Act", "IP ownership and confidentiality gaps"),
            ("At Exit / Separation", "Exit Affirmation & Asset Return Record", "Contractual Covenant", "Preserves ongoing confidentiality obligations"),
        ],
    },
    "dpdp-act-data-privacy-readiness": {
        "statutory_badge_note": "Formal representation before the Data Protection Board of India (DPBI) and High Courts is handled exclusively by independent licensed advocates (Tier-03).",
        "paragraphs": [
            "The Digital Personal Data Protection Act, 2023 (DPDP Act) establishes the statutory framework for processing digital personal data in India, applying to Data Fiduciaries and Significant Data Fiduciaries (SDF).",
        ],
        "points": [
            ("Notice & Consent (Section 6)", "Itemized, plain-language notices supporting English and languages specified in the Eighth Schedule where applicable."),
            ("Data Principal Rights (Sections 11-14)", "Documented workflows for access, correction, erasure, grievance redressal, and nomination."),
            ("Security Safeguards (Section 8)", "Technical and organizational controls aimed at preventing personal data breaches; statutory penalty ceiling up to INR 250 Crore."),
            ("Breach Notification", "Documented escalation procedures for notifying the DPBI and affected Data Principals per notified rules."),
        ],
        "deadlines_table": [
            ("Continuous", "Consent Logs & Purpose Limitation", "Section 6 DPDP Act", "Risk of unlawful processing findings"),
            ("Upon Detection (per Rules)", "Breach Notification Workflow", "Section 8(6)", "Penalties up to INR 250 Crore in schedule"),
            ("Per Prescribed SLA", "Data Principal Request Resolution", "Section 12", "Grievance escalation to DPBI"),
        ],
    },
}


def render_product_page(service):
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

    base_fee = extract_base_fee(service)
    calc_fee = base_fee if base_fee is not None else 7999
    main_price_attr = f' data-service-price="{base_fee}"' if base_fee is not None else ""
    is_govt_var = bool((service.get("pricing") or {}).get("is_govt_fee_variable"))

    details = PRODUCT_DETAILS.get(sid, {})
    statutory_badge_note = details.get("statutory_badge_note", "")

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
        "provider": {
            "@type": "Organization",
            "name": BRAND,
            "url": f"{BASE_URL}/",
        },
        "areaServed": {"@type": "Country", "name": "India"},
        "serviceType": cat_label,
        "url": canonical,
    }
    extra_meta = json_ld_script(breadcrumb_schema) + json_ld_script(service_schema)

    head_html = render_head(
        title=f"{title} | CraftEgon Corporate Services",
        description=short_desc,
        canonical_url=canonical,
        polarity="deck",
        extra_meta=extra_meta,
    )
    header_html = render_header(active=cat)
    constellation_html = render_constellation_block(
        focus=focus,
        section_num="06",
        title=f"{cat_label} Dependency Constellation",
    )
    sid = service.get("id", "")
    stamp_eligible = sid in (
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
        base_fee=calc_fee,
        title=f"{title}: Indicative Fee Estimate",
        section_num="07",
        stamp_duty=stamp_eligible,
        service_id=sid,
        service_title=title,
        scope=cat,
    )
    trust_html = render_guilloche_trust_strip()
    footer_html = render_footer(include_constellation=True, include_calculator=True)

    wa_raw = service.get("whatsapp_message_template") or f"Hi CraftEgon Desk, I need assistance with {title}."
    wa_href = f"{WA_URL}?text={quote(scrub_plain(wa_raw), safe='')}"

    state_options = "\n                    ".join(
        f'<option value="{escape(st)}">{escape(st)}</option>' for st in STATES
    )

    fee_badge = (
        f'<span class="ccs-mono-tag ccs-badge-brass">Indicative Fee: INR {base_fee:,}</span>'
        if base_fee is not None
        else '<span class="ccs-mono-tag ccs-badge-brass">Quote on Brief</span>'
    )

    notice_html = ""
    if statutory_badge_note:
        notice_html = f"""            <div class="mt-6 rounded-md bg-brass-soft border border-hairline p-4">
              <p class="ccs-mono-tag text-brass mb-1">STATUTORY CUSTODY NOTICE</p>
              <p class="text-sm text-ink-secondary leading-relaxed">{sanitize_text(statutory_badge_note)}</p>
            </div>"""

    # Section 01: Statutory Framework prose
    prose_parts = [f"<p>{sanitize_text(p)}</p>" for p in details.get("paragraphs", [short_desc])]
    points = details.get("points", [])
    if points:
        li_items = "\n".join(
            f"<li><strong>{sanitize_text(k)}:</strong> {sanitize_text(v)}</li>"
            for k, v in points
        )
        prose_parts.append(f"<ul>\n{li_items}\n</ul>")
    framework_prose_html = "\n              ".join(prose_parts)

    # Section 02: Eligibility
    eligibility_html = "\n".join(
        f"""          <li class="ccs-frame rounded-md p-4 flex items-start gap-3">
            <span class="ccs-mono-tag text-live-ink shrink-0 mt-0.5" aria-hidden="true">[+]</span>
            <span class="text-sm text-ink-secondary leading-relaxed">{sanitize_text(item)}</span>
          </li>"""
        for item in service.get("eligibility", [])
    )

    # Section 03: Documents Required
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

    # Section 04: Execution Steps
    steps = service.get("execution_steps") or []
    steps_html = "\n".join(
        f"""          <li class="ccs-frame rounded-md p-5 flex flex-col gap-3">
            <span class="ccs-mono-tag ccs-badge-ice self-start">STEP {int(st.get('step', idx + 1)):02d}</span>
            <h3 class="text-sm font-bold text-ink-primary leading-snug">{sanitize_text(st.get('title', ''))}</h3>
            <p class="text-xs text-ink-muted mt-auto">Tracked through digital submission and official portal acknowledgement.</p>
          </li>"""
        for idx, st in enumerate(steps)
    )

    # Section 05: Deadlines table
    deadlines_data = details.get("deadlines_table")
    if not deadlines_data:
        deadlines_data = [
            (d.get("timeline", ""), d.get("action", ""), framework, "Per statutory provisions")
            for d in service.get("post_registration_deadlines", [])
        ]
    deadlines_rows = "\n".join(
        f"""              <tr class="border-b border-hairline last:border-b-0">
                <td class="py-3.5 px-4 font-mono text-xs text-ink-primary whitespace-nowrap">{sanitize_text(row[0])}</td>
                <td class="py-3.5 px-4 text-sm text-ink-secondary">{sanitize_text(row[1])}</td>
                <td class="py-3.5 px-4 font-mono text-xs text-ice whitespace-nowrap">{sanitize_text(row[2])}</td>
                <td class="py-3.5 px-4 text-xs text-ink-muted">{sanitize_text(row[3])}</td>
              </tr>"""
        for row in deadlines_data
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
              <span class="ccs-mono-tag ccs-badge-ice">Tier 2 | Coordination</span>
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

{notice_html}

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

            <form data-ccs-form="product_dispatch" data-service="{sanitize_text(title)}" data-tier="2" class="space-y-4" novalidate>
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
          <h2 id="eligibility-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Eligibility Criteria &amp; Structural Minimums</h2>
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
            <span class="ccs-mono-tag text-brass">EXECUTION TOPOLOGY</span>
          </div>
          <h2 id="workflow-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Statutory Execution Workflow</h2>
        </div>

        <ol class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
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
          <h2 id="schedule-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Post-Registration Compliance Schedule</h2>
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

    <section id="inquiry" aria-labelledby="inquiry-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container max-w-3xl">
        <div class="ccs-frame rounded-md p-6 sm:p-8">
          <div class="mb-6">
            <div class="flex items-center gap-3">
              <span class="ccs-section-num">08</span>
              <span class="ccs-mono-tag text-brass">DIRECT DISPATCH CONSOLE</span>
            </div>
            <h2 id="inquiry-heading" class="text-2xl font-bold text-ink-primary mt-1">Initiate {sanitize_text(title)}</h2>
            <p class="text-sm text-ink-secondary mt-2">Share basic parameters to generate a pre-formatted brief for the CraftEgon compliance desk.</p>
          </div>

          <form data-ccs-form="product_dispatch" data-service="{sanitize_text(title)}" data-tier="2" class="space-y-4" novalidate>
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
        data = json.load(f)

    phase_1_services = [s for s in data["services"] if s.get("phase") == 1]
    print(f"Found {len(phase_1_services)} Phase 1 services to generate.")

    for s in phase_1_services:
        cat = s["category"]
        sid = s["id"]
        target_dir = os.path.join(cat, sid)
        os.makedirs(target_dir, exist_ok=True)
        target_file = os.path.join(target_dir, "index.html")

        html_content = render_product_page(s)
        with open(target_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Generated: {target_file}")

    print(f"TOTAL PRODUCT PAGES: {len(phase_1_services)}")


if __name__ == "__main__":
    main()
