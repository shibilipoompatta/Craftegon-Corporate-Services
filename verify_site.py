# -*- coding: utf-8 -*-
"""
verify_site.py
Sovereign Telemetry (v3) Production Quality Gate Verifier for CraftEgon Corporate Services.
Exits non-zero on ANY failure across budgets, infra, HTML integrity, security, copy, SEO, or JS checks.
"""

import glob
import json
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

EXCLUDE_PARTS = ("node_modules", ".git", ".venv", "docs", "deepseek-harness", "extracted_content")

EXPECTED_HTML_COUNT = 93

CSS_BUDGETS = {
    "assets/css/fonts.css": 4096,
    "assets/css/output.css": 46080,
    "assets/css/theme.css": 18432,
}
CSS_TOTAL_BUDGET = 68608

CORE_JS_FILES = [
    "assets/js/config.js",
    "assets/js/forms.js",
    "assets/js/main.js",
    "assets/js/hud-engine.js",
    "assets/js/analytics.js",
]
CORE_JS_BUDGET = 66560
CALC_JS_BUDGET = 24576
CONSTELLATION_JS_BUDGET = 18432

CDN_REFS = (
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "unpkg.com",
    "cdn.tailwindcss.com",
    "cdnjs.cloudflare.com",
    "jsdelivr",
)

BANNED_COPY = (
    "20% off",
    "10-min callback",
    "guaranteed approval",
    "100% guaranteed",
)

DEAD_LINKS = (
    "/terms-and-conditions.html",
    "/privacy-policy.html",
)

EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U000023F0-\U000023FF"
    "\U00002B50"
    "\U0000FE0F"
    "]+"
)

INLINE_EVENT_RE = re.compile(r"^on[a-z]+$", re.IGNORECASE)


def is_excluded(filepath):
    parts = filepath.replace("\\", "/").strip("./").split("/")
    return any(part in EXCLUDE_PARTS for part in parts)


def discover_html_files():
    raw = glob.glob("*.html") + glob.glob("**/*.html", recursive=True)
    normalized = [os.path.normpath(p).replace("\\", "/") for p in raw]
    deduped = list(dict.fromkeys(normalized))
    return sorted(p for p in deduped if not is_excluded(p) and p != "404.html")


def read_jpeg_size(path):
    with open(path, "rb") as f:
        data = f.read()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i + 3 < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9):
            continue
        if marker in (0xC0, 0xC1, 0xC2):
            if i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return (w, h)
            break
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        i += seg_len
    return None


def strip_js_comments(src):
    # Remove /* ... */ and // ... comments while ignoring string literals.
    out = []
    i = 0
    n = len(src)
    in_str = None
    while i < n:
        ch = src[i]
        nxt = src[i + 1] if i + 1 < n else ""
        if in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(nxt)
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch in ("'", '"', "`"):
            in_str = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and nxt == "*":
            end = src.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        if ch == "/" and nxt == "/":
            end = src.find("\n", i + 2)
            i = n if end == -1 else end
            continue
        out.append(ch)
        i += 1
    return "".join(out)


