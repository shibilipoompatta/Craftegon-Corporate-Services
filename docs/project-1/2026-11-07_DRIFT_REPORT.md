# Architectural Drift & Resolution Report: 2026-11-07
## Project 1: CraftEgon Corporate Services (Clean-Slate Implementation)

**Report Date:** 7 November 2026  
**Target Repository:** `c:\Users\shibi\OneDrive\Desktop\desktop\project 1`  
**Reference Codebase Inspected:** `craftegon-ccs-clean`  
**Status:** ALL HISTORICAL DRIFTS FORMALLY RESOLVED OR CONSCIOUSLY DEFERRED  

---

## 1. Executive Summary

This report establishes the baseline integrity of the greenfield CraftEgon Corporate Services codebase. It analyzes the architectural, regulatory, and commercial drifts discovered in the historical reference repository and documents how each discrepancy has been resolved in the fresh implementation.

---

## 2. Matrix of Resolved Historical Drifts

| Drift ID | Historical Pitfall in Reference Codebase | Clean-Slate Resolution in Project 1 | Authority / Basis |
|---|---|---|---|
| **DRIFT-01** | **Repository Bloat & Maintenance Drift:** 123 static HTML files generated with massive code duplication, broken link risks, and unmaintained markup. | Built a lean, modular static foundation: 7 core pages + 5 deep launch service pages + dynamic JavaScript catalog engine. Zero code bloat. | Clean-Slate Architecture Standard |
| **DRIFT-02** | **Regulatory Misrepresentation:** Displayed "54 Direct Compliance Services", implying CraftEgon held CA/CS audit licenses. | Reclassified entire catalog into 3 statutory tiers: Direct Support, Professional-Led (CS/CA/TM Agent certified), and Specialist Referral Only. | Companies Act 2013, ICAI & ICSI Regulations, Advocates Act 1961 |
| **DRIFT-03** | **Unverified Pricing Trap:** Displayed hardcoded prices on service cards while data schema was marked `PENDING_COMMERCIAL_APPROVAL`. | Established transparent pricing formula: $\text{Total} = \text{Coordination Fee} + \text{Actual Statutory Fees} + \text{Taxes}$. All prices explicitly disclaimed as indicative base fees. | Consumer Protection Act, 2019 |
| **DRIFT-04** | **Broken Lead Intake UX:** Submitting forms in the static environment displayed a developer warning (*"Online transmission not active in this static environment"*), causing high bounce rates. | Replaced with executive consultation dispatch: client inputs are validated against statutory regexes, then delivered via pre-filled WhatsApp Business link and direct corporate email draft. | B2B Corporate Conversion Strategy |
| **DRIFT-05** | **Ghost Backend & Database Overhead:** The reference repository included an unapplied SQL migration (Migration 009) and a Node.js backend whose routes were blocked (404) at the edge. | Eliminated unnecessary server maintenance and hosting costs. Public MVP is 100% static-first, with Cloudflare edge security headers and ₹0/month hosting burn. | Budget Ceiling (< ₹1,00,000) Constraint |
| **DRIFT-06** | **Unauthenticated Portal Mockup:** Advertised a real-time compliance portal that was an unauthenticated static mock. | Removed unauthenticated portal mockups. Client portal, document vault, and online payment gateways are formally deferred to Phase 2. | Truthful Engineering & DPDP Act 2023 |

---

## 3. Consciously Deferred Capabilities (Phase 2 Roadmap)

The following capabilities are formally deferred to subsequent phases upon separate budget authorization:
1. **Client Portal & User Accounts:** Defer until secure multi-tenant authentication and encrypted storage can be funded.
2. **Online Payment Gateway (Razorpay/Cashfree):** Defer for MVP; B2B corporate engagements are billed directly via NEFT/RTGS and UPI QR, saving 2% transaction fees.
3. **Automated Statutory Compliance Calendar:** Defer complex rule engines; replaced by human-curated operational registers.
4. **AI Legal Drafting:** Defer to avoid hallucination risks in statutory MCA filings.
5. **International Expansion:** Focus 100% of Phase 1 on the Indian corporate market.
