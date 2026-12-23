# CraftEgon Corporate Services - Project Rules & Quality Bar

## 1. Scope, Statutory Boundaries & Honesty
- **3-Tier Delivery Integrity:** Every service and CTA must clearly label its statutory tier:
  - Tier 1 (Direct Administrative Support): Delivered by CraftEgon operational desk (e.g., Udyam MSME).
  - Tier 2 (Professional-Led): Coordinated by CraftEgon; attested and filed under DSC by empaneled Practising Company Secretaries (ICSI), Chartered Accountants (ICAI), or Registered Trade Marks Agents (IP India).
  - Tier 3 (Specialist Legal Referral): Litigation, tribunals (NCLT, High Court), and advocacy referred only to enrolled advocates under the Advocates Act, 1961 (zero referral fee).
- **Zero Fabricated Claims:** Never fabricate legal citations, GSTIN/CIN/LLPIN, verified fee commitments, turnaround guarantees, SLAs, empanelment letters, team bios, Grievance Officer names, statistics, client logos, testimonials, awards, or security/WCAG certifications.
- **Pricing Transparency:** Label all published fees as indicative baseline coordination fees using: `Total = Coordination Fee + Actual Government Disbursements + Taxes`. Pass-through challans (MCA V3, IP India, state stamp duty) are at actuals (`At actuals` in the calculator).
- **Deferred MVP Scope:** Do not ship mockups or fake-working UI for deferred Phase 2 items (`/portal/*`, `/admin/*`, document upload vault, payment gateway, automated compliance rule engine, AI legal drafting, international expansion). Keep `/api/*`, `/admin/*`, `/portal/*`, `/.env*`, and `/.git*` blocked with `404` in `_redirects`.
- **Budget Ceiling:** Keep Phase 1 strictly below INR 1,00,000 and hosting at INR 0/month on Cloudflare Pages.
- **Secrets & Repo Safety:** Never expose unrelated personal files, print secret values, or commit `.env`, `.dev.vars`, `*.db`, API keys, tokens, or private client details. Always run `git diff --cached` before committing. Do not deploy, change DNS, buy services, or send customer communications without explicit owner approval.

## 2. Visual, Asset & UI Standards (Sovereign Telemetry Dual-Polarity System v3)
- **Single Token System:** `assets/css/tokens.css` (compiled into `assets/css/theme.css`) defines the canonical dual-polarity tokens mapped through RGB triplets in `tailwind.config.js`:
  - `deck` (default on hub, flagship, and product pages): Smoked Tungsten Graphite `#07090D` / `#0D121B` / `#141B27`, Instrument Ice `#7DD3FC` (`#06101D` ink on primary CTA), Sovereign Brass `#D4AF37`, high-contrast `#E2E8F0` / `#B3C2D6` / `#8FA3BE` inks.
  - `gazette` (default on knowledge guides and legal documents; toggleable on all pages): Archival Drafting Paper `#F5F4EF` / `#FFFFFF` / `#ECEAE2`, Deep Instrument Blue `#0369A1` (`#FFFFFF` ink on primary CTA), Archival Brass `#7C5A0B`, high-contrast `#0F172A` / `#1E293B` / `#475569` inks.
  - Every custom property in `deck` MUST have an exact counterpart in `gazette`.
- **Zero-Dependency Runtime:** Semantic HTML5, Tailwind CSS 3.4, vanilla ES2020, Canvas 2D, inline SVG, and `IntersectionObserver`. Zero external animation libraries, zero Google Fonts CDN requests, zero `data-lucide` runtime icons.
- **Typography Pairing:** Self-hosted deduplicated `.woff2` fonts under `assets/fonts/` (`Cinzel` 600-700 for wordmark and section numerals, `Manrope` 400-800 for UI and body copy, `DM Mono` 400-500 with `tabular-nums` for statutory form codes, jurisdiction codes, and INR columns).
- **Strict Asset Budgets:** `fonts.css <= 4 KB`, `output.css <= 45 KB`, `theme.css <= 18 KB` (total CSS `<= 67 KB`), core JS `<= 65 KB`, `calculator.js <= 24 KB`, `constellation.js <= 18 KB`.
- **Copy Discipline:** Direct, credible B2B Indian corporate tone. Zero hype buzzwords, zero decorative emojis in headings/UI, and zero em/en dashes in UI prose.
- **Accessibility Baseline:** `>= 44px` tap targets, WCAG 2.1 AA/AAA contrast (`>= 4.5:1` text, `>= 3.0:1` large text, borders, and live dots) in both polarities, visible `:focus-visible` rings (no `clip-path` on interactive controls), semantic landmarks, skip link, `prefers-reduced-motion: reduce` honored globally, Pause/Resume motion toggle on animated Canvas (`aria-pressed`), keyboard `Tab`/`Shift+Tab` focus trap and `Escape` close/focus-restore on `#mobile-menu` and `#ccs-command-palette`, and readable `<noscript>` content.
- **Print Discipline:** `@media print` renders white paper, black ink, hidden fixed chrome/canvas/FAB, intact tables and guilloche seal, expanded link URLs, and ISO timestamp stamp.