class PageInspector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.inline_events = []
        self.inline_scripts = []
        self.jsonld_scripts = []
        self.has_header_lcp = False
        self.has_data_lucide = False
        self.meta_og = {}
        self.meta_twitter = {}
        self.canonicals = []
        self.hrefs = []
        self.body_chunks = []

        self._in_head = False
        self._in_body = False
        self._in_header = False
        self._header_depth = 0
        self._skip_text_depth = 0
        self._in_script = False
        self._script_type = ""
        self._script_src = None
        self._script_buf = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        attr_map = {}
        for k, v in attrs:
            kl = k.lower()
            attr_map[kl] = "" if v is None else v
            if INLINE_EVENT_RE.match(kl):
                self.inline_events.append(f"<{t} {kl}=...>")
            if kl == "data-lucide":
                self.has_data_lucide = True

        if "id" in attr_map and attr_map["id"]:
            self.ids.append(attr_map["id"])

        if t == "head":
            self._in_head = True
        elif t == "body":
            self._in_body = True
        elif t == "header":
            self._in_header = True
            self._header_depth += 1
        elif t == "img" and self._in_header and attr_map.get("data-lcp") == "true":
            self.has_header_lcp = True
        elif t == "link" and attr_map.get("rel", "").lower() == "canonical":
            self.canonicals.append(attr_map.get("href", ""))
        elif t == "meta":
            prop = attr_map.get("property", "").lower()
            name = attr_map.get("name", "").lower()
            val = attr_map.get("content", "")
            if prop.startswith("og:"):
                self.meta_og[prop] = val
            if name.startswith("twitter:"):
                self.meta_twitter[name] = val
        elif t == "a" and "href" in attr_map:
            self.hrefs.append(attr_map["href"])
        elif t == "script":
            self._in_script = True
            self._script_type = attr_map.get("type", "").strip().lower()
            self._script_src = attr_map.get("src")
            self._script_buf = []
            self._skip_text_depth += 1
        elif t in ("style", "noscript"):
            self._skip_text_depth += 1

    def handle_endtag(self, tag):
        t = tag.lower()
        if t == "head":
            self._in_head = False
        elif t == "body":
            self._in_body = False
        elif t == "header" and self._header_depth > 0:
            self._header_depth -= 1
            if self._header_depth == 0:
                self._in_header = False
        elif t == "script" and self._in_script:
            payload = "".join(self._script_buf).strip()
            if self._script_type == "application/ld+json":
                self.jsonld_scripts.append(payload)
            elif not self._script_src:
                self.inline_scripts.append(payload[:80] if payload else "(empty inline script)")
            self._in_script = False
            self._script_type = ""
            self._script_src = None
            self._script_buf = []
            if self._skip_text_depth > 0:
                self._skip_text_depth -= 1
        elif t in ("style", "noscript") and self._skip_text_depth > 0:
            self._skip_text_depth -= 1

    def handle_data(self, data):
        if self._in_script:
            self._script_buf.append(data)
        elif self._in_body and self._skip_text_depth == 0:
            self.body_chunks.append(data)


