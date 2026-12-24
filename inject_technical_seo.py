# -*- coding: utf-8 -*-
"""
inject_technical_seo.py
Analyzes all production HTML files, extracts title, description, explicit
data-service-price attributes, and FAQs, and injects valid canonical links,
Open Graph tags, Twitter Card tags, and JSON-LD structured data inside
explicit <!-- CCS_SEO_START --> / <!-- CCS_SEO_END --> markers.
"""

import glob
import html
import json
import os
import re

CANONICAL_DOMAIN = "https://corporateservices.craftegon.com"
DEFAULT_OG_IMAGE = f"{CANONICAL_DOMAIN}/assets/images/og-image.jpg?v=2"
EXCLUDE_PARTS = ("node_modules", ".git", ".venv", "docs", "deepseek-harness", "extracted_content")

MIRROR_CANONICAL_MAP = {
    "/about/": "/about.html",
    "/privacy/": "/privacy.html",
    "/terms/": "/terms.html",
    "/data-policy/": "/data-policy.html",
}

SEO_START = "<!-- CCS_SEO_START -->"
SEO_END = "<!-- CCS_SEO_END -->"

ORG_SCHEMA = {
    "@context": "https://schema.org",
    "@type": "ProfessionalService",
    "name": "CraftEgon Corporate Services",
    "legalName": "CraftEgon LLP",
    "alternateName": "CCS Corporate Compliance Coordination Platform",
    "url": f"{CANONICAL_DOMAIN}/",
    "logo": f"{CANONICAL_DOMAIN}/assets/images/logo.svg",
    "image": DEFAULT_OG_IMAGE,
    "description": "Statutory corporate compliance coordination across MCA V3, GSTN, CBDT, and IP India supported by empaneled independent CA, CS, IP Agent, and Advocate professionals.",
    "telephone": "+91-8606918247",
    "email": "support@craftegon.com",
    "address": [
        {
            "@type": "PostalAddress",
            "streetAddress": "Markaz Knowledge City",
            "addressLocality": "Kozhikode",
            "addressRegion": "Kerala",
            "postalCode": "673580",
            "addressCountry": "IN",
        },
        {
            "@type": "PostalAddress",
            "streetAddress": "Technopark Phase 1",
            "addressLocality": "Thiruvananthapuram",
            "addressRegion": "Kerala",
            "postalCode": "695581",
            "addressCountry": "IN",
        },
    ],
    "openingHoursSpecification": [
        {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "09:00",
            "closes": "19:00",
        }
    ],
    "sameAs": [
        "https://craftegon.com",
        "https://wa.me/918606918247",
    ],
}

CATEGORY_NAMES = {
    "business-setup": "Business Setup & Formation",
    "gst-advisory": "GST Advisory & Filings",
    "corporate-governance": "Corporate Governance & MCA Compliance",
    "direct-tax": "Direct Tax & TDS Advisory",
    "brand-protection": "Brand Protection & Intellectual Property",
    "workforce-digital": "Workforce & Digital Infrastructure",
}


def is_excluded(filepath):
    parts = filepath.replace("\\", "/").strip("./").split("/")
    return any(part in EXCLUDE_PARTS for part in parts)


def discover_html_files():
    raw = glob.glob("*.html") + glob.glob("**/*.html", recursive=True)
    normalized = [os.path.normpath(p).replace("\\", "/") for p in raw]
    deduped = list(dict.fromkeys(normalized))
    return sorted(p for p in deduped if not is_excluded(p) and p != "404.html")


def clean_path(filepath):
    norm = filepath.replace("\\", "/")
    if norm.startswith("./"):
        norm = norm[2:]
    if norm == "index.html":
        return "/"
    if norm.endswith("/index.html"):
        return "/" + norm[:-10]
    return "/" + norm


def canonical_path_for(url_path):
    return MIRROR_CANONICAL_MAP.get(url_path, url_path)


def extract_meta(content):
    title_m = re.search(r"<title>(.*?)</title>", content, re.IGNORECASE | re.DOTALL)
    title = html.unescape(title_m.group(1)).strip() if title_m else "CraftEgon Corporate Services"

    desc_m = re.search(
        r'<meta\s+name=["\']description["\']\s+content=["\'](.*?)["\']',
        content,
        re.IGNORECASE | re.DOTALL,
    )
    if not desc_m:
        desc_m = re.search(
            r'<meta\s+content=["\'](.*?)["\']\s+name=["\']description["\']',
            content,
            re.IGNORECASE | re.DOTALL,
        )
    desc = (
        html.unescape(desc_m.group(1)).strip()
        if desc_m
        else "Company incorporation, GST registration, trademark filing, and MCA compliance coordination in India."
    )
    return title, desc


def extract_explicit_service_price(content):
    """
    Strictly read Offer.price from explicit data-service-price="<int>" attribute.
    Never scrape currency symbols or penalty numbers from prose.
    """
    m = re.search(r'data-service-price=["\'](\d+)["\']', content, re.IGNORECASE)
    if not m:
        return None
    val = int(m.group(1))
    return str(val) if val > 0 else None


