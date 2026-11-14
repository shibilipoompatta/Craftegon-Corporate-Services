# CraftEgon Corporate Services (CCS) — Deployment & Production Runbook

> **Production Platform URL:** `https://corporateservices.craftegon.com`  
> **Official Support Helpline:** `+91 86069 18247`  
> **Official WhatsApp Desk:** `+91 86069 18247`  
> **Corporate Headquarters:** Markaz Knowledge City, Kozhikode & Technopark, Trivandrum, Kerala, India  

---

## 1. System Architecture & Tech Stack

CraftEgon Corporate Services is engineered as a high-performance, statically verifiable LegalTech portal optimized for speed, conversion rate optimization (CRO), and enterprise search engine visibility.

- **Frontend Core:** Semantic HTML5, Tailwind CSS v3 (JIT compiled), Vanilla JavaScript (ES6+ modular modules).
- **Styles & Footprint:** Self-contained production CSS (`assets/css/output.css` & `assets/css/theme.css`) under **34 KB minified**, achieving sub-second Largest Contentful Paint (LCP) and zero Cumulative Layout Shift (CLS).
- **Data Contracts:** Native JSON stores (`data/craftegon-services.json` covering 200+ statutory services and `data/craftegon-knowledge-hub.json` structured legal guides).
- **Lead Intake Engine:** Client-side validation with Indian 10-digit phone regex normalization, webhook CRM dispatch with fail-safe `localStorage` backup (`ccs_lead_intakes`), and 10-minute callback SLA promise.
- **Production Analytics:** Modular GA4 & GTM tracking (`assets/js/analytics.js`) capturing form conversions, WhatsApp escalations, phone helpline taps, and stamp duty calculator usage without transmitting Personal Identifiable Information (PII), ensuring full Digital Personal Data Protection (DPDP) compliance.

---

## 2. Custom Domain & DNS Setup (`corporateservices.craftegon.com`)

The portal is pre-configured with a root `CNAME` file pointing to `corporateservices.craftegon.com`.

### GitHub Pages DNS Configuration

In your DNS provider (e.g. Cloudflare, GoDaddy, Namecheap, AWS Route 53):

| Record Type | Name / Host | Target / Value | TTL | Proxy Status (Cloudflare) |
| :--- | :--- | :--- | :--- | :--- |
| **CNAME** | `corporateservices` | `shibilipoompatta.github.io.` | Auto / 300s | DNS Only / Proxied |

#### If using Apex / Root A Records (Fallback):
If delegating root DNS directly:
- `185.199.108.153`
- `185.199.109.153`
- `185.199.110.153`
- `185.199.111.153`

### SSL / HTTPS Enforcement
1. In the GitHub repository settings: Navigate to **Settings** > **Pages** > **Custom domain** -> enter `corporateservices.craftegon.com`.
2. Check **Enforce HTTPS** (TLS certificates are provisioned automatically via Let's Encrypt).
3. If using Cloudflare proxy: Set SSL/TLS Encryption Mode to **Full (Strict)** and enable **Always Use HTTPS**.

---

## 3. Configuration & Environment Variables (`assets/js/config.js`)

Central configuration is maintained in `assets/js/config.js` and can be overridden via `window` runtime variables or direct updates:

```javascript
window.CCS_CONFIG = {
    // Platform Information
    platformName: 'CraftEgon Corporate Services',
    canonicalOrigin: 'https://corporateservices.craftegon.com',

    // Contact & Telephony
    phoneHelpline: '+918606918247',
    phoneDisplay: '+91 86069 18247',
    whatsAppNumber: '918606918247',
    defaultWhatsAppMsg: 'Hi Craftegon, I need assistance with corporate compliance.',

    // Lead Intake & Webhook Dispatcher
    webhookUrl: window.CCS_WEBHOOK_URL || '/api/lead-capture',
    webhookTimeoutMs: 6000,
    enableLocalStorageBackup: true,
    localStorageKey: 'ccs_lead_intakes',

    // Analytics & Event Tracking (GA4 & GTM)
    gaMeasurementId: window.CCS_GA_MEASUREMENT_ID || 'G-CRAFTEGON2026',
    gtmId: window.CCS_GTM_ID || '',
    enableAnalytics: true,

    // SLA & Experience
    callbackPromiseMinutes: 10,
    enableDebugLogging: false
};
```

### Environment Overrides (Prior to Script Loading):
To customize endpoints dynamically in hosting environments or staging slots, inject a pre-config snippet in `<head>`:
```html
<script>
    window.CCS_GA_MEASUREMENT_ID = 'G-YOUR_ACTUAL_ID';
    window.CCS_WEBHOOK_URL = 'https://hooks.zapier.com/hooks/catch/xxxxxx/';
</script>
```

---

## 4. Local Development Commands

### 1. Install Dependencies
```bash
npm install
```

### 2. Live Tailwind CSS Compiler (Development Watcher)
```bash
npm run watch:css
```

### 3. Minified Production CSS Compilation
```bash
npm run build:css
```

### 4. Regenerate Technical SEO, JSON-LD & Sitemap
```bash
npm run build:seo
```
*Runs `inject_technical_seo.py` and `build_sitemap.py` to assert metadata across all 45 production pages.*

### 5. Run Full Production Verification & Link Audit
```bash
npm run verify
```
*Executes both `verify_site.py` and `audit_production_health.py` verifying data contracts, HTML integrity, 0 broken links (1,700+ links audited), schema correctness, image CLS attributes, and sitemap/robots validity.*

---

## 5. Automated CI/CD Workflow (`.github/workflows/deploy.yml`)

The repository includes a GitHub Actions pipeline configured for zero-downtime deployment:

```mermaid
flowchart LR
    A["Push to main"] --> B["Step 1: Checkout Repo"]
    B --> C["Step 2: Setup Node 20 & Python 3.11"]
    C --> D["Step 3: npm ci & build:css"]
    D --> E["Step 4: verify_site.py & health audit"]
    E --> F["Step 5: build_sitemap.py"]
    F --> G["Step 6: Deploy to GitHub Pages"]
```

### Pipeline Safety Gates:
- If any internal link is broken, any schema is invalid, or CSS exceeds 50 KB, the build **fails immediately** and deployment is blocked, preventing any regressions in production.
- Deployment triggers automatically on push to `main` or manually via GitHub Actions **Run workflow**.

---

## 6. Privacy & Legal Compliance Guidelines

### DPDP Act (India) Analytics Compliance
`assets/js/analytics.js` includes an automatic parameter sanitizer that strips user names, phone numbers, email addresses, PAN, and other Personal Identifiable Information (PII) before emitting events to GA4 or Google Tag Manager.

### Regulatory Notice Requirement
In compliance with the Advocates Act, 1961 and ICAI/ICSI statutory guidelines, all public pages must preserve the standardized regulatory notice in the global footer:

> **Regulatory Notice:** CraftEgon Corporate Services (CCS) is a corporate technology, compliance, and management platform. CCS is not a law firm and does not provide court litigation or judicial representation before courts or tribunals. All court litigation and tribunal appearances are executed exclusively through independent, licensed advocates or associate law firms in accordance with the Advocates Act, 1961. Statutory audits, tax certifications, and regulated professional services are fulfilled by qualified, independent Chartered Accountants, Company Secretaries, and registered professionals in compliance with ICAI, ICSI, and statutory guidelines.