def main():
    results = []
    failed = False

    def record(gate, ok, metric, detail=""):
        nonlocal failed
        results.append((gate, ok, metric, detail))
        if not ok:
            failed = True

    # 1. HTML Discovery Budget
    html_files = discover_html_files()
    record(
        "HTML File Count",
        len(html_files) == EXPECTED_HTML_COUNT,
        f"{len(html_files)} / {EXPECTED_HTML_COUNT}",
        "" if len(html_files) == EXPECTED_HTML_COUNT else f"Expected exact {EXPECTED_HTML_COUNT} deduplicated HTML files",
    )

    # 2. CSS Byte Budgets
    css_total = 0
    for path, limit in CSS_BUDGETS.items():
        if not os.path.isfile(path):
            record(f"CSS: {path}", False, "MISSING", "File not found")
            continue
        size = os.path.getsize(path)
        css_total += size
        record(f"CSS: {os.path.basename(path)}", size <= limit, f"{size} B / {limit} B")
    record("CSS Total Budget", css_total <= CSS_TOTAL_BUDGET, f"{css_total} B / {CSS_TOTAL_BUDGET} B")

    # 3. JS Byte Budgets
    core_total = 0
    core_missing = []
    for path in CORE_JS_FILES:
        if not os.path.isfile(path):
            core_missing.append(path)
        else:
            core_total += os.path.getsize(path)
    record(
        "JS: Core Bundle (5 files)",
        (not core_missing) and core_total <= CORE_JS_BUDGET,
        f"{core_total} B / {CORE_JS_BUDGET} B",
        "" if not core_missing else f"Missing: {', '.join(core_missing)}",
    )

    for label, path, limit in (
        ("JS: calculator.js", "assets/js/calculator.js", CALC_JS_BUDGET),
        ("JS: constellation.js", "assets/js/constellation.js", CONSTELLATION_JS_BUDGET),
    ):
        if not os.path.isfile(path):
            record(label, False, "MISSING", "File not found")
        else:
            size = os.path.getsize(path)
            record(label, size <= limit, f"{size} B / {limit} B")

    # 4. Infrastructure Files
    if os.path.isfile("_headers"):
        hdr = open("_headers", encoding="utf-8").read()
        has_csp = "Content-Security-Policy" in hdr and "script-src 'self'" in hdr
        has_hsts = "Strict-Transport-Security" in hdr
        has_xcto = "X-Content-Type-Options" in hdr
        ok_hdr = has_csp and has_hsts and has_xcto
        missing_h = [k for k, v in (("CSP script-src 'self'", has_csp), ("HSTS", has_hsts), ("X-Content-Type-Options", has_xcto)) if not v]
        record("Infra: _headers", ok_hdr, "OK" if ok_hdr else "INVALID", "" if ok_hdr else "Missing: " + ", ".join(missing_h))
    else:
        record("Infra: _headers", False, "MISSING")

    if os.path.isfile("_redirects"):
        red = open("_redirects", encoding="utf-8").read()
        req_blocks = ("/api/*", "/admin/*", "/portal/*", "/.env*", "/.git*")
        bad_blocks = []
        for pat in req_blocks:
            found = any(line.strip().startswith(pat) and line.strip().endswith("404") for line in red.splitlines())
            if not found:
                bad_blocks.append(pat)
        if "/404.html" in red and not os.path.isfile("404.html"):
            bad_blocks.append("/404.html target missing")
        record("Infra: _redirects", not bad_blocks, f"{len(req_blocks) - len(bad_blocks)}/{len(req_blocks)} 404 rules + 404.html", "" if not bad_blocks else "Missing: " + ", ".join(bad_blocks))
    else:
        record("Infra: _redirects", False, "MISSING")

    logo_ok = os.path.isfile("assets/images/logo.svg") and os.path.getsize("assets/images/logo.svg") > 0
    record("Asset: logo.svg", logo_ok, f"{os.path.getsize('assets/images/logo.svg')} B" if logo_ok else "MISSING")

    og_path = "assets/images/og-image.jpg"
    if os.path.isfile(og_path):
        og_size = os.path.getsize(og_path)
        dims = read_jpeg_size(og_path)
        og_ok = dims == (1200, 630) and og_size < 160 * 1024
        record("Asset: og-image.jpg", og_ok, f"{dims[0]}x{dims[1]} {og_size} B" if dims else f"BAD JPEG {og_size} B", "" if og_ok else "Require 1200x630 JPEG < 163840 B")
    else:
        record("Asset: og-image.jpg", False, "MISSING")

    for jp in ("data/command-index.json", "data/compliance-graph.json", "data/craftegon-knowledge-hub.json"):
        if not os.path.isfile(jp):
            record(f"Data: {os.path.basename(jp)}", False, "MISSING")
        else:
            try:
                data = json.load(open(jp, encoding="utf-8"))
                count = len(data) if isinstance(data, list) else len(data.keys())
                record(f"Data: {os.path.basename(jp)}", True, f"Valid JSON ({count} top-level)")
            except Exception as ex:
                record(f"Data: {os.path.basename(jp)}", False, "INVALID JSON", str(ex))

    if os.path.isfile("data/services.json"):
        try:
            sdata = json.load(open("data/services.json", encoding="utf-8"))
            entries = sdata.get("services", []) if isinstance(sdata, dict) else sdata
            with_tier = sum(1 for x in entries if isinstance(x, dict) and x.get("tier") in (1, 2, 3))
            with_faqs = sum(1 for x in entries if isinstance(x, dict) and len(x.get("faqs") or []) >= 3)
            with_dl = sum(1 for x in entries if isinstance(x, dict) and len(x.get("post_registration_deadlines") or []) >= 3)
            ok_s = len(entries) == 60 and with_tier == 60 and with_faqs == 60 and with_dl == 60
            record("Data: services.json", ok_s, f"{len(entries)} entries, tier={with_tier}, faqs={with_faqs}, dl={with_dl}", "" if ok_s else "Expected 60 fully enriched services")
        except Exception as ex:
            record("Data: services.json", False, "INVALID JSON", str(ex))
    else:
        record("Data: services.json", False, "MISSING")

    if os.path.isfile("data/service-content.json"):
        try:
            cdata = json.load(open("data/service-content.json", encoding="utf-8")).get("content", {})
            record("Data: service-content.json", len(cdata) == 60, f"{len(cdata)} narratives")
        except Exception as ex:
            record("Data: service-content.json", False, "INVALID JSON", str(ex))
    else:
        record("Data: service-content.json", False, "MISSING")

    if os.path.isfile("data/service-fees.json"):
        try:
            fdata = json.load(open("data/service-fees.json", encoding="utf-8"))
            frows = fdata.get("services", []) if isinstance(fdata, dict) else []
            stamp_cnt = sum(1 for x in frows if x.get("stamp"))
            record("Data: service-fees.json", len(frows) == 60 and stamp_cnt == 10, f"{len(frows)} services, {stamp_cnt} stamp-eligible")
        except Exception as ex:
            record("Data: service-fees.json", False, "INVALID JSON", str(ex))
    else:
        record("Data: service-fees.json", False, "MISSING")

    # 5. Per-HTML Page Audit
    issues = {
        "dup_head_close": [],
        "missing_lcp": [],
        "dup_ids": [],
        "inline_scripts": [],
        "inline_events": [],
        "cdn_refs": [],
        "data_lucide": [],
        "em_en_dashes": [],
        "emojis": [],
        "banned_copy": [],
        "dead_links": [],
        "missing_seo": [],
        "bad_jsonld": [],
    }
    total_jsonld = 0

    for fp in html_files:
        raw = open(fp, encoding="utf-8").read()

        head_closes = len(re.findall(r"</head>", raw, re.IGNORECASE))
        if head_closes != 1:
            issues["dup_head_close"].append(f"{fp} ({head_closes})")

        low_raw = raw.lower()
        for cdn in CDN_REFS:
            if cdn in low_raw:
                issues["cdn_refs"].append(f"{fp} ({cdn})")
                break

        insp = PageInspector()
        insp.feed(raw)

        if not insp.has_header_lcp:
            issues["missing_lcp"].append(fp)

        dup_id_list = [k for k, v in Counter(insp.ids).items() if v > 1]
        if dup_id_list:
            issues["dup_ids"].append(f"{fp}: {dup_id_list[:3]}")

        if insp.inline_scripts:
            issues["inline_scripts"].append(f"{fp}: {len(insp.inline_scripts)}")

        if insp.inline_events:
            issues["inline_events"].append(f"{fp}: {insp.inline_events[:3]}")

        if insp.has_data_lucide:
            issues["data_lucide"].append(fp)

        body_text = " ".join(insp.body_chunks)
        if "\u2014" in body_text or "\u2013" in body_text:
            em_cnt = body_text.count("\u2014")
            en_cnt = body_text.count("\u2013")
            issues["em_en_dashes"].append(f"{fp} (em={em_cnt}, en={en_cnt})")

        em_m = EMOJI_RE.findall(body_text)
        if em_m:
            issues["emojis"].append(f"{fp} ({len(em_m)} hit)")

        body_low = body_text.lower()
        for phrase in BANNED_COPY:
            if phrase in body_low:
                issues["banned_copy"].append(f"{fp} ('{phrase}')")

        for href in insp.hrefs:
            for dead in DEAD_LINKS:
                if dead in href:
                    issues["dead_links"].append(f"{fp} ({href})")

        seo_miss = []
        if not insp.canonicals or not insp.canonicals[0].startswith("https://corporateservices.craftegon.com"):
            seo_miss.append("canonical")
        for req_og in ("og:title", "og:description", "og:url", "og:image"):
            if not insp.meta_og.get(req_og):
                seo_miss.append(req_og)
        if "?v=3" not in insp.meta_og.get("og:image", ""):
            seo_miss.append("og:image?v=3")
        for req_tw in ("twitter:card", "twitter:title", "twitter:image"):
            if not insp.meta_twitter.get(req_tw):
                seo_miss.append(req_tw)
        if seo_miss:
            issues["missing_seo"].append(f"{fp}: {','.join(seo_miss)}")

        if not insp.jsonld_scripts:
            issues["bad_jsonld"].append(f"{fp}: none")
        else:
            for idx, payload in enumerate(insp.jsonld_scripts):
                try:
                    obj = json.loads(payload)
                    total_jsonld += 1
                    if not isinstance(obj, dict) or ("@type" not in obj and "@graph" not in obj):
                        issues["bad_jsonld"].append(f"{fp} #{idx}: missing @type")
                except Exception as ex:
                    issues["bad_jsonld"].append(f"{fp} #{idx}: {ex}")

    gate_labels = {
        "dup_head_close": "HTML: Single </head>",
        "missing_lcp": "HTML: Header data-lcp='true'",
        "dup_ids": "HTML: Zero Duplicate IDs",
        "inline_scripts": "CSP: Zero Inline <script>",
        "inline_events": "CSP: Zero Inline on*= Attrs",
        "cdn_refs": "Perf: Zero External CDNs",
        "data_lucide": "Icons: Zero data-lucide",
        "em_en_dashes": "Copy: Zero Em/En Dashes",
        "emojis": "Copy: Zero Emojis",
        "banned_copy": "Copy: Zero Banned Hype",
        "dead_links": "Links: Zero Dead Legal URLs",
        "missing_seo": "SEO: OG/Twitter/Canonical ?v=3",
        "bad_jsonld": f"SEO: Valid JSON-LD ({total_jsonld} blocks)",
    }
    for key, label in gate_labels.items():
        errs = issues[key]
        record(
            label,
            len(errs) == 0,
            f"0 issues" if not errs else f"{len(errs)} page(s)",
            "; ".join(errs[:4]),
        )

    # 6. JS Alert Check
    alert_hits = []
    for jp in sorted(glob.glob("assets/js/*.js")):
        raw_js = open(jp, encoding="utf-8").read()
        code_only = strip_js_comments(raw_js)
        if re.search(r"\balert\s*\(", code_only):
            alert_hits.append(jp)
    record("JS: Zero alert() Calls", not alert_hits, "0 hits" if not alert_hits else f"{len(alert_hits)} file(s)", ", ".join(alert_hits))

    # 7. Sitemap & Robots
    if os.path.isfile("sitemap.xml"):
        try:
            tree = ET.parse("sitemap.xml")
            locs = [el.text for el in tree.getroot().iter() if el.tag.endswith("loc") and el.text]
            dup_locs = len(locs) - len(set(locs))
            ok_sm = len(locs) >= 40 and dup_locs == 0
            record("SEO: sitemap.xml", ok_sm, f"{len(locs)} URLs ({dup_locs} dupes)", "" if ok_sm else "Check count/dupes")
        except Exception as ex:
            record("SEO: sitemap.xml", False, "XML ERROR", str(ex))
    else:
        record("SEO: sitemap.xml", False, "MISSING")

    if os.path.isfile("robots.txt"):
        rtxt = open("robots.txt", encoding="utf-8").read()
        ok_rb = "Sitemap: https://corporateservices.craftegon.com/sitemap.xml" in rtxt
        record("SEO: robots.txt", ok_rb, "OK" if ok_rb else "MISSING SITEMAP REF")
    else:
        record("SEO: robots.txt", False, "MISSING")

    # Summary Table
    print("=" * 94)
    print(f"{'GATE':<36} | {'STATUS':<6} | {'METRIC':<26} | DETAILS")
    print("-" * 94)
    for gate, ok, metric, detail in results:
        status = "PASS" if ok else "FAIL"
        det = (detail[:60] + "...") if len(detail) > 63 else detail
        print(f"{gate:<36} | {status:<6} | {metric:<26} | {det}")
    print("=" * 94)

    passed_cnt = sum(1 for _, ok, _, _ in results if ok)
    print(f"RESULT: {passed_cnt}/{len(results)} gates passed.")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
