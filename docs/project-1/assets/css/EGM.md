# CSS Architecture & Tokens Code Contract (EGM)

**Target Directory:** `assets/css/`  
**Classification:** Visual Hierarchy, WCAG 2.1 AA Accessibility & Responsive Tokens  
**Status:** PRODUCTION BASELINE  

---

## 1. File Structure & Responsibilities
- `tokens.css`: Authoritative single source of truth for color scales, spatial units, typography clamp functions, radii, and shadows.
- `base.css`: CSS reset, accessible skip link, typography hierarchy, screen reader utilities, and print styles.
- `components.css`: Buttons, cards, badges, statutory notice callouts, navigation header, mobile drawer, form controls, and footer.
- `pages.css`: Hero section layout, 6-stage lifecycle switcher, service detail templates, specifications strip, and workflow timeline.

## 2. Invariants & Quality Standards
- **WCAG 2.1 AA Contrast:** All text pairings must meet or exceed a 4.5:1 contrast ratio against their respective background surfaces.
- **Fluid Typography:** Typography must use CSS `clamp()` functions to scale naturally across mobile (320px), tablet (768px), and desktop (1200px) screens without awkward breakages.
- **Focus Indicators:** Interactive elements (`a`, `button`, `input`, `select`, `textarea`) must render a visible high-contrast 3px focus ring (`--focus-ring`) when navigated via keyboard.
