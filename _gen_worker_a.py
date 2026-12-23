"""Temporary generator for Worker A pages: index.html, experts.html, contact.html."""
import json
from pathlib import Path
import shared_chrome as sc

ROOT = Path(__file__).resolve().parent


def write_utf8(rel_path: str, content: str) -> None:
    target = ROOT / rel_path
    target.write_text(content, encoding="utf-8", newline="\n")
    print(f"WROTE {rel_path} ({len(content.encode('utf-8'))} bytes)")


def build_index() -> str:
    org_ld = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "CraftEgon Corporate Services",
        "legalName": sc.LEGAL_ENTITY,
        "url": "https://corporateservices.craftegon.com",
        "logo": "https://corporateservices.craftegon.com/assets/images/logo.svg",
        "telephone": "+91 86069 18247",
        "email": sc.EMAIL,
        "address": [
            {
                "@type": "PostalAddress",
                "streetAddress": "Markaz Knowledge City HQ",
                "addressLocality": "Kozhikode",
                "addressRegion": "Kerala",
                "postalCode": "673580",
                "addressCountry": "IN",
            },
            {
                "@type": "PostalAddress",
                "streetAddress": "Technopark Phase 1",
                "addressLocality": "Thiruvananthapuram",
                "addressRegion": "Kerala",
                "postalCode": "695581",
                "addressCountry": "IN",
            },
        ],
    }
    extra_meta = (
        '  <meta property="og:type" content="website">\n'
        '  <meta property="og:title" content="CraftEgon Corporate Services | Indian Corporate Setup & Statutory Compliance">\n'
        '  <meta property="og:description" content="Coordinated filings across MCA V3, GSTN, CBDT, and IP India with transparent indicative fees and three-tier statutory custody.">\n'
        '  <meta property="og:url" content="https://corporateservices.craftegon.com/">\n'
        '  <script type="application/ld+json">\n'
        f"  {json.dumps(org_ld, indent=2)}\n"
        "  </script>\n"
    )

    domains = [
        (
            "DOM-01",
            "Business Setup",
            "/business-setup/",
            "SPICe+, FiLLiP, INC-20A",
            "Private Limited, LLP, and OPC entity formation coordinated across MCA V3, DIN/DSC issuance, and state stamp desks.",
        ),
        (
            "DOM-02",
            "GST Advisory",
            "/gst-advisory/",
            "GST REG-01, GSTR-1/3B",
            "New GSTIN registration, HSN/SAC mapping, monthly and quarterly return cycles, and ITC reconciliation workflows.",
        ),
        (
            "DOM-03",
            "Corporate Governance",
            "/corporate-governance/",
            "AOC-4, MGT-7, DIR-3 KYC",
            "Annual ROC filings, director KYC and appointment records, board resolution drafting support, and statutory registers.",
        ),
        (
            "DOM-04",
            "Direct Tax & TDS",
            "/direct-tax/",
            "ITR-6, 24Q, 26Q",
            "Corporate income tax filing coordination, TAN registration, and quarterly TDS return schedules with empaneled CA review.",
        ),
        (
            "DOM-05",
            "Brand Protection & IP",
            "/brand-protection/",
            "TM-A, IP INDIA",
            "Trademark class searches, TM-A filing coordination, and examination objection response preparation via registered IP agents.",
        ),
        (
            "DOM-06",
            "Workforce & Digital",
            "/workforce-digital/",
            "DPDP 2023, NDA",
            "DPDP Act 2023 readiness baselines, employment agreement templates, confidentiality clauses, and operational policy packs.",
        ),
    ]
    domain_cards = "\n".join(
        f"""        <a href="{href}" class="ccs-frame rounded-md p-6 flex flex-col justify-between hover:border-ice transition-colors min-h-[44px]">
          <div>
            <div class="flex items-center justify-between gap-2 mb-3">
              <span class="ccs-mono-tag text-brass">{code}</span>
              <span class="ccs-mono-tag ccs-badge-ice">{tags}</span>
            </div>
            <h3 class="text-lg font-bold text-ink-primary">{name}</h3>
            <p class="text-sm text-ink-secondary mt-2 leading-relaxed">{desc}</p>
          </div>
          <p class="ccs-mono-tag text-ice mt-4">Open Hub -&gt;</p>
        </a>"""
        for code, name, href, tags, desc in domains
    )

    faqs = [
        (
            "faq-idx-1",
            "How are published compliance fees structured?",
            "All published amounts are indicative coordination fees. Total payable always follows the transparent formula: Total = Coordination Fee + Actual Government Disbursements + Taxes (GST at applicable rate). Exact state stamp duty and portal charges are shared in writing before filing execution.",
        ),
        (
            "faq-idx-2",
            "Is CraftEgon Corporate Services a law firm or CA/CS practice?",
            "No. CraftEgon Corporate Services is a coordination platform operated by CraftEgon LLP. Administrative onboarding is handled by our Direct Ops Desk (Tier 01), statutory attestations and DSC filings are executed by independent empaneled CA/CS/IP Agents (Tier 02), and litigation or court representation is referred solely to enrolled advocates under the Advocates Act, 1961 (Tier 03) with INR 0 referral fee.",
        ),
        (
            "faq-idx-3",
            "Does the Direct Dispatch Console upload or store my documents?",
            "No. Form validation runs locally in your browser and generates a clean WhatsApp, email, or copyable brief with zero cloud storage on submit. Please do not submit Aadhaar copies, PAN scans, bank statements, DSC tokens, or legal pleadings through public web forms.",
        ),
        (
            "faq-idx-4",
            "How does the Entity Blueprint Selector work?",
            "Choosing an entity type, state, and authorized capital updates the page URL parameters and syncs the Stamp Duty Telemetry calculator, the Compliance Dependency Constellation highlight, and the Direct Dispatch Console hidden scope fields. Use Copy Deep Link to share that exact configuration.",
        ),
        (
            "faq-idx-5",
            "What determines state stamp duty during incorporation?",
            "State stamp duty on MOA, AOA, and SPICe+ disbursements depends on the state where your registered office is located and your authorized share capital slab under the applicable state stamp schedule.",
        ),
        (
            "faq-idx-6",
            "When should I request a Tier-03 enrolled advocate referral?",
            "Whenever a matter involves NCLT, High Court, civil or commercial litigation, contested trademark hearings requiring formal legal representation, or statutory notices requiring an enrolled advocate under the Advocates Act, 1961. CraftEgon charges INR 0 for advocate referrals.",
        ),
    ]
    faq_items = "\n".join(
        f"""        <div class="ccs-frame rounded-md overflow-hidden">
          <h3 class="m-0">
            <button type="button" data-faq-target="{fid}" aria-expanded="false" aria-controls="{fid}" class="w-full px-5 py-4 min-h-[56px] flex items-center justify-between gap-4 text-left text-sm sm:text-base font-semibold text-ink-primary hover:bg-elevated transition-colors">
              <span>{q}</span>
              <span data-faq-icon class="ccs-mono-tag text-ice text-lg shrink-0" aria-hidden="true">+</span>
            </button>
          </h3>
          <div id="{fid}" class="ccs-faq-panel px-5 pb-5 pt-1 text-sm text-ink-secondary leading-relaxed border-t border-hairline" hidden>
            <p>{a}</p>
          </div>
        </div>"""
        for fid, q, a in faqs
    )

    states = [
        "Maharashtra",
        "Delhi",
        "Karnataka",
        "Kerala",
        "Tamil Nadu",
        "Gujarat",
        "Rajasthan",
        "Uttar Pradesh",
        "West Bengal",
        "Telangana",
        "Punjab",
        "Haryana",
    ]
    state_opts = "\n                    ".join(
        f'<option value="{s}"{" selected" if s == "Kerala" else ""}>{s}</option>'
        for s in states
    )

    capitals = [
        ("100000", "INR 1 Lakh"),
        ("500000", "INR 5 Lakh"),
        ("1000000", "INR 10 Lakh"),
        ("2500000", "INR 25 Lakh"),
        ("5000000", "INR 50 Lakh"),
        ("10000000", "INR 1 Crore"),
        ("50000000", "INR 5 Crore"),
        ("100000000", "INR 10 Crore"),
    ]
    cap_opts = "\n                    ".join(
        f'<option value="{val}"{" selected" if val == "1000000" else ""}>{label}</option>'
        for val, label in capitals
    )

    head = sc.render_head(
        title="CraftEgon Corporate Services | Indian Corporate Setup & Statutory Compliance",
        description="Coordinated filings across MCA V3, GSTN, CBDT, and IP India with transparent indicative fees and three-tier statutory custody.",
        canonical_url="https://corporateservices.craftegon.com/",
        polarity="deck",
        extra_meta=extra_meta,
    )
    header = sc.render_header(active="")
    constellation = sc.render_constellation_block(
        focus="all",
        section_num="01",
        title="Compliance Dependency Constellation",
    )
    calculator = sc.render_calculator_block(
        base_fee=7999,
        title="Indicative Stamp Duty & Fee Telemetry",
        section_num="02",
    )
    horizon = sc.render_fy_horizon_block(section_num="03")
    guilloche = sc.render_guilloche_trust_strip()
    footer = sc.render_footer(include_constellation=True, include_calculator=True)

    return f"""{head}
<body class="ccs-grid-backdrop">
{header}

  <nav class="ccs-section-rail" aria-label="Section index">
    <a href="#constellation"><span>01</span></a>
    <a href="#calculator"><span>02</span></a>
    <a href="#horizon"><span>03</span></a>
    <a href="#domains"><span>04</span></a>
    <a href="#faq"><span>05</span></a>
  </nav>

  <main id="main-content">
    <section id="top" aria-labelledby="hero-heading" class="py-8 md:py-10">
      <div class="ccs-container">
        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
          <div class="lg:col-span-7 flex flex-col justify-center">
            <div class="mb-3">
              <span class="ccs-mono-tag ccs-badge-ice"><span class="ccs-dot-live" aria-hidden="true"></span>CCS // INDIA STATUTORY OPERATIONS</span>
            </div>
            <h1 id="hero-heading" class="text-3xl sm:text-4xl md:text-5xl font-extrabold text-ink-primary tracking-tight leading-tight">
              Indian Corporate Setup &amp; Statutory Compliance
            </h1>
            <p class="mt-3 text-base text-ink-secondary leading-relaxed max-w-2xl">
              Coordinated filings across MCA V3, GSTN, CBDT, and IP India with transparent indicative fees and three-tier statutory custody.
            </p>
            <div class="mt-5 flex flex-wrap items-center gap-3">
              <a href="#dispatch" class="ccs-btn-primary">Start Filing Inquiry</a>
              <a href="#constellation" class="ccs-btn-ghost">Explore Constellation</a>
            </div>

            <form id="ccs-blueprint-selector" class="mt-5 ccs-frame rounded-md p-4" aria-label="Entity Blueprint Selector">
              <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-hairline">
                <p class="ccs-mono-tag text-brass">ENTITY BLUEPRINT // LIVE SYNC</p>
                <button type="button" id="bp-copy-link" class="ccs-mono-tag text-ice hover:underline min-h-[44px] px-2">Copy Deep Link</button>
              </div>
              <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-3">
                <div>
                  <label for="bp-entity" class="block ccs-mono-tag text-ink-muted mb-1">Entity / Filing</label>
                  <select id="bp-entity" name="entity_type" class="ccs-control text-sm">
                    <option value="pvt-ltd" selected>Private Limited Company</option>
                    <option value="llp">LLP</option>
                    <option value="opc">One Person Company</option>
                    <option value="gst">GST Registration</option>
                    <option value="trademark">Trademark (TM-A)</option>
                  </select>
                </div>
                <div>
                  <label for="bp-state" class="block ccs-mono-tag text-ink-muted mb-1">State / Jurisdiction</label>
                  <select id="bp-state" name="jurisdiction" class="ccs-control text-sm">
                    {state_opts}
                  </select>
                </div>
                <div>
                  <label for="bp-capital" class="block ccs-mono-tag text-ink-muted mb-1">Authorized Capital</label>
                  <select id="bp-capital" name="authorized_capital" class="ccs-control text-sm">
                    {cap_opts}
                  </select>
                </div>
              </div>
              <p id="bp-status" role="status" aria-live="polite" class="ccs-mono-tag text-ink-muted mt-3">Private Limited Company | Kerala | Synced across Constellation, Calculator &amp; Dispatch</p>
            </form>
          </div>

          <div id="dispatch" class="lg:col-span-5">
            <div class="h-1.5 w-full rounded-t-md bg-elevated border border-hairline ccs-strata-plate mb-1.5" aria-hidden="true"></div>
            <div class="ccs-frame rounded-md p-5 sm:p-6">
              <div class="flex items-center justify-between gap-2 pb-3 border-b border-hairline">
                <span class="ccs-mono-tag ccs-badge-live"><span class="ccs-dot-live" aria-hidden="true"></span>DIRECT DISPATCH</span>
                <span class="ccs-mono-tag text-ink-muted">TIER-01 / 02</span>
              </div>
              <h2 class="text-lg font-bold text-ink-primary mt-3">Direct Dispatch Console</h2>
              <p class="text-xs text-ink-muted mt-1">Prepare a structured inquiry brief for our Kozhikode HQ or Technopark desk.</p>

              <form id="hero-dispatch-form" data-ccs-form="hero_dispatch" data-service="Private Limited Company Incorporation" data-tier="2" novalidate class="mt-4 space-y-3">
                <input type="hidden" name="entity" value="Private Limited Company">
                <input type="hidden" name="state" value="Kerala">
                <input type="hidden" name="capital" value="1000000">
                <input type="text" name="website_url_check" tabindex="-1" autocomplete="off" class="sr-only" aria-hidden="true">

                <div>
                  <label for="hd-name" class="block ccs-mono-tag text-ink-secondary mb-1">Full Name *</label>
                  <input id="hd-name" name="name" type="text" required autocomplete="name" placeholder="Founder or Authorized Signatory" class="ccs-control text-sm">
                </div>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label for="hd-phone" class="block ccs-mono-tag text-ink-secondary mb-1">Mobile *</label>
                    <input id="hd-phone" name="phone" type="tel" required autocomplete="tel" placeholder="10-digit mobile" class="ccs-control text-sm">
                  </div>
                  <div>
                    <label for="hd-email" class="block ccs-mono-tag text-ink-secondary mb-1">Email *</label>
                    <input id="hd-email" name="email" type="email" required autocomplete="email" placeholder="name@company.in" class="ccs-control text-sm">
                  </div>
                </div>

                <div>
                  <label for="hd-notes" class="block ccs-mono-tag text-ink-secondary mb-1">Scope Notes (Optional)</label>
                  <textarea id="hd-notes" name="notes" rows="2" placeholder="Entity stage, filing deadline, or questions (no ID documents)" class="ccs-control text-sm"></textarea>
                </div>

                <button type="submit" class="ccs-btn-primary w-full">Prepare Direct Brief</button>

                <p class="text-xs text-ink-muted leading-snug">Local validation only. Opens WhatsApp or email directly with zero cloud storage.</p>
              </form>
            </div>
          </div>
        </div>
      </div>
    </section>

{constellation}

{calculator}

{horizon}

    <section id="domains" aria-labelledby="domains-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container">
        <div class="flex flex-wrap items-end justify-between gap-4 mb-8">
          <div>
            <div class="flex items-center gap-3">
              <span class="ccs-section-num">04</span>
              <span class="ccs-mono-tag text-brass">PRACTICE ARCHITECTURE</span>
            </div>
            <h2 id="domains-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Six Statutory Practice Domains</h2>
          </div>
          <p class="text-sm text-ink-secondary max-w-md">Direct coordination hubs covering incorporation, indirect tax, corporate governance, direct tax, IP, and workforce readiness.</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
{domain_cards}
        </div>

        <div class="mt-6 pt-5 border-t border-hairline flex flex-wrap items-center gap-2">
          <span class="ccs-mono-tag text-ink-muted mr-2">QUICK ACCESS:</span>
          <a href="/pvt-ltd.html" class="ccs-chip">Pvt Ltd Overview</a>
          <a href="/gst.html" class="ccs-chip">GST Registration</a>
          <a href="/trademark.html" class="ccs-chip">Trademark Desk</a>
          <a href="/licenses.html" class="ccs-chip">Statutory Licenses</a>
          <a href="/knowledge/" class="ccs-chip">Knowledge Hub</a>
        </div>
      </div>
    </section>

{guilloche}

    <section id="faq" aria-labelledby="faq-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container">
        <div class="max-w-3xl">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">05</span>
            <span class="ccs-mono-tag text-brass">CLARITY &amp; BOUNDARIES</span>
          </div>
          <h2 id="faq-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1 mb-6">Frequently Asked Questions</h2>
        </div>

        <div class="space-y-3 max-w-4xl">
{faq_items}
        </div>
      </div>
    </section>
  </main>

{footer}
"""


