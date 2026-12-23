# Assets Subtree Code Contract (EGM)

**Target Directory:** `assets/`  
**Classification:** Frontend Asset Governance & Performance Invariants  
**Status:** PRODUCTION BASELINE  

---

## 1. Scope & Responsibilities
The `assets/` directory houses all static client-side style rules, typography tokens, component stylesheets, and vanilla JavaScript execution modules.

## 2. Invariants
- **Zero Runtime Dependencies:** No external npm runtime bundles or multi-megabyte frontend frameworks.
- **Edge Cache Optimization:** In accordance with `_headers`, all assets are cacheable with 1-year immutable caching (`max-age=31536000, immutable`).
- **Semantic Modularization:** CSS is cleanly separated into tokens, base styles, reusable components, and page-specific grid layouts.
- **Progressive Enhancement:** All core informational content remains 100% accessible and readable even if client JavaScript is disabled.