## 3. Navigation & Multi-Page Integrity (45-Page Architecture)
- **Inventory:** 11 root pages (`index.html`, `about.html`, `contact.html`, `data-policy.html`, `experts.html`, `gst.html`, `licenses.html`, `privacy.html`, `pvt-ltd.html`, `terms.html`, `trademark.html`), 6 category hubs, 4 legal mirrors, `knowledge/index.html` + 11 knowledge guides, and 12 Phase 1 deep product pages.
- **Zero Orphan Pages:** Every page must be reachable from global nav, footer, hubs, or knowledge index. `shared_chrome.py` is the single source of truth for header, mobile drawer, command palette, WhatsApp dock, sticky mobile bar, guilloche 3-tier trust strip, and dual-office footer.
- **Canonical Entity & Dual Offices:** `CraftEgon LLP` | `Markaz Knowledge City HQ, Kozhikode, Kerala 673580` | `Technopark Phase 1, Thiruvananthapuram, Kerala 695581` | `support@craftegon.com` | `+91 86069 18247`.
- **Single-Line Header Wrap Checks:** Single-line desktop nav links at `1024px` and `1440px`, with compact 44px icon controls at `1024-1279px` and labels shown at `>= 1280px`.

## 4. Forms, Data Privacy, Security & Intake Integrity
- **Zero Fake Transmission:** Never simulate server submission or use `alert()`. Validate inputs locally (`aria-invalid`, `role="alert"`, `website_url_check` honeypot) and open the user's chosen direct channel (WhatsApp / email) while preserving draft inputs.
- **Minimal Data (DPDP Act 2023):** `enableLocalStorageBackup: false`. Never request Aadhaar, bank statements, DSC tokens, or document uploads through public web forms.
- **Strict CSP (`_headers`):** `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'`. Zero inline `<script>` (except `application/ld+json`) and zero inline `on*=` attributes across all 45 HTML files.
- **XSS Hygiene:** Build dynamic Command Palette and search result rows with `document.createElement` and `textContent`. Validate URL deep-link query params strictly against enum allowlists.

## 5. Social & WhatsApp Link Previews
- Every public HTML page defines `canonical`, `og:*`, and `twitter:*` (`summary_large_image`) inside `<!-- CCS_SEO_START -->` / `<!-- CCS_SEO_END -->` markers managed by `inject_technical_seo.py`.
- `assets/images/og-image.jpg` (`1200x630` progressive JPEG, `< 160 KB`, `?v=2`) provides the branded Sovereign Telemetry card for this release. Note: unique per-page OG images are tracked as a future follow-up.
- `Offer.price` JSON-LD is emitted strictly from explicit `data-service-price` attributes (never regex-scraped from prose).

## 6. Verification & Deployment Gate
1. `npm run build` (`build:css`, `build_command_index.py`, `inject_technical_seo.py`, `build_sitemap.py`)
2. `npm run verify` (`verify_site.py` + `audit_production_health.py` — 45 pages, strict CSS/JS budgets, zero inline JS/`on*=`, zero banned copy/emojis/CDNs)
3. `python scripts/verify_hud.py` (headless Chrome over HTTP asserting zero console/page/CSP/404 errors, zero overflow across `320`-`1440px`, single-line header, loaded self-hosted fonts, Blueprint/Constellation/Calculator/Dispatch sync, `Ctrl+K` palette, mobile drawer trap, polarity toggle + token parity + WCAG contrast, reduced motion, `@media print`, and screenshots).
4. Secret-scan `git diff --cached` before any commit or push.
