# Admin Subtree Code Contract (EGM)

**Target Directory:** `admin/`  
**Classification:** Internal Operational Surfaces & Edge Isolation Contract  
**Status:** CONSCIOUSLY DEFERRED & EDGE ISOLATED  

---

## 1. Scope & Isolation Contract
- In the clean-slate MVP release, administrative and lead intake management is operated offline via structured registers and direct executive dispatch (WhatsApp Business & Corporate Email).
- No unauthenticated admin dashboards or public administrative endpoints are deployed to production.
- Cloudflare Pages edge rule in `_redirects` actively intercepts and blocks all requests to `/admin/*`, returning HTTP Status 404.

## 2. Phase 2 Prerequisites
Before any administrative surface is introduced to the codebase:
1. Multi-factor administrative authentication (MFA) must be provisioned.
2. IP whitelisting or Cloudflare Access Zero-Trust tunnel must protect the path.
3. Separate budget approval must be granted by the business owner.