def build_experts() -> str:
    head = sc.render_head(
        title="Three-Tier Chain of Custody & Experts | CraftEgon Corporate Services",
        description="Institutional overview of CraftEgon's three-tier delivery framework separating Direct Ops coordination, empaneled CA/CS/IP Agents, and enrolled advocates.",
        canonical_url="https://corporateservices.craftegon.com/experts.html",
        polarity="deck",
    )
    header = sc.render_header(active="experts")
    guilloche = sc.render_guilloche_trust_strip()
    footer = sc.render_footer()

    boundary_rows = [
        ("Udyam MSME & Basic Portal Onboarding", "Primary coordination", "Advisory if needed", "Not applicable"),
        ("MCA V3 Incorporation (SPICe+, FiLLiP)", "Intake & checklist", "DSC attestation & filing", "Not required unless disputed"),
        ("Annual ROC Filings (AOC-4, MGT-7, DIR-3 KYC)", "Calendar & document pack", "Statutory certification", "Not required unless adjudication"),
        ("GST Registration & Monthly/Quarterly Returns", "Data prep & workflow", "Reconciliation & filing review", "Show-cause appeal if litigated"),
        ("Corporate ITR-6, TDS & Tax Audit", "Coordination & ledger prep", "Audit sign-off & tax filing", "Tax tribunal / court appeals"),
        ("Trademark Filing (TM-A) & Examination Reply", "Search intake & tracking", "Registered IP Agent filing", "Contested High Court / IP suits"),
        ("NCLT, High Court & Commercial Litigation", "Referral only (INR 0 fee)", "Supporting financial records", "Sole formal representation"),
        ("Formal Legal Opinions & Statutory Notices", "Referral only (INR 0 fee)", "Regulatory input only", "Drafting & legal sign-off"),
    ]
    rows_html = "\n".join(
        f"""              <tr class="border-b border-hairline">
                <th scope="row" class="py-3.5 px-4 text-left text-sm font-semibold text-ink-primary">{scope}</th>
                <td class="py-3.5 px-4 text-sm text-ink-secondary">{t1}</td>
                <td class="py-3.5 px-4 text-sm text-ink-secondary">{t2}</td>
                <td class="py-3.5 px-4 text-sm text-ink-secondary">{t3}</td>
              </tr>"""
        for scope, t1, t2, t3 in boundary_rows
    )

    return f"""{head}
<body class="ccs-grid-backdrop">
{header}

  <main id="main-content">
    <section aria-labelledby="experts-heading" class="py-12 md:py-16">
      <div class="ccs-container">
        <div class="max-w-3xl">
          <p class="ccs-mono-tag ccs-badge-ice">CCS // STATUTORY GOVERNANCE &amp; CUSTODY</p>
          <h1 id="experts-heading" class="mt-4 text-3xl sm:text-4xl md:text-5xl font-extrabold text-ink-primary tracking-tight leading-tight">
            Three-Tier Chain-of-Custody Delivery Framework
          </h1>
          <p class="mt-4 text-base text-ink-secondary leading-relaxed">
            Indian corporate statutes strictly separate administrative coordination, practising professional attestation, and formal legal representation. CraftEgon LLP enforces that separation on every mandate.
          </p>
        </div>

        <div class="mt-10 grid grid-cols-1 lg:grid-cols-3 gap-6">
          <article class="ccs-frame rounded-md p-6">
            <div class="flex items-center justify-between gap-2 mb-4">
              <span class="ccs-mono-tag ccs-badge-live"><span class="ccs-dot-live" aria-hidden="true"></span>TIER-01</span>
              <span class="ccs-mono-tag text-ink-muted">COORDINATION</span>
            </div>
            <h2 class="font-display text-xl font-bold text-ink-primary">Direct Ops Desk</h2>
            <p class="text-sm text-ink-secondary mt-3 leading-relaxed">
              Operated internally by CraftEgon LLP across our Kozhikode HQ and Thiruvananthapuram Technopark offices. Handles onboarding intake, document checklists, statutory scheduling, and non-attestation portal coordination such as Udyam MSME registrations.
            </p>
            <ul class="mt-4 space-y-2 text-xs text-ink-muted">
              <li>- Structured checklist validation</li>
              <li>- Written fee and disbursement schedules</li>
              <li>- Filing timeline tracking without SLA hype</li>
            </ul>
          </article>

          <article class="ccs-frame rounded-md p-6">
            <div class="flex items-center justify-between gap-2 mb-4">
              <span class="ccs-mono-tag ccs-badge-ice">TIER-02</span>
              <span class="ccs-mono-tag text-ink-muted">ATTESTATION</span>
            </div>
            <h2 class="font-display text-xl font-bold text-ink-primary">Empaneled CA / CS / IP Agents</h2>
            <p class="text-sm text-ink-secondary mt-3 leading-relaxed">
              Statutory attestations, DSC-signed MCA V3 filings, company incorporation certifications, GST reconciliations, tax audits, and TM-A trademark filings are executed by independent, practising professionals empaneled for each domain.
            </p>
            <ul class="mt-4 space-y-2 text-xs text-ink-muted">
              <li>- Practising ICAI / ICSI / Registered IP Agent scope</li>
              <li>- Direct signatory accountability on portal forms</li>
              <li>- Credentials shared directly prior to engagement</li>
            </ul>
          </article>

          <article class="ccs-frame rounded-md p-6">
            <div class="flex items-center justify-between gap-2 mb-4">
              <span class="ccs-mono-tag ccs-badge-brass">TIER-03</span>
              <span class="ccs-mono-tag text-ink-muted">REFERRAL ONLY</span>
            </div>
            <h2 class="font-display text-xl font-bold text-ink-primary">Enrolled Advocate Referral</h2>
            <p class="text-sm text-ink-secondary mt-3 leading-relaxed">
              Litigation, NCLT or High Court matters, contested oppositions, and formal legal opinions require representation by an advocate enrolled under the Advocates Act, 1961. CraftEgon introduces clients strictly on a direct basis with an INR 0 referral fee.
            </p>
            <ul class="mt-4 space-y-2 text-xs text-ink-muted">
              <li>- Independent client-advocate engagement</li>
              <li>- INR 0 CraftEgon referral fee</li>
              <li>- No fee-splitting or legal practice claims</li>
            </ul>
          </article>
        </div>
      </div>
    </section>

    <section aria-labelledby="boundary-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container">
        <div class="max-w-3xl mb-6">
          <div class="flex items-center gap-3">
            <span class="ccs-section-num">01</span>
            <span class="ccs-mono-tag text-brass">STATUTORY BOUNDARY MATRIX</span>
          </div>
          <h2 id="boundary-heading" class="text-2xl sm:text-3xl font-bold text-ink-primary mt-1">Role Allocation Across Filing Domains</h2>
          <p class="text-sm text-ink-secondary mt-2">Who coordinates, who attests, and who represents across standard Indian corporate requirements.</p>
        </div>

        <div class="ccs-frame rounded-md overflow-x-auto">
          <table class="w-full border-collapse text-left">
            <thead>
              <tr class="border-b border-hairline bg-elevated">
                <th scope="col" class="py-3 px-4 ccs-mono-tag text-ink-primary">Workflow / Filing Domain</th>
                <th scope="col" class="py-3 px-4 ccs-mono-tag text-live-ink">What CraftEgon Coordinates</th>
                <th scope="col" class="py-3 px-4 ccs-mono-tag text-ice">What Empaneled Professionals Attest</th>
                <th scope="col" class="py-3 px-4 ccs-mono-tag text-brass">What Enrolled Advocates Handle</th>
              </tr>
            </thead>
            <tbody>
{rows_html}
            </tbody>
          </table>
        </div>

        <div class="mt-6 ccs-frame rounded-md p-6">
          <p class="ccs-mono-tag text-brass">NON-FABRICATION &amp; PROFESSIONAL CONDUCT NOTICE</p>
          <p class="text-sm text-ink-secondary mt-2 leading-relaxed max-w-4xl">
            CraftEgon LLP does not publish individual partner profiles, placeholder membership numbers, or fabricated empanelment letters on this public overview page. Exact signatory details, applicable ICAI/ICSI/IP Agent registration references, and independent engagement terms are verified and provided in writing before any filing mandate begins.
          </p>
        </div>
      </div>
    </section>

{guilloche}

    <section aria-labelledby="experts-cta-heading" class="py-14 border-t border-hairline">
      <div class="ccs-container">
        <div class="ccs-frame rounded-md p-6 sm:p-8 flex flex-wrap items-center justify-between gap-6">
          <div class="max-w-2xl">
            <p class="ccs-mono-tag text-brass">DIRECT COORDINATION</p>
            <h2 id="experts-cta-heading" class="text-2xl font-bold text-ink-primary mt-1">Scope Your Mandate by Custody Tier</h2>
            <p class="text-sm text-ink-secondary mt-2">Share your entity type and filing context to receive the appropriate tier pathway and written fee breakdown.</p>
          </div>
          <div class="flex flex-wrap gap-3">
            <a href="/contact.html" class="ccs-btn-primary">Open Contact Desk</a>
            <a href="{sc.WA_URL}" target="_blank" rel="noopener noreferrer" data-contextual-wa class="ccs-btn-ghost">WhatsApp Desk</a>
          </div>
        </div>
      </div>
    </section>
  </main>

{footer}
"""


