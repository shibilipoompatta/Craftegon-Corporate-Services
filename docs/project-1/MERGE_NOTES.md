# Merge Notes: `project 1` (`craftegon-firm`) into `Craftegon-Corporate-Services`

**Merged On:** 2026-12-23  
**Source Repo:** `https://github.com/shibilipoompatta/craftegon-firm.git` (commit `894e63e`)  
**Target Repo:** `https://github.com/shibilipoompatta/Craftegon-Corporate-Services.git` (base commit `f45cc0b`)

## What Was Promoted to the Real Repo Root / Assets
These non-conflicting items were copied directly without overwriting any existing live file:
- `PROJECT_RULES.md` - Tailored quality bar, statutory 3-tier delivery rules, DPDP Act 2023 intake rules, social preview bar, and verification gate.
- `assets/fonts/*.woff2` - 8 deduplicated self-hosted font files (`Cinzel`, `Manrope`, `DM Mono`; `latin` + `latin-ext`, including U+20B9 Indian Rupee glyph; `126.1 KB` total).
- `assets/css/fonts.css` - Self-hosted `@font-face` rules for the promoted `.woff2` files.
- `assets/images/logo.svg` - Vector brand mark (`C` emblem in `#071324` corporate blue and `#c59b27` executive gold).

## What Was Archived Here (`docs/project-1/`)
All remaining `project 1` source, blueprint, drift report, data shortlist, verification script, Cloudflare `_headers`/`_redirects`, and `1200x630` progressive JPEG OG cards are preserved under `docs/project-1/` as **reference material only** (not served as live pages).

Why they were archived instead of overwriting the live repo:
- `Craftegon-Corporate-Services` is deployed on **GitHub Pages** at `https://corporateservices.craftegon.com` using Python build generators, Tailwind CSS v3, and 203 services.
- `project 1` targeted `https://ccs.craftegon.com` on Cloudflare Pages with 12 static vanilla-CSS pages and 5 launch services. Its `assets/og/*.jpg` cards print `ccs.craftegon.com`, so they should be re-rendered with `corporateservices.craftegon.com` before being wired into live `<meta>` tags.

## Recommended Follow-Up Items Inside the Real Repo
1. Self-host `Plus Jakarta Sans` alongside the promoted `DM Mono` `.woff2` files if removing Google Fonts CDN links.
2. Re-render `1200x630` progressive JPEG OG preview cards with `corporateservices.craftegon.com` and add complete `og:image` / `twitter:*` tags via `inject_technical_seo.py`.
3. Reconcile marketing claims and placeholders against `PROJECT_RULES.md` (e.g., verify any SLA claim such as "10-minute callback", replace placeholder GA4 ID `G-CRAFTEGON2026`, and verify 3-tier statutory delivery disclosures).
