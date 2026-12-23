# Scripts Subtree Code Contract (EGM)

**Target Directory:** `scripts/`  
**Classification:** Build Verification, Quality Gates & Static Testing Tooling  
**Status:** PRODUCTION BASELINE  

---

## 1. Scope & Responsibilities
The `scripts/` directory houses automated test scripts, link integrity checkers, and static validation suites.

## 2. Invariants
- Scripts must run non-destructively.
- Link checkers must verify 100% of internal URLs, CSS assets, JS assets, and canonical URLs against disk files.
- Scripts must return non-zero exit codes if any broken links, missing metadata, or unmapped routes are detected.