def build_contact() -> str:
    states = [
        "Maharashtra",
        "Delhi",
        "Karnataka",
        "Kerala",
        "Tamil Nadu",
        "Gujarat",
        "Rajasthan",
        "Uttar Pradesh",
        "West Bengal",
        "Telangana",
        "Punjab",
        "Haryana",
        "Other State / UT",
    ]
    state_opts = "\n                    ".join(
        f'<option value="{s}"{" selected" if s == "Kerala" else ""}>{s}</option>'
        for s in states
    )

    services = [
        "Private Limited Company Incorporation",
        "LLP Registration",
        "One Person Company Incorporation",
        "GST Registration & Returns",
        "Annual MCA / ROC Compliance",
        "Corporate Income Tax & TDS",
        "Trademark Registration & Objection Reply",
        "Statutory Business Licenses",
        "DPDP Readiness & Workforce Agreements",
        "General Statutory Advisory",
    ]
    svc_opts = "\n                    ".join(
        f'<option value="{s}">{s}</option>' for s in services
    )

    head = sc.render_head(
        title="Contact Compliance Desk | CraftEgon Corporate Services",
        description="Reach CraftEgon Corporate Services at Markaz Knowledge City HQ (Kozhikode) or Technopark Phase 1 (Thiruvananthapuram) with local-only brief validation.",
        canonical_url="https://corporateservices.craftegon.com/contact.html",
        polarity="deck",
    )
    header = sc.render_header(active="contact")
    guilloche = sc.render_guilloche_trust_strip()
    footer = sc.render_footer()

    return f"""{head}
<body class="ccs-grid-backdrop">
{header}

  <main id="main-content">
    <section aria-labelledby="contact-heading" class="py-12 md:py-16">
      <div class="ccs-container">
        <div class="max-w-3xl mb-10">
          <p class="ccs-mono-tag ccs-badge-ice">CCS // DUAL-OFFICE COORDINATION DESK</p>
          <h1 id="contact-heading" class="mt-4 text-3xl sm:text-4xl md:text-5xl font-extrabold text-ink-primary tracking-tight leading-tight">
            Contact the Compliance Desk
          </h1>
          <p class="mt-4 text-base text-ink-secondary leading-relaxed">
            Connect directly with our Kerala offices for incorporation, GST, MCA V3, direct tax, and IP India coordination inquiries.
          </p>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-start">
          <div class="lg:col-span-5 space-y-5">
            <div class="ccs-frame rounded-md p-6">
              <p class="ccs-mono-tag text-brass mb-3">DUAL-OFFICE COORDINATES</p>
              <div class="space-y-4">
                <div>
                  <p class="ccs-mono-tag text-ice">OFFICE-01 // HQ</p>
                  <p class="text-sm font-semibold text-ink-primary mt-1">{sc.OFFICE_HQ}</p>
                </div>
                <div class="pt-3 border-t border-hairline">
                  <p class="ccs-mono-tag text-ice">OFFICE-02 // TECH</p>
                  <p class="text-sm font-semibold text-ink-primary mt-1">{sc.OFFICE_TECH}</p>
                </div>
              </div>
            </div>

            <div class="ccs-frame rounded-md p-6">
              <p class="ccs-mono-tag text-brass mb-3">DIRECT CHANNELS</p>
              <ul class="space-y-3 text-sm">
                <li class="flex items-center justify-between gap-3">
                  <span class="ccs-mono-tag text-ink-muted">Telephone</span>
                  <a href="{sc.PHONE_HREF}" class="font-mono text-ice hover:underline min-h-[44px] inline-flex items-center">{sc.PHONE_DISPLAY}</a>
                </li>
                <li class="flex items-center justify-between gap-3 border-t border-hairline pt-2">
                  <span class="ccs-mono-tag text-ink-muted">Email</span>
                  <a href="{sc.EMAIL_HREF}" class="font-mono text-ice hover:underline min-h-[44px] inline-flex items-center">{sc.EMAIL}</a>
                </li>
                <li class="flex items-center justify-between gap-3 border-t border-hairline pt-2">
                  <span class="ccs-mono-tag text-ink-muted">WhatsApp</span>
                  <a href="{sc.WA_URL}" target="_blank" rel="noopener noreferrer" data-contextual-wa class="font-mono text-live-ink hover:underline min-h-[44px] inline-flex items-center">Open Desk Chat</a>
                </li>
              </ul>
              <p class="text-xs text-ink-muted mt-4 pt-3 border-t border-hairline leading-relaxed">
                Standard coordination desk hours: Monday to Saturday, IST. Response scheduling depends on scope tier and filing complexity.
              </p>
            </div>

            <div class="ccs-frame rounded-md p-6" role="note" aria-label="DPDP Act 2023 notice">
              <p class="ccs-mono-tag text-brass">DPDP ACT 2023 // DATA MINIMIZATION</p>
              <p class="text-sm text-ink-secondary mt-2 leading-relaxed">
                Do not submit Aadhaar cards, PAN scans, bank statements, DSC tokens, passwords, OTPs, or confidential legal documents through public web forms. Share only high-level scope details here; verified document exchange occurs strictly after formal onboarding.
              </p>
            </div>
          </div>

          <div class="lg:col-span-7">
            <div class="h-1.5 w-full rounded-t-md bg-elevated border border-hairline ccs-strata-plate mb-1.5" aria-hidden="true"></div>
            <div class="ccs-frame rounded-md p-6 sm:p-8">
              <div class="flex items-center justify-between gap-2 pb-4 border-b border-hairline">
                <span class="ccs-mono-tag ccs-badge-live"><span class="ccs-dot-live" aria-hidden="true"></span>LOCAL DISPATCH</span>
                <span class="ccs-mono-tag text-ink-muted">ZERO CLOUD STORAGE</span>
              </div>
              <h2 class="text-xl font-bold text-ink-primary mt-4">Prepare a Direct Compliance Brief</h2>
              <p class="text-sm text-ink-secondary mt-1">All validation stays in this browser tab. Submitting prepares a direct WhatsApp link, email draft, or copyable brief.</p>

              <form id="contact-dispatch-form" data-ccs-form="contact_dispatch" data-service="Corporate Compliance Advisory" data-tier="2" novalidate class="mt-5 space-y-4">
                <input type="text" name="website_url_check" tabindex="-1" autocomplete="off" class="sr-only" aria-hidden="true">

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label for="ct-name" class="block ccs-mono-tag text-ink-secondary mb-1">Full Name *</label>
                    <input id="ct-name" name="name" type="text" required autocomplete="name" placeholder="Founder or Authorized Person" class="ccs-control text-sm">
                  </div>
                  <div>
                    <label for="ct-phone" class="block ccs-mono-tag text-ink-secondary mb-1">Mobile Number *</label>
                    <input id="ct-phone" name="phone" type="tel" required autocomplete="tel" placeholder="10-digit Indian mobile" class="ccs-control text-sm">
                  </div>
                </div>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label for="ct-email" class="block ccs-mono-tag text-ink-secondary mb-1">Email Address *</label>
                    <input id="ct-email" name="email" type="email" required autocomplete="email" placeholder="name@company.in" class="ccs-control text-sm">
                  </div>
                  <div>
                    <label for="ct-city" class="block ccs-mono-tag text-ink-secondary mb-1">City (Optional)</label>
                    <input id="ct-city" name="city" type="text" autocomplete="address-level2" placeholder="e.g. Kozhikode, Kochi, Bengaluru" class="ccs-control text-sm">
                  </div>
                </div>

                <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label for="ct-entity" class="block ccs-mono-tag text-ink-secondary mb-1">Entity / Service</label>
                    <select id="ct-entity" name="entity" class="ccs-control text-sm">
                    {svc_opts}
                    </select>
                  </div>
                  <div>
                    <label for="ct-state" class="block ccs-mono-tag text-ink-secondary mb-1">State / Jurisdiction</label>
                    <select id="ct-state" name="state" class="ccs-control text-sm">
                    {state_opts}
                    </select>
                  </div>
                </div>

                <div>
                  <label for="ct-notes" class="block ccs-mono-tag text-ink-secondary mb-1">Requirement Summary (Optional)</label>
                  <textarea id="ct-notes" name="notes" rows="4" placeholder="Describe your entity status, target filing window, or questions. Do not paste IDs or sensitive documents." class="ccs-control text-sm"></textarea>
                </div>

                <div class="flex flex-wrap items-center gap-4 pt-1">
                  <button type="submit" class="ccs-btn-primary">Prepare Direct Brief</button>
                  <p class="text-xs text-ink-muted">Draft stays local in this tab only.</p>
                </div>
              </form>
            </div>
          </div>
        </div>
      </div>
    </section>

{guilloche}
  </main>

{footer}
"""


if __name__ == "__main__":
    write_utf8("index.html", build_index())
    write_utf8("experts.html", build_experts())
    write_utf8("contact.html", build_contact())
