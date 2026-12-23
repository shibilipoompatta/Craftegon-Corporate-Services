# CraftEgon Corporate Services - Project Rules & Quality Bar

## 1. Scope, Statutory Boundaries & Honesty
- **3-Tier Delivery Integrity:** Every service and CTA must clearly label its statutory tier:
  - Tier 1 (Direct Administrative Support): Delivered by CraftEgon operational desk (e.g., Udyam MSME).
  - Tier 2 (Professional-Led): Coordinated by CraftEgon; attested and filed under DSC by empaneled Practising Company Secretaries (ICSI), Chartered Accountants (ICAI), or Registered Trade Marks Agents (IP India).
  - Tier 3 (Specialist Legal Referral): Litigation, tribunals (NCLT, High Court), and advocacy referred only to enrolled advocates under the Advocates Act, 1961 (zero referral fee).
- **Zero Fabricated Claims:** Never fabricate legal citations, GSTIN/CIN/LLPIN, verified fee commitments, turnaround guarantees, SLAs, empanelment letters, team bios, Grievance Officer names, statistics, client logos, testimonials, awards, or security/WCAG certifications.
- **Pricing Transparency:** Label all published fees as indicative baseline coordination fees using: `Total = Coordination Fee + Actual Government Disbursements + Taxes`. Pass-through challans (MCA V3, IP India, state stamp duty) are at actuals.
- **Deferred MVP Scope:** Do not ship mockups or fake-working UI for deferred Phase 2 items (`/portal/*`, `/admin/*`, document upload vault, payment gateway, automated compliance rule engine, AI legal drafting, international expansion). Keep `/api/*`, `/admin/*`, `/portal/*`, `/.env*`, and `/.git*` blocked with `404` in `_redirects`.
- **Budget Ceiling:** Keep Phase 1 strictly below ₹1,00,000 (INR) and hosting at ₹0/month on Cloudflare Pages.
- **Secrets & Repo Safety:** Never expose unrelated personal files, print secret values, or commit `.env`, `.dev.vars`, `*.db`, API keys, tokens, or private client details. Always run `git diff --cached` before committing. Do not deploy, change DNS, buy services, or send customer communications without explicit owner approval.

## 2. Visual, Asset & UI Standards
- **One Brand System:** Use the defined tokens in `assets/css/tokens.css` across all 12 HTML pages (Deep Corporate Blue `#071324` to `#25508a`, Executive Gold `#8a6810` to `#e0b63b`, semantic neutral and tier colors). Do not introduce ad-hoc palettes or duplicate stylesheets.
- **Typography Pairing:** Keep `Cinzel` (display), `Manrope` (UI/body), and `DM Mono` (statutory codes/reference data). Target self-hosted deduplicated `.woff2` fonts under `assets/fonts/` so Google Fonts CDN origins can be removed from `_headers` CSP for better privacy and speed.
- **Media & Illustrations:** Currently the site uses typography and inline SVG icons (zero `<img>` tags). If photography or generated visuals are added later:
  - Enforce 1 unique scene photo per content page (no reuse across pages) and a matching unique `og:image`.
  - Label generated scene images as illustrative until replaced by real photographs.
  - Add explicit `width` and `height` attributes on every `<img>` and useful `alt` text on informative images.
  - Keep decorative SVGs neutral, professional, and free of stereotypes.
- **Clean Codebase:** Remove dead/orphaned CSS, legacy HTML, unused assets, and broken JSON-LD asset references during refactors. Keep HTML/CSS/JS zero-dependency (no unnecessary build tools or frameworks).
- **Copy Discipline:** Direct, credible B2B Indian corporate tone. Zero hype buzzwords, zero decorative emojis in headings/UI, and zero em/en dashes (`—` / `–`) in UI prose.
- **Accessibility Baseline:**
  - `>= 44px` tap targets (`--touch-target-min: 44px`) on buttons, menu toggle, inputs, filters, and tabs.
  - WCAG 2.1 AA contrast (`>= 4.5:1` normal text, `>= 3:1` large text and form/UI borders).
  - Visible `:focus-visible` rings, semantic landmarks (`header`, `nav`, `main`, `footer`, `aside`), skip link, and logical heading order.
  - `@media (prefers-reduced-motion: reduce)` honored globally.
  - Keyboard `Escape` closes mobile drawer, consultation dispatch card, and any future dropdown/modal, restoring focus to the trigger.
  - If any desktop dropdown opens on `:hover` or `:focus-within`, add an `.is-dismissed` class on `Escape` so keeping focus on the toggle button does not leave it visually stuck open.

## 3. Navigation & Multi-Page Integrity
- **Zero Orphan Pages:** Every standalone content page (`index.html`, `services.html`, `about.html`, `contact.html`, `privacy.html`, `terms.html`, and all 5 `services/*.html` pages) must be reachable from global nav or footer. `404.html` handles unmatched routes.
- **Consistent Chrome:** Keep 1 identical top navigation structure and 1 identical footer structure across all 12 HTML pages.
- **Current-Page Indication:** Never put `aria-current="page"` on a parent nav link when viewing a child service page. Use visual `.active` on the parent (`Services Directory`) and `aria-current="page"` on the current breadcrumb item inside `services/*.html`.
- **Responsive Overflow & Wrap Checks:** Verify single-line desktop nav wrap at `1024`, `1280`, and `1440px` (nav switches in `components.css` at `min-width: 1024px`; header CTA button appears at `min-width: 640px`; page layouts adjust at `640px`, `768px`, and `992px`), and mobile drawer/body overflow at `320`, `375`, `768`, and `901px`.