def _strip_tags(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def extract_faqs_from_html(content):
    faqs = []
    # Pattern 1: Sovereign Telemetry accordion buttons using data-faq-target
    for target_id, btn_body in re.findall(
        r'<button[^>]*data-faq-target=["\']([^"\']+)["\'][^>]*>(.*?)</button>',
        content,
        re.IGNORECASE | re.DOTALL,
    ):
        panel_m = re.search(
            rf'id=["\']{re.escape(target_id)}["\'][^>]*>(.*?)</(?:div|section|p)>',
            content,
            re.IGNORECASE | re.DOTALL,
        )
        if not panel_m:
            continue
        q = _strip_tags(re.sub(r'<span[^>]*data-faq-icon[^>]*>.*?</span>', "", btn_body, flags=re.IGNORECASE | re.DOTALL))
        a = _strip_tags(panel_m.group(1))
        if q and a and len(q) > 5:
            faqs.append({"question": q, "answer": a})

    # Pattern 2: Semantic <details><summary> blocks
    if not faqs:
        for q_raw, a_raw in re.findall(
            r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>",
            content,
            re.IGNORECASE | re.DOTALL,
        ):
            q = _strip_tags(q_raw)
            a = _strip_tags(a_raw)
            if q and a and len(q) > 5:
                faqs.append({"question": q, "answer": a})

    # Pattern 3: Explicit .faq item cards
    if not faqs:
        for q_raw, a_raw in re.findall(
            r'<div[^>]*class=["\'][^"\']*\bfaq\b[^"\']*["\'][^>]*>.*?<h[2-6][^>]*>(.*?)</h[2-6]>.*?<p[^>]*>(.*?)</p>',
            content,
            re.IGNORECASE | re.DOTALL,
        ):
            q = _strip_tags(q_raw)
            a = _strip_tags(a_raw)
            if q and a and len(q) > 5:
                faqs.append({"question": q, "answer": a})

    return faqs[:6]


def build_breadcrumbs(url_path, title):
    segments = [s for s in url_path.strip("/").split("/") if s]
    if not segments:
        return None

    items = [
        {
            "@type": "ListItem",
            "position": 1,
            "name": "Home",
            "item": f"{CANONICAL_DOMAIN}/",
        }
    ]
    current_path = ""
    short_title = title.split("|")[0].strip()

    for idx, seg in enumerate(segments):
        current_path += "/" + seg
        is_last = idx == len(segments) - 1

        if seg in CATEGORY_NAMES:
            seg_name = CATEGORY_NAMES[seg]
        elif seg == "knowledge":
            seg_name = "Knowledge Hub"
        elif is_last:
            seg_name = short_title
        elif seg.endswith(".html"):
            seg_name = seg[:-5].replace("-", " ").title()
        else:
            seg_name = seg.replace("-", " ").title()

        item_url = f"{CANONICAL_DOMAIN}{current_path}"
        if not current_path.endswith(".html") and not current_path.endswith("/"):
            item_url += "/"

        items.append(
            {
                "@type": "ListItem",
                "position": idx + 2,
                "name": seg_name,
                "item": item_url,
            }
        )

    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": items,
    }


def build_service_schema(title, desc, url, price=None):
    schema = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": title.split("|")[0].strip(),
        "serviceType": "Corporate Compliance Coordination",
        "description": desc,
        "url": url,
        "provider": {
            "@type": "ProfessionalService",
            "name": "CraftEgon Corporate Services",
            "legalName": "CraftEgon LLP",
            "url": f"{CANONICAL_DOMAIN}/",
            "logo": f"{CANONICAL_DOMAIN}/assets/images/logo.svg",
            "telephone": "+91-8606918247",
        },
        "areaServed": {
            "@type": "Country",
            "name": "India",
        },
    }
    if price is not None:
        schema["offers"] = {
            "@type": "Offer",
            "price": price,
            "priceCurrency": "INR",
        }
    return schema


def build_faq_schema(faqs):
    if not faqs:
        return None
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f["question"],
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f["answer"],
                },
            }
            for f in faqs
        ],
    }


def strip_legacy_seo(content):
    # First remove existing explicit marker block (non-greedy, marker-bounded).
    marker_pattern = re.compile(
        r"\s*" + re.escape(SEO_START) + r".*?" + re.escape(SEO_END),
        re.DOTALL,
    )
    cleaned = marker_pattern.sub("", content)

    # Remove standalone legacy SEO tags without broad DOTALL comment stripping.
    cleaned = re.sub(r'[ \t]*<link\s+rel=["\']canonical["\'][^>]*>\r?\n?', "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'[ \t]*<meta\s+property=["\']og:[^"\']*["\'][^>]*>\r?\n?', "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r'[ \t]*<meta\s+name=["\']twitter:[^"\']*["\'][^>]*>\r?\n?', "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(
        r'[ \t]*<script\s+type=["\']application/ld\+json["\']>.*?</script>\r?\n?',
        "",
        cleaned,
        flags=re.IGNORECASE | re.DOTALL,
    )
    for label in (
        "Canonical URL",
        "Open Graph / Facebook Meta Tags",
        "Twitter Card Meta Tags",
        "Structured Data (JSON-LD)",
    ):
        cleaned = re.sub(r"[ \t]*<!--\s*" + re.escape(label) + r"\s*-->\r?\n?", "", cleaned)
    return cleaned


