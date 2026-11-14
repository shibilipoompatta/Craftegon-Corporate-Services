# System Architecture Blueprint: IndiaFilings & LEDGERS Clone
## Phase 1: Feature Mapping & Reconnaissance

### 1. The Incorporation Engine (Private Limited Setup)
#### A. User Onboarding Flow
1. **Account Creation:** Basic signup -> Email/OTP Verification -> Workspace initialization.
2. **Company Detail Collection:** Input of 3 structural name choices (submitted to MCA RUN service) -> Capital contribution allocations -> Objective clauses.
3. **Stakeholder Setup:** Identification of Directors (Min 2) and Shareholders -> Equity distribution mapping.
4. **Document Upload Vault:** Uploading KYC files -> Pipeline triggers processing.

#### B. Data Input Fields
* **Company Profile:** Proposed Names, Authorized Capital, Paid-up Capital, Registered Address Proof (Electricity bill/NOC).
* **Director/Shareholder Data:** Full Name, Father's Name, Date of Birth, Pan Card Number, Aadhaar Number, DIN (if existing), Phone, Email.

#### C. Automated Validation Engine Tasks
* **PAN Verification:** Regex check (`^[A-Z]{5}[0-9]{4}[A-Z]{1}$`) -> Mock API check against Income Tax database.
* **Aadhaar Verification:** 12-digit structural validation -> Captcha-based OTP trigger.
* **File Size/Format Sanity:** Enforce strict PDF/JPEG limits, minimum 200 DPI resolution check for portal compatibility.

#### D. Order State Machine Transitions
`DRAFT` -> `DOCUMENTS_PENDING` -> `INTERNAL_VERIFICATION` -> `FILED_WITH_MCA` -> `APPROVED` / `RESUBMISSION_REQUIRED`

---

### 2. LEDGERS.cloud Invoicing & GST Pipeline
#### A. Sales Invoice Transaction Life Cycle
1. User creates transaction -> System extracts Customer GSTIN + Merchant GSTIN state prefixes.
2. If Merchant State == Customer State -> Compute **CGST (Tax/2)** + **SGST (Tax/2)**.
3. If Merchant State != Customer State -> Compute **IGST (Full Tax %)**.
4. Finalize Invoice -> Automatically post debit to *Accounts Receivable* and credit to *Sales Revenue* & *GST Payable* ledgers.

#### B. GSTR Payload Formatter Map
* **GSTR-1 (Outward Supplies):** System aggregates all cleared invoices grouped by customer GSTIN into a structured B2B JSON array object, and retail transactions into B2C summary maps.
* **GSTR-3B (Summary Return):** Evaluates Total Outward Liability (from sales) minus Eligible Input Tax Credit (ITC from purchase ledgers) to calculate net cash tax payable.
