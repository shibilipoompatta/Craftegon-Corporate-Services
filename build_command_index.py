"""Generate data/command-index.json for global Ctrl+K Command Palette."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "data" / "command-index.json"


def build_index():
    items = []
    seen = set()

    def add(title, url, category, code="", keywords=""):
        norm = url if url.startswith("/") else "/" + url
        if norm in seen and not code:
            return
        seen.add(norm)
        items.append({
            "title": title,
            "url": norm,
            "category": category,
            "code": code,
            "keywords": keywords,
        })

    # Core root pages
    roots = [
        ("CraftEgon Corporate Services Home", "/", "Platform Overview", "CCS", "home dashboard telemetry blueprint"),
        ("Private Limited Company Incorporation", "/pvt-ltd.html", "Business Setup", "SPICe+", "pvt ltd company incorporation mca v3 spice"),
        ("GST Registration & Advisory", "/gst.html", "GST Advisory", "GST REG-01", "gst gstin registration returns gstr-1 gstr-3b"),
        ("Trademark & Brand Protection", "/trademark.html", "Brand Protection", "TM-A", "trademark ip india logo wordmark objection"),
        ("Business Licenses & Registrations", "/licenses.html", "Statutory Licenses", "UDYAM", "fssai msme udyam iec shop establishment"),
        ("Professional Network & 3-Tier Custody", "/experts.html", "Delivery Framework", "TIER 1-3", "ca cs ip agent advocate referral icai icsi"),
        ("Contact & Dual-Office Dispatch Desk", "/contact.html", "Direct Desk", "IN-KL", "kozhikode trivandrum technopark whatsapp email"),
        ("About CraftEgon LLP", "/about.html", "Institutional", "ABOUT", "craftegon llp mission offices governance"),
        ("Privacy Policy (DPDP Act 2023)", "/privacy.html", "Legal & Privacy", "DPDP", "privacy policy minimal data"),
        ("Terms of Engagement", "/terms.html", "Legal & Privacy", "TERMS", "terms conditions scope disclaimers"),
        ("Data Handling Policy", "/data-policy.html", "Legal & Privacy", "DATA", "data policy security retention"),
    ]
    for row in roots:
        add(*row)

    # Category hubs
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

    # Services from authoritative data/services.json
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
            for token in ["SPICe+", "FiLLiP", "AOC-4", "MGT-7", "DIR-3 KYC", "INC-20A", "GSTR-3B", "GSTR-1", "TDS", "ITR-6", "TM-A", "DPDP", "FSSAI", "UDYAM"]:
                if token.lower() in (svc.get("title", "") + " " + fw).lower():
                    code = token
                    break
            add(
                svc.get("title", svc.get("id", "Service")),
                url,
                cat_slug.replace("-", " ").title(),
                code,
                f"{svc.get('short_description', '')} {fw}",
            )

    # Knowledge guides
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

    # Statutory form aliases & state stamp duty shortcuts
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
    for title, url, cat, code, kw in shortcuts:
        items.append({"title": title, "url": url, "category": cat, "code": code, "keywords": kw})

    OUT.write_text(json.dumps({"version": "3.0", "count": len(items), "items": items}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size} bytes, {len(items)} items)")


if __name__ == "__main__":
    build_index()
