# JavaScript Client Controllers Code Contract (EGM)

**Target Directory:** `assets/js/`  
**Classification:** DOM Manipulation, Accessibility Focus & Form Validation Invariants  
**Status:** PRODUCTION BASELINE  

---

## 1. Modules & Responsibilities
- `main.js`: Mobile drawer navigation state, keyboard focus trap, header scroll elevation, and 6-stage lifecycle accessible tab switcher (with Arrow key support).
- `services-filter.js`: Live search and filtering across 15 practice verticals and 3 delivery tiers on `services.html`.
- `forms.js`: Multi-stage form validation with statutory regexes (PAN, GSTIN, CIN, DIN, Phone, Email), anti-spam honeypot defense, and high-trust dual consultation dispatch.

## 2. Invariants & Security
- **Strict Client-Side Validation:** All Indian statutory identifiers must be validated against their precise regulatory character patterns before submission.
- **Fail-Closed Dual Dispatch:** In a static hosting environment, forms must never submit to unprovisioned endpoints. Upon validation, forms dispatch prefilled, structured summaries directly to WhatsApp Business (`+91 86069 18247`) and monitored Corporate Email (`admin@craftegon.com`).
- **Zero XSS:** All user-supplied inputs displayed in the DOM must be sanitized via `escapeHtml()` text-node projection.
