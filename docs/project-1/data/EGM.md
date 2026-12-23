# Data Subtree Code Contract (EGM)

**Target Directory:** `data/`  
**Classification:** Canonical Taxonomy, Schemas & Static Registry Contracts  
**Status:** PRODUCTION BASELINE  

---

## 1. Schema & Data Invariants
- `verticals.json`: Maps the 15 corporate practice verticals (V01 to V15) into the 6 continuous business lifecycle stages (Establish, Operate, Comply, Protect, Grow, Continue).
- `services.json`: Defines canonical service records, required statutory qualifications, indicative base fees, and operational SLAs.

## 2. Integrity Requirements
- Every launch service defined in `services.json` must map to an existing canonical HTML file under `services/`.
- No service may be listed as "available" without a clearly defined statutory certification tier and accountable delivery desk.
