# CraftEgon Corporate Services (CCS)
## Repository Architecture Blueprint (EGM Blueprint)

**Workspace:** `c:\Users\shibi\OneDrive\Desktop\desktop\project 1`  
**Classification:** System Architecture, Code Contracts & Governance Blueprint  
**Date:** November 2026  
**Status:** PRODUCTION BASELINE (REVISION 1.0)  
**Parent Entity:** CraftEgon LLP  
**Corporate Desk:** Kozhikode, Kerala, India • PIN 673001  
**Budget Boundary:** Strictly Below ₹1,00,000 (INR)  

---

## 1. Architectural Principles & Invariants

1. **Clean-Slate Static-First Foundation:**
   - 100% static, zero-runtime-dependency architecture deployed to Cloudflare Pages edge.
   - Recurring hosting burn is ₹0.00/month.
   - Eliminates database attack vectors (SQL injection, credential leaks) for the public lead-generation website.
2. **Strict Statutory Classification (The 3-Tier Model):**
   - *Tier 1 (Direct Administrative Support):* Internal operational desk (Udyam MSME, standard portal registrations, template drafting).
   - *Tier 2 (Professional-Led Services):* Coordinated by CraftEgon; attested and filed under Digital Signature Certificates by empaneled Practising Company Secretaries (ICSI), Chartered Accountants (ICAI), or Registered Trademark Agents (IP India).
   - *Tier 3 (Specialist Legal Referral):* Contentious litigation, tribunal appearances (NCLT, High Court), and formal legal advocacy referred directly to independent Bar Council Advocates under the Advocates Act 1961 with zero referral fee.
3. **Deterministic, Privacy-Preserving Lead Capture:**
   - Client-side statutory regex validation (PAN, GSTIN, CIN, DIN, Phone, Email).
   - Anti-spam honeypot defense.
   - Dual-dispatch consultation bridge: Monitored WhatsApp Business Desk (`+91 86069 18247`) + Monitored Corporate Email (`admin@craftegon.com`).
   - Zero sensitive documents (Aadhaar, bank statements) collected via unauthenticated web forms, in strict adherence to India's Digital Personal Data Protection (DPDP) Act 2023.
4. **Transparent Indicative Pricing:**
   - All displayed pricing is labeled as indicative baseline professional coordination fees.
   - Universal pricing formula: $\text{Total} = \text{Coordination Fee} + \text{Actual Government Disbursements} + \text{Taxes}$.
   - All government challans (MCA V3, IP India) are provided to clients at actuals.

---

## 2. Directory Structure & Module Topology

```
c:\Users\shibi\OneDrive\Desktop\desktop\project 1\
├── EGM.md                              # Master Repository Blueprint
├── 2026-11-07_DRIFT_REPORT.md          # Architectural Drift & Resolution Log
├── _headers                            # Cloudflare Pages Edge Security Headers
├── _redirects                          # Edge Rewrite Rules & Route Protection
├── robots.txt                          # Crawler Access Directives
├── sitemap.xml                         # XML Sitemap (Canonical URLs)
├── 404.html                            # Custom Accessible 404 Error Page
├── about.html                          # Corporate Profile & Governance Disclosures
├── contact.html                        # Accessible Advisory & Scoping Desk
├── index.html                          # Homepage & 6-Stage Lifecycle Explorer
├── privacy.html                        # DPDP Act 2023 Compliant Privacy Notice
├── services.html                       # 15 Practice Verticals & Directory Filter
├── terms.html                          # Terms of Engagement & Disclaimers
├── assets/
│   ├── EGM.md                          # Assets Subtree Code Contract
│   ├── css/
│   │   ├── EGM.md                      # CSS Design Tokens & Styling Contract
│   │   ├── base.css                    # Semantic Reset, Fluid Typography, A11y
│   │   ├── components.css              # Navigation, Cards, Badges, Forms, Modals
│   │   ├── pages.css                   # Hero, Lifecycle Matrix, Service Detail Layouts
│   │   └── tokens.css                  # WCAG 2.1 AA Compliant Color & Spacing Tokens
│   └── js/
│       ├── EGM.md                      # JavaScript Controllers Code Contract
│       ├── forms.js                    # Statutory Regex Validation & Dual Dispatch
│       ├── main.js                     # Mobile Drawer, A11y Trap & Lifecycle Tabs
│       └── services-filter.js          # Dynamic Service Directory Search & Filter
├── data/
│   ├── EGM.md                          # Data Schemas & Service Registry Contract
│   ├── services.json                   # Canonical Service Registry & Launch Metadata
│   └── verticals.json                  # 15 Practice Verticals & 6 Lifecycle Stages
└── services/
    ├── EGM.md                          # Service Detail Pages Code Contract
    ├── dir-3-kyc-compliance.html       # Launch Service 4: Director DIR-3 KYC
    ├── limited-liability-partnership.html # Launch Service 2: LLP Registration
    ├── private-limited-company.html    # Launch Service 1: Pvt Ltd Incorporation
    ├── trademark-registration.html     # Launch Service 5: Trademark Clearance
    └── udyam-msme-registration.html    # Launch Service 3: Udyam MSME Setup
```

---

## 3. Deferred Scope Boundary (Explicit Out-of-Scope)

To guarantee zero security vulnerabilities and preserve the strict below-₹1,00,000 budget constraint, the following items are formally deferred to Phase 2:
- Authenticated Client Login Portal (`/portal/*` safely routed to 404 at edge).
- Web-based unauthenticated document upload vault.
- Production PostgreSQL database & server sweep schedulers.
- Online payment gateway (saves 2% transaction fee; B2B direct bank transfer/UPI utilized).
- AI document generators or legal advisory chat engines.
- International expansion modules outside India.
