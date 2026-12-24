# -*- coding: utf-8 -*-
"""
build_sitemap.py
Crawls all deduplicated production HTML pages in CraftEgon Corporate Services
and generates valid UTF-8 (no BOM) sitemap.xml and robots.txt files using
canonical URLs without duplicate legal mirror entries.
"""

import glob
import os
from datetime import datetime
from xml.sax.saxutils import escape as xml_escape

CANONICAL_DOMAIN = "https://corporateservices.craftegon.com"
EXCLUDE_PARTS = ("node_modules", ".git", ".venv", "docs", "deepseek-harness", "extracted_content")

# Directory mirror pages that canonicalize to their root .html counterparts.
MIRROR_CANONICAL_MAP = {
    "/about/": "/about.html",
    "/privacy/": "/privacy.html",
    "/terms/": "/terms.html",
    "/data-policy/": "/data-policy.html",
}

PAGE_RULES = {
    "/": {"priority": "1.0", "changefreq": "daily"},
    "/business-setup/": {"priority": "0.9", "changefreq": "weekly"},
    "/gst-advisory/": {"priority": "0.9", "changefreq": "weekly"},
    "/corporate-governance/": {"priority": "0.9", "changefreq": "weekly"},
    "/direct-tax/": {"priority": "0.9", "changefreq": "weekly"},
    "/brand-protection/": {"priority": "0.9", "changefreq": "weekly"},
    "/workforce-digital/": {"priority": "0.9", "changefreq": "weekly"},
    "/knowledge/": {"priority": "0.9", "changefreq": "weekly"},
    "/gst.html": {"priority": "0.85", "changefreq": "weekly"},
    "/pvt-ltd.html": {"priority": "0.85", "changefreq": "weekly"},
    "/trademark.html": {"priority": "0.85", "changefreq": "weekly"},
    "/licenses.html": {"priority": "0.85", "changefreq": "weekly"},
    "/experts.html": {"priority": "0.8", "changefreq": "weekly"},
    "/about.html": {"priority": "0.7", "changefreq": "monthly"},
    "/contact.html": {"priority": "0.7", "changefreq": "monthly"},
    "/terms.html": {"priority": "0.5", "changefreq": "monthly"},
    "/privacy.html": {"priority": "0.5", "changefreq": "monthly"},
    "/data-policy.html": {"priority": "0.5", "changefreq": "monthly"},
}


def is_excluded(filepath):
    parts = filepath.replace("\\", "/").strip("./").split("/")
    return any(part in EXCLUDE_PARTS for part in parts)


def discover_html_files():
    raw = glob.glob("*.html") + glob.glob("**/*.html", recursive=True)
    normalized = [os.path.normpath(p).replace("\\", "/") for p in raw]
    deduped = list(dict.fromkeys(normalized))
    return sorted(p for p in deduped if not is_excluded(p) and p != "404.html")


def clean_url_path(filepath):
    normalized = filepath.replace("\\", "/")
    if normalized.startswith("./"):
        normalized = normalized[2:]
    if normalized == "index.html":
        return "/"
    if normalized.endswith("/index.html"):
        return "/" + normalized[:-10]
    return "/" + normalized


def get_priority_and_freq(url_path):
    if url_path in PAGE_RULES:
        return PAGE_RULES[url_path]
    if "/knowledge/" in url_path:
        return {"priority": "0.8", "changefreq": "weekly"}
    if any(
        hub in url_path
        for hub in (
            "/business-setup/",
            "/gst-advisory/",
            "/corporate-governance/",
            "/direct-tax/",
            "/brand-protection/",
            "/workforce-digital/",
        )
    ):
        return {"priority": "0.8", "changefreq": "weekly"}
    return {"priority": "0.6", "changefreq": "monthly"}


def generate_sitemap():
    print("Generating sitemap.xml...")
    html_files = discover_html_files()
    unique_urls = {}
    today_str = datetime.now().strftime("%Y-%m-%d")

    for filepath in html_files:
        raw_path = clean_url_path(filepath)
        canon_path = MIRROR_CANONICAL_MAP.get(raw_path, raw_path)
        full_url = f"{CANONICAL_DOMAIN}{canon_path}"

        try:
            mod_date = datetime.fromtimestamp(os.path.getmtime(filepath)).strftime("%Y-%m-%d")
        except OSError:
            mod_date = today_str

        # If a mirror maps to an already-recorded canonical URL, keep the newer lastmod.
        if full_url in unique_urls:
            if mod_date > unique_urls[full_url]["lastmod"]:
                unique_urls[full_url]["lastmod"] = mod_date
            continue

        rule = get_priority_and_freq(canon_path)
        unique_urls[full_url] = {
            "lastmod": mod_date,
            "changefreq": rule["changefreq"],
            "priority": rule["priority"],
        }

    sorted_urls = sorted(
        unique_urls.items(),
        key=lambda item: (-float(item[1]["priority"]), item[0]),
    )

    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, meta in sorted_urls:
        xml_lines.append("  <url>")
        xml_lines.append(f"    <loc>{xml_escape(loc)}</loc>")
        xml_lines.append(f"    <lastmod>{meta['lastmod']}</lastmod>")
        xml_lines.append(f"    <changefreq>{meta['changefreq']}</changefreq>")
        xml_lines.append(f"    <priority>{meta['priority']}</priority>")
        xml_lines.append("  </url>")
    xml_lines.append("</urlset>")

    sitemap_content = "\n".join(xml_lines) + "\n"
    with open("sitemap.xml", "w", encoding="utf-8", newline="\n") as f:
        f.write(sitemap_content)
    print(f"Generated sitemap.xml with {len(sorted_urls)} canonical URLs (from {len(html_files)} HTML files).")


def generate_robots():
    print("Generating robots.txt...")
    robots_content = (
        "# Robots.txt for CraftEgon Corporate Services\n"
        f"# {CANONICAL_DOMAIN}/\n\n"
        "User-agent: *\n"
        "Allow: /\n\n"
        "# Sitemaps\n"
        f"Sitemap: {CANONICAL_DOMAIN}/sitemap.xml\n"
    )
    with open("robots.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(robots_content)
    print("Generated robots.txt successfully.")


if __name__ == "__main__":
    generate_sitemap()
    generate_robots()