def build_seo_block(url_path, title, desc, explicit_price, faqs):
    canon_path = canonical_path_for(url_path)
    canonical_url = f"{CANONICAL_DOMAIN}{canon_path}"
    safe_title = html.escape(title, quote=True)
    safe_desc = html.escape(desc, quote=True)
    og_type = "article" if "/knowledge/" in url_path and url_path != "/knowledge/" else "website"

    schemas = [ORG_SCHEMA]
    if canon_path != "/":
        bc = build_breadcrumbs(canon_path, title)
        if bc:
            schemas.append(bc)

    is_service_page = any(cat in url_path for cat in CATEGORY_NAMES) or any(
        slug in url_path for slug in ("/pvt-ltd.html", "/gst.html", "/trademark.html", "/licenses.html")
    )
    if is_service_page and url_path != "/":
        schemas.append(build_service_schema(title, desc, canonical_url, explicit_price))

    if faqs:
        faq_schema = build_faq_schema(faqs)
        if faq_schema:
            schemas.append(faq_schema)

    lines = [
        f"  {SEO_START}",
        f'  <link rel="canonical" href="{canonical_url}">',
        f'  <meta property="og:site_name" content="CraftEgon Corporate Services">',
        f'  <meta property="og:locale" content="en_IN">',
        f'  <meta property="og:type" content="{og_type}">',
        f'  <meta property="og:url" content="{canonical_url}">',
        f'  <meta property="og:title" content="{safe_title}">',
        f'  <meta property="og:description" content="{safe_desc}">',
        f'  <meta property="og:image" content="{DEFAULT_OG_IMAGE}">',
        f'  <meta property="og:image:type" content="image/jpeg">',
        f'  <meta property="og:image:width" content="1200">',
        f'  <meta property="og:image:height" content="630">',
        f'  <meta property="og:image:alt" content="{safe_title}">',
        f'  <meta name="twitter:card" content="summary_large_image">',
        f'  <meta name="twitter:title" content="{safe_title}">',
        f'  <meta name="twitter:description" content="{safe_desc}">',
        f'  <meta name="twitter:image" content="{DEFAULT_OG_IMAGE}">',
        f'  <meta name="twitter:image:alt" content="{safe_title}">',
    ]
    for schema in schemas:
        payload = json.dumps(schema, indent=2, ensure_ascii=False)
        lines.append(f'  <script type="application/ld+json">\n{payload}\n  </script>')
    lines.append(f"  {SEO_END}")
    return "\n".join(lines)


def process_file(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    if "</head>" not in content.lower():
        print(f"SKIP (no </head>): {filepath}")
        return False

    url_path = clean_path(filepath)
    title, desc = extract_meta(content)
    explicit_price = extract_explicit_service_price(content)
    faqs = extract_faqs_from_html(content)

    seo_block = build_seo_block(url_path, title, desc, explicit_price, faqs)

    # Prefer replacing in-place between explicit markers; otherwise clean & insert before </head>.
    if SEO_START in content and SEO_END in content:
        # Remove any standalone canonical/og/twitter/jsonld outside markers first.
        marker_re = re.compile(re.escape(SEO_START) + r".*?" + re.escape(SEO_END), re.DOTALL)
        placeholder = "__CCS_SEO_PLACEHOLDER__"
        stripped = marker_re.sub(placeholder, content, count=1)
        # Clean stray duplicates outside the placeholder.
        stripped = re.sub(r'[ \t]*<link\s+rel=["\']canonical["\'][^>]*>\r?\n?', "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(r'[ \t]*<meta\s+property=["\']og:[^"\']*["\'][^>]*>\r?\n?', "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(r'[ \t]*<meta\s+name=["\']twitter:[^"\']*["\'][^>]*>\r?\n?', "", stripped, flags=re.IGNORECASE)
        stripped = re.sub(
            r'[ \t]*<script\s+type=["\']application/ld\+json["\']>.*?</script>\r?\n?',
            "",
            stripped,
            flags=re.IGNORECASE | re.DOTALL,
        )
        # If there were any extra duplicate marker pairs, remove them too.
        stripped = marker_re.sub("", stripped)
        new_content = stripped.replace(placeholder, seo_block.lstrip(), 1)
    else:
        cleaned = strip_legacy_seo(content)
        head_close_m = re.search(r"</head>", cleaned, re.IGNORECASE)
        if not head_close_m:
            return False
        idx = head_close_m.start()
        prefix = cleaned[:idx].rstrip()
        suffix = cleaned[idx:]
        new_content = f"{prefix}\n{seo_block}\n{suffix}"

    with open(filepath, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_content)
    return True


def main():
    html_files = discover_html_files()
    count = 0
    for f in html_files:
        if process_file(f):
            count += 1
            print(f"Injected SEO & JSON-LD: {f}")
    print(f"Successfully processed {count} / {len(html_files)} HTML files.")


if __name__ == "__main__":
    main()
