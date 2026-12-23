# Source Subtree Code Contract (EGM)

**Target Directory:** `src/`  
**Classification:** Backend Services, Edge Functions & Regulatory Adapters Contract  
**Status:** CONSCIOUSLY DEFERRED (PHASE 2 ROADMAP)  

---

## 1. Scope & Isolation Contract
- In accordance with the strict below-₹1,00,000 budget constraint, all dynamic server backends (Node.js/Express) and relational databases (PostgreSQL) are formally deferred from the Phase 1 MVP.
- All `/api/*` requests are intercepted at the Cloudflare edge via `_redirects` and routed to `/404.html` (Status 404), completely closing any server-side attack surface.
- Frontend lead capture executes client-side statutory regex validation and dispatches via deterministic direct bridges (WhatsApp Business and Corporate Email), eliminating server downtime or database connection failures.

## 2. Phase 2 Evolution Path
When lead volumes justify backend provisioning, edge serverless intake (e.g. Cloudflare Worker / Serverless webhook to Google Sheets / CRM) can be deployed non-disruptively without modifying the core static presentation layer.
