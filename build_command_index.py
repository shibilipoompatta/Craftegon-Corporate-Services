"""Generate data/command-index.json for global Ctrl+K Command Palette."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "command-index.json"
FEES_OUT = ROOT / "data" / "service-fees.json"

# Services where share-capital MOA/AOA state stamp duty applies (authorized capital slab)
SHARE_CAPITAL_STAMP_IDS = {
    "private-limited-company-incorporation",
    "one-person-company-registration",
    "public-limited-company-incorporation",
    "nidhi-company-registration",
    "section-8-ngo-company",
    "foreign-subsidiary-setup-india",
    "llp-to-company-conversion",
    "proprietorship-to-company",
    "producer-company-registration",
    "increase-authorized-capital",
}

CATEGORY_LABELS = {
    "business-setup": "Business Setup",
    "gst-advisory": "GST Advisory",
    "corporate-governance": "Corporate Governance",
    "direct-tax": "Direct Tax & TDS",
    "brand-protection": "Brand Protection & IP",
    "workforce-digital": "Workforce & Digital",
}

STATUTORY_TOKENS = [
    "SPICe+", "FiLLiP", "AOC-4", "MGT-7", "DIR-3 KYC", "INC-20A",
    "GST REG-01", "GSTR-3B", "GSTR-2B", "GSTR-1", "TDS", "ITR-6",
    "TM-A", "TM-MISC", "Form 3", "Section 27", "DPDP", "FSSAI", "UDYAM",
]


def build_index():
    items = []
    seen_pairs = set()

    def add(title, url, category, code="", keywords=""):
        norm = url if url.startswith("/") else "/" + url
        key = (norm, title.strip().lower())
        if key in seen_pairs:
            return
        seen_pairs.add(key)
        items.append({
            "title": title,
            "url": norm,
            "category": category,
            "code": code,
            "keywords": keywords,
        })

    roots = [
        ("CraftEgon Corporate Services Home", "/", "Platform Overview", "CCS", "home dashboard blueprint"),
        ("Private Limited Company Incorporation", "/pvt-ltd.html", "Business Setup", "SPICe+", "pvt ltd company incorporation mca v3 spice"),
        ("GST Registration & Advisory", "/gst.html", "GST Advisory", "GST REG-01", "gst gstin registration returns gstr-1 gstr-3b"),
        ("Trademark & Brand Protection", "/trademark.html", "Brand Protection & IP", "TM-A", "trademark ip india logo wordmark objection"),
        ("Business Licenses & Registrations", "/licenses.html", "Statutory Licenses", "UDYAM", "fssai msme udyam iec shop establishment"),
        ("Professional Network & 3-Tier Delivery", "/experts.html", "Delivery Framework", "TIER 1-3", "ca cs ip agent advocate referral icai icsi"),
        ("Contact & Dual-Office Desk", "/contact.html", "Direct Desk", "IN-KL", "kozhikode trivandrum technopark whatsapp email"),
        ("About CraftEgon LLP", "/about.html", "Institutional", "ABOUT", "craftegon llp mission offices governance"),
        ("Privacy Policy (DPDP Act 2023)", "/privacy.html", "Legal & Privacy", "DPDP", "privacy policy minimal data"),
        ("Terms of Engagement", "/terms.html", "Legal & Privacy", "TERMS", "terms conditions scope disclaimers"),
        ("Data Handling Policy", "/data-policy.html", "Legal & Privacy", "DATA", "data policy security retention"),
    ]
    for row in roots:
        add(*row)

    hubs = [
        ("Business Setup Hub", "/business-setup/", "Category Hub", "INC", "incorporation pvt ltd llp opc section 8"),
        ("GST Advisory Hub", "/gst-advisory/", "Category Hub", "GSTN", "gst registration filing lut cancellation"),
        ("Corporate Governance & ROC Hub", "/corporate-governance/", "Category Hub", "ROC", "annual filing aoc-4 mgt-7 inc-20a dir-3 kyc"),
        ("Direct Tax & TDS Hub", "/direct-tax/", "Category Hub", "CBDT", "income tax itr-6 tds 24q 26q tax audit"),
        ("Brand Protection & IP Hub", "/brand-protection/", "Category Hub", "IP INDIA", "trademark copyright patent design"),
        ("Workforce & Digital Hub", "/workforce-digital/", "Category Hub", "DPDP", "employment nda privacy policy posh"),
        ("Statutory Knowledge Hub", "/knowledge/", "Knowledge Base", "GUIDES", "manuals guides faq compliance"),
    ]
    for row in hubs:
        add(*row)

    # Index all 60 structured services from authoritative data/services.json
    svc_file = ROOT / "data" / "services.json"
    if svc_file.exists():
        data = json.loads(svc_file.read_text(encoding="utf-8"))
        for svc in data.get("services", []):
            phase = svc.get("phase", 2)
            cat_slug = svc.get("category", "business-setup")
            url = svc.get("product_path") if phase == 1 else svc.get("hub_path", f"/{cat_slug}/")
            if not url:
                url = f"/{cat_slug}/"
            if phase == 1 and not url.endswith("/"):
                url = url + "/"
            code = ""
            fw = " ".join(svc.get("statutory_framework", [])) if isinstance(svc.get("statutory_framework"), list) else str(svc.get("statutory_framework", ""))
            hay = (svc.get("title", "") + " " + fw).lower()
            for token in STATUTORY_TOKENS:
                if token.lower() in hay:
                    code = token
                    break
            cat_label = CATEGORY_LABELS.get(cat_slug, cat_slug.replace("-", " ").title())
            add(
                svc.get("title", svc.get("id", "Service")),
                url,
                cat_label,
                code,
                f"{svc.get('short_description', '')} {fw}",
            )

    kb_file = ROOT / "data" / "craftegon-knowledge-hub.json"
    if kb_file.exists():
        kb = json.loads(kb_file.read_text(encoding="utf-8"))
        for g in kb.get("guides", []):
            slug = g.get("slug") or g.get("guide_id")
            if not slug:
                continue
            add(
                g.get("title", slug),
                f"/knowledge/{slug}.html",
                "Statutory Manual",
                "GUIDE",
                f"{g.get('category', '')} {g.get('meta_description', '')}",
            )

    shortcuts = [
        ("SPICe+ Incorporation Filing", "/business-setup/private-limited-company-incorporation/", "MCA Form Alias", "SPICe+", "spice+ inc-32 inc-33 inc-34 pan tan"),
        ("INC-20A Commencement of Business", "/corporate-governance/", "MCA Form Alias", "INC-20A", "inc-20a 180 days section 10a"),
        ("DIR-3 KYC Annual Verification", "/corporate-governance/director-kyc-appointment-resignation/", "MCA Form Alias", "DIR-3 KYC", "dir-3 kyc din 30 september"),
        ("AOC-4 Financial Statements", "/corporate-governance/annual-mca-roc-filings/", "MCA Form Alias", "AOC-4", "aoc-4 balance sheet roc"),
        ("MGT-7 Annual Return", "/corporate-governance/annual-mca-roc-filings/", "MCA Form Alias", "MGT-7", "mgt-7 annual return agm"),
        ("GSTR-3B Monthly Summary Return", "/gst-advisory/monthly-quarterly-gst-return-filing/", "GST Form Alias", "GSTR-3B", "gstr-3b 20th monthly itc"),
        ("Form TM-A Trademark Application", "/brand-protection/trademark-registration-filing/", "IP India Alias", "TM-A", "tm-a trademark class nice"),
        ("Stamp Duty: Maharashtra", "/?entity=pvt-ltd&state=Maharashtra&cap=5000000#calculator", "State Stamp Shortcut", "IN-MH", "maharashtra mumbai pune stamp duty"),
        ("Stamp Duty: Kerala", "/?entity=pvt-ltd&state=Kerala&cap=1000000#calculator", "State Stamp Shortcut", "IN-KL", "kerala kozhikode kochi trivandrum stamp duty"),
        ("Stamp Duty: Karnataka", "/?entity=pvt-ltd&state=Karnataka&cap=1000000#calculator", "State Stamp Shortcut", "IN-KA", "karnataka bengaluru bangalore stamp duty"),
        ("Stamp Duty: Delhi", "/?entity=pvt-ltd&state=Delhi&cap=1000000#calculator", "State Stamp Shortcut", "IN-DL", "delhi ncr stamp duty"),
    ]
    for row in shortcuts:
        add(*row)

    OUT.write_text(json.dumps({"version": "3.1", "count": len(items), "items": items}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes, {len(items)} items)")

    if svc_file.exists():
        raw_svcs = json.loads(svc_file.read_text(encoding="utf-8")).get("services", [])
        fee_rows = []
        for svc in raw_svcs:
            sid = svc.get("id", "")
            phase = svc.get("phase", 2)
            cat_slug = svc.get("category", "business-setup")
            url = svc.get("product_path") if phase == 1 else svc.get("hub_path", f"/{cat_slug}/")
            if not url:
                url = f"/{cat_slug}/"
            if not url.startswith("/"):
                url = "/" + url
            if phase == 1 and not url.endswith("/"):
                url = url + "/"
            pricing = svc.get("pricing") or {}
            fee_rows.append({
                "id": sid,
                "title": svc.get("title", sid),
                "cat": cat_slug,
                "catLabel": CATEGORY_LABELS.get(cat_slug, cat_slug.replace("-", " ").title()),
                "fee": int(pricing.get("base_professional_fee") or 0),
                "stamp": sid in SHARE_CAPITAL_STAMP_IDS,
                "govtVar": bool(pricing.get("is_govt_fee_variable", True)),
                "url": url,
            })
        FEES_OUT.write_text(json.dumps({"version": "3.2", "count": len(fee_rows), "services": fee_rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"Wrote {FEES_OUT.relative_to(ROOT)} ({FEES_OUT.stat().st_size} bytes, {len(fee_rows)} services)")


if __name__ == "__main__":
    build_index()