## 4. Forms, Data Privacy & Intake Integrity
### Current MVP (Static Dual-Dispatch - Active)
- **Zero Fake Transmission:** Never simulate server submission or use `mode: 'no-cors'`. Be explicit that the consultation card validates inputs locally and opens the user's chosen direct channel.
- **Minimal Data (DPDP Act 2023):** Do not request Aadhaar numbers, bank statements, DSC tokens, or identity/financial/legal document uploads through public web forms.
- **Validation & Anti-Spam:** Validate required fields and statutory formats (`phone`, `email`, `pan`, `gstin`, `cin`, `din`) client-side with `aria-invalid`, `aria-describedby` linked to `#error-[field]`, auto-focus on first invalid field, and the `website_url_check` honeypot.
- **Resilient Dispatch:** Preserve validated inputs into the dispatch card with working fallback channels (`https://wa.me/918606918247`, `mailto:admin@craftegon.com`, and copyable summary if added).

### Conditional Phase 2 (Only If a Live Form Backend Is Approved)
- Route forms through a same-origin Cloudflare Pages Function (e.g., `/api/inquiry`) with server-side validation, honeypot, per-IP rate limiting, explicit error responses that preserve the user's draft, and fallback WhatsApp/`mailto:` channels.
- Parse upstream responses as JSON and verify `{ ok: true }`; reject HTML login/error pages returned with HTTP `200`.
- On Cloudflare Pages Functions, avoid returning HTTP `502` for custom JSON error payloads (Cloudflare can overwrite `502` with `text/plain`); use `424` or `503`.
- If backed by Google Apps Script + Sheets:
  - Replace the entire script file (no duplicate `doPost`).
  - Use `LockService`, formula-injection escaping (`'` prefix on `=`, `+`, `-`, `@`, `\t`, `\r`), `Asia/Kolkata` (IST) timezone, master tab (`All Responses`) + category tabs, status dropdown validation, and live `Summary` (`COUNTA` / `COUNTIF`) formulas.
  - Deploy Web App as **Execute as: Me** and **Who has access: Anyone** (otherwise external calls return HTTP `403`).
  - Keep real sheet IDs and webhook URLs in server-side secrets only (never in repo or UI).
  - Verify with 1 labeled live test submission (`[QA TEST - safe to delete]`), confirming both Sheet row creation and inbox notification.

## 5. Social & WhatsApp Link Previews (Day 1 Requirement)
- **Required Meta Tags:** Every public HTML page (all 11 indexable pages; `noindex` on `404.html`) must define `canonical`, `og:site_name`, `og:type`, `og:url`, `og:title`, `og:description`, `og:image`, `og:image:type`, `og:image:width`, `og:image:height`, `og:image:alt`, and matching `twitter:*` (`summary_large_image`).
- **Card Assets:** Ship dedicated `1200x630` (`1.91:1`) progressive JPEG cards (`< 160 KB`) rendered deterministically from HTML/CSS using CraftEgon brand tokens and typography. Ensure every asset referenced in JSON-LD (e.g., `assets/img/logo.svg`) exists on disk.
- **Preview Copy:** Keep titles concise (1 to 2 lines in WhatsApp), include India/Kozhikode context where relevant, keep claims exact (coordination vs statutory filing, indicative fees), and version updated preview image URLs (`?v=2`) to bust chat caches.

## 6. Verification & Deployment Gate
Never declare work complete from local edits alone. Verify in order:
1. **Static Audits (`scripts/verify-build.ps1`):** Doctype, meta/canonical/OG/Twitter tags, CSS/JS/img/JSON-LD asset existence, internal links and anchor targets, `sitemap.xml`, `_headers` CSP/HSTS, `_redirects`, valid `data/*.json` (UTF-8 without BOM), identical nav/footer across pages, zero em/en dashes or banned hype strings, unique `og:image` per content page (`1200x630`, `< 160 KB`), and font self-hosting.
2. **Interactive / DOM Tests:** Mobile drawer open/Tab trap/`Escape` focus restore, homepage lifecycle tabs (click + Arrow Left/Right), service directory search/tier/stage filters + live announcer + empty state, form validation (happy path, required errors, invalid phone/email/PAN/GSTIN/DIN, honeypot, `Escape` close & draft reset).
3. **Responsive Headless Capture:** Capture and visually inspect actual PNGs at `320`, `375`, `768`, `900`/`1024`, and `1440px` (checking zero horizontal scroll, single-line nav wrap, sticky mobile CTA bar overlap, and readable spacing).
4. **Secret Scan & Git Check:** Review `git diff --cached` for secrets, personal paths, or accidental artifacts before committing and pushing.
5. **Live Verification (After Owner Authorizes Deploy):** `curl.exe` status/header checks on deployed URLs (confirm `_headers` CSP/HSTS and `_redirects` 404 blocking for `/api/*`, `/admin/*`, `/portal/*`), real browser click-through (console errors, broken assets, interactive flows), and live WhatsApp/email dispatch check (plus Sheet -> inbox check if Phase 2 backend is ever enabled).
6. **Honest Reporting:** Report exact tool outputs, honest scores out of 10, and clearly list anything unverified or requiring owner/legal/professional sign-off.
