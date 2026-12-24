# -*- coding: utf-8 -*-
"""
scripts/verify_hud.py
Zero-external-dependency headless Chrome CDP verifier for CraftEgon Sovereign Telemetry (v3).
Uses Python stdlib only (socket/hashlib/base64/struct/json/urllib/http.server/subprocess).
"""

import base64
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.request

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOT_DIR = os.environ.get(
    "CCS_SCREENSHOT_DIR",
    r"C:\Users\shibi\.gemini\antigravity\brain\7a04e617-81b7-4efa-a4bb-c6461e05df7a\scratch\v31_screenshots",
)

def load_security_headers():
    headers = []
    p = os.path.join(REPO_ROOT, "_headers")
    if not os.path.isfile(p):
        return headers
    in_global = False
    for raw in open(p, encoding="utf-8"):
        line = raw.rstrip("\r\n")
        if line.strip() == "/*":
            in_global = True
            continue
        if in_global:
            if line and not line.startswith((" ", "\t")):
                break
            if ":" in line:
                k, v = line.strip().split(":", 1)
                if k.strip().lower() != "strict-transport-security":
                    headers.append((k.strip(), v.strip()))
    return headers

SECURITY_HEADERS = load_security_headers()

ROUTES = [
    "/",
    "/contact.html",
    "/experts.html",
    "/business-setup/",
    "/business-setup/private-limited-company-incorporation/",
    "/business-setup/one-person-company-registration/",
    "/workforce-digital/posh-policy-icc-setup/",
    "/knowledge/pvt-ltd-incorporation-guide.html",
    "/about.html",
]

VIEWPORTS = [
    (320, 568),
    (375, 812),
    (768, 1024),
    (1024, 768),
    (1440, 900),
]

BROWSER_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def find_browser():
    for path in BROWSER_CANDIDATES:
        if os.path.isfile(path):
            return path
    return None


def find_free_port(preferred=None):
    if preferred is not None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", preferred))
                return preferred
            except OSError:
                pass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".woff2": "font/woff2",
        ".svg": "image/svg+xml",
        ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }

    def end_headers(self):
        for k, v in SECURITY_HEADERS:
            self.send_header(k, v)
        super().end_headers()

    def log_message(self, format, *args):
        pass


def start_static_server():
    port = find_free_port(4173)
    handler = functools.partial(QuietHandler, directory=REPO_ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


class MinimalWebSocket:
    """Pure stdlib RFC 6455 WebSocket client for localhost CDP."""

    def __init__(self, ws_url, timeout=15.0):
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path += "?" + parsed.query

        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._buf = bytearray()

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(handshake.encode("ascii"))

        header_end = -1
        while header_end == -1:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("WebSocket handshake closed prematurely")
            self._buf.extend(chunk)
            header_end = self._buf.find(b"\r\n\r\n")

        header_bytes = bytes(self._buf[:header_end])
        del self._buf[: header_end + 4]
        status_line = header_bytes.split(b"\r\n", 1)[0].decode("latin-1")
        if "101" not in status_line:
            raise ConnectionError(f"WebSocket upgrade failed: {status_line}")

        expected_accept = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
        ).decode("ascii")
        if expected_accept.lower() not in header_bytes.decode("latin-1").lower():
            raise ConnectionError("Invalid Sec-WebSocket-Accept header")

    def _read_exact(self, n):
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("WebSocket connection closed while reading")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _send_frame(self, opcode, payload=b""):
        mask = os.urandom(4)
        first = 0x80 | (opcode & 0x0F)
        length = len(payload)
        if length < 126:
            header = struct.pack("!BB", first, 0x80 | length)
        elif length < 65536:
            header = struct.pack("!BBH", first, 0x80 | 126, length)
        else:
            header = struct.pack("!BBQ", first, 0x80 | 127, length)
        masked = bytes(payload[i] ^ mask[i & 3] for i in range(length))
        self.sock.sendall(header + mask + masked)

    def send_text(self, text):
        self._send_frame(0x1, text.encode("utf-8"))

    def recv_text(self):
        message_chunks = []
        message_opcode = None
        while True:
            b0, b1 = self._read_exact(2)
            fin = (b0 & 0x80) != 0
            opcode = b0 & 0x0F
            masked = (b1 & 0x80) != 0
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask = self._read_exact(4) if masked else None
            payload = self._read_exact(length)
            if masked:
                payload = bytes(payload[i] ^ mask[i & 3] for i in range(length))

            if opcode == 0x8:  # close
                raise ConnectionError("WebSocket closed by remote")
            if opcode == 0x9:  # ping
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:  # pong
                continue

            if opcode != 0x0:
                message_opcode = opcode
            message_chunks.append(payload)
            if fin:
                if message_opcode == 0x1:
                    return b"".join(message_chunks).decode("utf-8")
                message_chunks.clear()
                message_opcode = None

    def close(self):
        try:
            self._send_frame(0x8, b"")
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


class CDPClient:
    def __init__(self, ws_url):
        self.ws = MinimalWebSocket(ws_url, timeout=20.0)
        self._seq = 0
        self.events = []

    def call(self, method, params=None):
        self._seq += 1
        req_id = self._seq
        msg = {"id": req_id, "method": method}
        if params:
            msg["params"] = params
        self.ws.send_text(json.dumps(msg))
        while True:
            raw = self.ws.recv_text()
            data = json.loads(raw)
            if "id" in data and data["id"] == req_id:
                if "error" in data:
                    raise RuntimeError(f"CDP error in {method}: {data['error']}")
                return data.get("result", {})
            self.events.append(data)

    def pump_events(self, wait_s=0.15):
        deadline = time.time() + wait_s
        orig_timeout = self.ws.sock.gettimeout()
        try:
            while time.time() < deadline:
                rem = max(0.02, deadline - time.time())
                self.ws.sock.settimeout(rem)
                try:
                    raw = self.ws.recv_text()
                    self.events.append(json.loads(raw))
                except socket.timeout:
                    break
        finally:
            self.ws.sock.settimeout(orig_timeout)

    def eval_js(self, expr, await_promise=True):
        res = self.call(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
        )
        if "exceptionDetails" in res:
            exc = res["exceptionDetails"]
            raise RuntimeError(f"JS exception: {exc.get('text')} {exc.get('exception', {}).get('description', '')}")
        return res.get("result", {}).get("value")

    def set_viewport(self, width, height, mobile=False):
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": mobile,
            },
        )

    def navigate(self, url, wait_after=0.55):
        self.call("Page.navigate", {"url": url})
        # Wait for document.readyState === 'complete'
        deadline = time.time() + 12.0
        while time.time() < deadline:
            try:
                state = self.eval_js("document.readyState", await_promise=False)
                if state == "complete":
                    break
            except Exception:
                pass
            time.sleep(0.1)
        self.pump_events(wait_after)

    def screenshot(self, filename):
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        res = self.call("Page.captureScreenshot", {"format": "png"})
        data = base64.b64decode(res["data"])
        out_path = os.path.join(SCREENSHOT_DIR, filename)
        with open(out_path, "wb") as f:
            f.write(data)
        return out_path

    def close(self):
        self.ws.close()


# ---------- Token Parity & WCAG Contrast Checks ----------

def parse_css_polarity_blocks(tokens_path):
    text = open(tokens_path, encoding="utf-8").read()
    # Strip CSS comments
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)

    def extract_vars(selector_regex):
        m = re.search(selector_regex + r"\s*\{([^}]*)\}", text, re.DOTALL)
        if not m:
            return {}
        block = m.group(1)
        vars_map = {}
        for k, v in re.findall(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);", block):
            vars_map[k.strip()] = v.strip()
        return vars_map

    deck = extract_vars(r'(?::root,\s*)?\[data-polarity="deck"\]')
    gazette = extract_vars(r'\[data-polarity="gazette"\]')
    return deck, gazette


def parse_hex_color(val):
    val = val.strip()
    m = re.match(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$", val)
    if not m:
        return None
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def relative_luminance(rgb):
    def chan(c):
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast_ratio(c1, c2):
    l1 = relative_luminance(c1)
    l2 = relative_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def run_static_token_checks(record):
    tokens_path = os.path.join(REPO_ROOT, "assets", "css", "tokens.css")
    if not os.path.isfile(tokens_path):
        record("tokens.css exists", False, "Missing assets/css/tokens.css")
        return

    deck, gazette = parse_css_polarity_blocks(tokens_path)
    missing_in_gazette = sorted(set(deck.keys()) - set(gazette.keys()))
    missing_in_deck = sorted(set(gazette.keys()) - set(deck.keys()))
    parity_ok = bool(deck) and bool(gazette) and not missing_in_gazette and not missing_in_deck
    record(
        "Token Parity (deck <-> gazette)",
        parity_ok,
        f"deck={len(deck)} vars, gazette={len(gazette)} vars"
        + (f"; missing in gazette={missing_in_gazette}" if missing_in_gazette else "")
        + (f"; missing in deck={missing_in_deck}" if missing_in_deck else ""),
    )

    for pol_name, tokens in (("deck", deck), ("gazette", gazette)):
        surfaces = ["bg-void", "bg-surface", "bg-elevated"]
        surface_rgbs = {s: parse_hex_color(tokens.get(f"--{s}", "")) for s in surfaces}

        text_pairs = [
            ("--ink-primary", 4.5),
            ("--ink-secondary", 4.5),
            ("--ink-muted", 4.5),
            ("--ink-error", 4.5),
            ("--status-live-ink", 4.5),
            ("--accent-ice", 4.5),
            ("--accent-brass", 4.5),
        ]
        ui_pairs = [
            ("--border-control", 3.0),
            ("--status-live-dot", 3.0),
        ]

        failures = []
        min_text = 99.0
        min_ui = 99.0

        for var, req in text_pairs:
            fg = parse_hex_color(tokens.get(var, ""))
            if not fg:
                failures.append(f"{var} unparseable")
                continue
            for sname, bg in surface_rgbs.items():
                if not bg:
                    continue
                cr = contrast_ratio(fg, bg)
                min_text = min(min_text, cr)
                if cr < req:
                    failures.append(f"{var} on --{sname}: {cr:.2f}:1 < {req}:1")

        # CTA button ink on CTA button bg
        cta_fg = parse_hex_color(tokens.get("--btn-primary-ink", ""))
        cta_bg = parse_hex_color(tokens.get("--btn-primary-bg", ""))
        if cta_fg and cta_bg:
            cta_cr = contrast_ratio(cta_fg, cta_bg)
            min_text = min(min_text, cta_cr)
            if cta_cr < 4.5:
                failures.append(f"CTA ink/bg: {cta_cr:.2f}:1 < 4.5:1")
        else:
            failures.append("CTA tokens unparseable")

        for var, req in ui_pairs:
            fg = parse_hex_color(tokens.get(var, ""))
            if not fg:
                failures.append(f"{var} unparseable")
                continue
            for sname, bg in surface_rgbs.items():
                if not bg:
                    continue
                cr = contrast_ratio(fg, bg)
                min_ui = min(min_ui, cr)
                if cr < req:
                    failures.append(f"{var} on --{sname}: {cr:.2f}:1 < {req}:1")

        record(
            f"WCAG Contrast ({pol_name})",
            not failures,
            f"minText={min_text:.2f}:1, minUI={min_ui:.2f}:1"
            + (f" | {'; '.join(failures)}" if failures else ""),
        )


def collect_error_summary(events, origin):
    console_errors = []
    page_errors = []
    http_errors = []
    csp_violations = []

    for ev in events:
        method = ev.get("method", "")
        params = ev.get("params", {})

        if method == "Runtime.consoleAPICalled" and params.get("type") == "error":
            args = [str(a.get("value", a.get("description", ""))) for a in params.get("args", [])]
            txt = " ".join(args)
            console_errors.append(txt)
            if "content security policy" in txt.lower() or "refused to" in txt.lower():
                csp_violations.append(txt)

        elif method == "Runtime.exceptionThrown":
            desc = params.get("exceptionDetails", {}).get("text", "Exception")
            page_errors.append(desc)

        elif method == "Log.entryAdded":
            entry = params.get("entry", {})
            if entry.get("level") == "error":
                txt = entry.get("text", "")
                if "content security policy" in txt.lower() or "refused to" in txt.lower():
                    csp_violations.append(txt)
                if entry.get("source") == "network":
                    url = entry.get("url", "")
                    if url.startswith(origin):
                        console_errors.append(f"network: {txt} ({url})")

        elif method == "Network.responseReceived":
            resp = params.get("response", {})
            url = resp.get("url", "")
            status = resp.get("status", 200)
            if status >= 400 and url.startswith(origin):
                http_errors.append(f"{status} {url}")

    return console_errors, page_errors, http_errors, csp_violations


def main():
    results = []

    def record(name, ok, detail=""):
        results.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    # 1. Static Token Parity & WCAG Luminance Checks
    run_static_token_checks(record)

    # 2. Browser + Static Server Setup
    browser = find_browser()
    if not browser:
        record("Browser Binary", False, "Neither Chrome nor Edge found")
        print(json.dumps({"results": results, "passed": False}, indent=2))
        sys.exit(1)

    httpd, port = start_static_server()
    origin = f"http://127.0.0.1:{port}"
    cdp_port = find_free_port()
    user_data_dir = tempfile.mkdtemp(prefix="ccs_cdp_")
    proc = None
    cdp = None

    try:
        args = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-extensions",
            "--disable-background-networking",
            f"--remote-debugging-port={cdp_port}",
            f"--user-data-dir={user_data_dir}",
            "about:blank",
        ]
        proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Wait for DevTools target endpoint
        ws_url = None
        deadline = time.time() + 12.0
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{cdp_port}/json/list", timeout=1.5) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                page_targets = [t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
                if page_targets:
                    ws_url = page_targets[0]["webSocketDebuggerUrl"]
                    break
            except Exception:
                time.sleep(0.2)

        if not ws_url:
            raise RuntimeError("Timed out waiting for headless browser CDP endpoint")

        cdp = CDPClient(ws_url)
        cdp.call("Page.enable")
        cdp.call("Runtime.enable")
        cdp.call("Network.enable")
        cdp.call("Log.enable")

        # 3. Cross-Route x Viewport Sweep (Overflow, Nav Wrapping, Fonts, Screenshots)
        overflow_failures = []
        nav_wrap_failures = []
        fonts_checked = False
        wa_overlap_checked = False

        for route in ROUTES:
            url = origin + route
            for vw, vh in VIEWPORTS:
                cdp.set_viewport(vw, vh, mobile=(vw < 768))
                cdp.navigate(url, wait_after=0.35 if vw != 1440 else 0.55)

                overflow = cdp.eval_js("document.documentElement.scrollWidth - window.innerWidth", await_promise=False)
                if overflow is None or overflow > 0:
                    overflow_failures.append(f"{route}@{vw}x{vh} (+{overflow}px)")

                if vw == 320 and route == "/":
                    clip_chk = cdp.eval_js(
                        """(() => {
                          const hdr = document.querySelector('header');
                          const btn = document.getElementById('mobile-menu-btn');
                          if (!hdr || !btn) return 'missing';
                          const br = btn.getBoundingClientRect();
                          return { right: Math.round(br.right * 10) / 10, vw: window.innerWidth, ok: br.right <= window.innerWidth - 1 };
                        })()""",
                        await_promise=False,
                    )
                    record("320px Header Right-Edge No-Clip", isinstance(clip_chk, dict) and clip_chk.get("ok"), json.dumps(clip_chk))

                if vw in (1024, 1440):
                    wraps = cdp.eval_js(
                        """(() => {
                          const bad = [];
                          document.querySelectorAll('header nav a').forEach(a => {
                            const r = a.getBoundingClientRect();
                            if (r.width === 0 || r.height === 0) return;
                            const range = document.createRange();
                            range.selectNodeContents(a);
                            const rects = range.getClientRects();
                            if (rects.length > 1 || r.height > 48) {
                              bad.push(a.textContent.trim() + ' (rects=' + rects.length + ', h=' + Math.round(r.height) + ')');
                            }
                          });
                          return bad;
                        })()""",
                        await_promise=False,
                    )
                    if wraps:
                        nav_wrap_failures.append(f"{route}@{vw}: {wraps}")

                if route == "/" and vw == 1024 and not wa_overlap_checked:
                    wa_overlap_checked = True
                    overlap = cdp.eval_js(
                        """(() => {
                          const dock = document.querySelector('#ccs-wa-dock');
                          if (!dock) return {checked: true, absent: true, hit: false};
                          const btn = document.querySelector('#hero-dispatch-form button[type="submit"], main form button[type="submit"]');
                          if (!btn) return {checked: false, reason: 'missing hero submit'};
                          const d = dock.getBoundingClientRect();
                          const b = btn.getBoundingClientRect();
                          const hit = !(d.right <= b.left || d.left >= b.right || d.bottom <= b.top || d.top >= b.bottom);
                          return {checked: true, absent: false, hit, dock: [Math.round(d.left), Math.round(d.top), Math.round(d.right), Math.round(d.bottom)], btn: [Math.round(b.left), Math.round(b.top), Math.round(b.right), Math.round(b.bottom)]};
                        })()""",
                        await_promise=False,
                    )
                    record(
                        "WA Dock Hero Overlap (1024x768)",
                        bool(overlap and overlap.get("checked") and not overlap.get("hit")),
                        json.dumps(overlap),
                    )

                if route == "/" and vw == 1440 and not fonts_checked:
                    fonts_checked = True
                    font_status = cdp.eval_js(
                        """(async () => {
                          await document.fonts.ready;
                          const families = ['Cinzel', 'Manrope', 'DM Mono'];
                          const out = {};
                          families.forEach(fam => {
                            const matches = [];
                            document.fonts.forEach(f => {
                              if (f.family.replace(/['"]/g, '').toLowerCase() === fam.toLowerCase()) matches.push(f.status);
                            });
                            out[fam] = matches.includes('loaded') ? 'loaded' : (matches.join(',') || 'missing');
                          });
                          return out;
                        })()"""
                    )
                    all_loaded = isinstance(font_status, dict) and all(v == "loaded" for v in font_status.values())
                    record("Self-Hosted Fonts Loaded", all_loaded, json.dumps(font_status))

                # Capture designated screenshots
                if route == "/":
                    if vw == 320:
                        cdp.screenshot("home_deck_320.png")
                    elif vw == 375:
                        cdp.screenshot("home_deck_375.png")
                    elif vw == 768:
                        cdp.screenshot("home_deck_768.png")
                    elif vw == 1024:
                        cdp.screenshot("home_deck_1024.png")
                    elif vw == 1440:
                        cdp.screenshot("home_deck_1440.png")
                elif route == "/business-setup/private-limited-company-incorporation/" and vw == 1440:
                    cdp.screenshot("product_deck_1440.png")
                elif route == "/business-setup/one-person-company-registration/" and vw == 1440:
                    cdp.screenshot("opc_deck_1440.png")
                elif route == "/workforce-digital/posh-policy-icc-setup/" and vw == 1440:
                    cdp.screenshot("posh_deck_1440.png")
                elif route == "/contact.html" and vw == 1440:
                    cdp.screenshot("contact_deck_1440.png")

        record(
            "Horizontal Overflow (7 routes x 5 viewports)",
            not overflow_failures,
            "0 overflows" if not overflow_failures else "; ".join(overflow_failures[:6]),
        )
        record(
            "Single-Line Desktop Header Nav (1024 & 1440)",
            not nav_wrap_failures,
            "0 wraps" if not nav_wrap_failures else "; ".join(nav_wrap_failures[:4]),
        )

        # 4. Interactive Functional Checks on / (1440x900)
        cdp.set_viewport(1440, 900, mobile=False)
        # First test malicious URL query string allowlist rejection
        cdp.navigate(origin + "/?entity=%3Cscript%3Ealert(1)%3C/script%3E&state=BadState&cap=999999", wait_after=0.45)
        bp_sanitized = cdp.eval_js(
            """(() => {
              const e = document.querySelector('#bp-entity');
              const s = document.querySelector('#bp-state');
              const c = document.querySelector('#bp-capital');
              if (!e || !s || !c) return {ok: false, reason: 'blueprint controls missing'};
              return {ok: e.value !== '<script>alert(1)</script>' && s.value !== 'BadState' && c.value !== '999999', entity: e.value, state: s.value, cap: c.value};
            })()""",
            await_promise=False,
        )
        record("Blueprint URLSearchParams Allowlist", bool(bp_sanitized and bp_sanitized.get("ok")), json.dumps(bp_sanitized))

        # Test Blueprint sync -> Calculator
        bp_sync = cdp.eval_js(
            """(async () => {
              const e = document.querySelector('#bp-entity');
              const s = document.querySelector('#bp-state');
              const c = document.querySelector('#bp-capital');
              if (!e || !s || !c) return {ok: false, reason: 'missing bp controls'};
              e.value = 'pvt-ltd'; e.dispatchEvent(new Event('change', {bubbles: true}));
              s.value = 'Maharashtra'; s.dispatchEvent(new Event('change', {bubbles: true}));
              c.value = '5000000'; c.dispatchEvent(new Event('change', {bubbles: true}));
              await new Promise(r => setTimeout(r, 450));
              const norm = sel => (document.querySelector(sel)?.textContent || '').replace(/\\s+/g, ' ').trim();
              return {
                search: location.search,
                calcState: document.querySelector('#calc-state-select')?.value,
                calcCap: document.querySelector('#calc-capital-select')?.value,
                stampDuty: norm('#calc-stamp-duty'),
                gst: norm('#calc-gst'),
                total: norm('#calc-total'),
                govtFee: norm('#calc-govt-fee'),
              };
            })()"""
        )
        calc_ok = (
            isinstance(bp_sync, dict)
            and bp_sync.get("calcState") == "Maharashtra"
            and bp_sync.get("calcCap") == "5000000"
            and bp_sync.get("stampDuty") == "₹7,500"
            and bp_sync.get("gst") == "₹1,440"
            and bp_sync.get("total") == "₹16,939"
            and bp_sync.get("govtFee") == "At actuals"
        )
        record("Blueprint + Calculator Telemetry (MH / 50L)", calc_ok, json.dumps(bp_sync, ensure_ascii=False))

        # All-60-Service Calculator Selector + Dynamic Stamp Control Visibility
        svc_calc = cdp.eval_js(
            """(async () => {
              const sel = document.querySelector('#calc-service-select');
              if (!sel) return {ok: false, reason: 'missing #calc-service-select'};
              const count = sel.options.length;
              const heading = document.querySelector('[data-calc-heading]');
              const stampGrp = document.querySelector('[data-calc-stamp-group]');
              const noStamp = document.querySelector('[data-calc-no-stamp]');
              const norm = s => (document.querySelector(s)?.textContent || '').trim();
              const pvtHeading = heading ? heading.textContent.trim() : '';
              const pvtStampVisible = stampGrp ? !stampGrp.classList.contains('hidden') : false;

              sel.value = 'dpdp-act-data-privacy-readiness';
              sel.dispatchEvent(new Event('change', {bubbles: true}));
              await new Promise(r => setTimeout(r, 120));
              const dpdpHeading = heading ? heading.textContent.trim() : '';
              const dpdpStampHidden = stampGrp ? stampGrp.classList.contains('hidden') : false;
              const dpdpNoteVisible = noStamp ? !noStamp.classList.contains('hidden') : false;
              const dpdpTotal = norm('#calc-total');
              const dpdpStamp = norm('#calc-stamp-duty');
              return {
                ok: count === 60 && pvtHeading.includes('Private Limited') && pvtStampVisible && dpdpHeading.includes('DPDP') && dpdpStampHidden && dpdpNoteVisible && dpdpTotal === '₹17,699' && dpdpStamp === 'Not applicable',
                count, pvtHeading, pvtStampVisible, dpdpHeading, dpdpStampHidden, dpdpNoteVisible, dpdpTotal, dpdpStamp
              };
            })()"""
        )
        record("Calculator All-60 Services & Stamp Toggle", bool(svc_calc and svc_calc.get("ok")), json.dumps(svc_calc, ensure_ascii=False))

        # Capture Gazette calculator screenshots (DPDP non-stamp + Pvt Ltd stamp)
        cdp.eval_js(
            """(() => {
              document.documentElement.setAttribute('data-polarity', 'gazette');
              const sec = document.getElementById('calculator');
              if (sec) sec.scrollIntoView({behavior: 'instant', block: 'start'});
            })()""",
            await_promise=False,
        )
        cdp.pump_events(0.25)
        cdp.screenshot("calc_dpdp_gazette_1440.png")
        cdp.eval_js(
            """(async () => {
              const sel = document.querySelector('#calc-service-select');
              if (sel) { sel.value = 'private-limited-company-incorporation'; sel.dispatchEvent(new Event('change', {bubbles: true})); }
              await new Promise(r => setTimeout(r, 150));
            })()"""
        )
        cdp.pump_events(0.2)
        cdp.screenshot("calc_pvt_gazette_1440.png")
        cdp.eval_js("document.documentElement.setAttribute('data-polarity', 'deck'); window.scrollTo(0, 0);", await_promise=False)
        cdp.pump_events(0.15)

        # Command Palette: '/' ignored inside input, Ctrl+K opens, INC-20A & GSTR-3B search, Escape restores focus
        pal_check = cdp.eval_js(
            """(async () => {
              const modal = document.querySelector('#ccs-command-palette');
              const trig = document.querySelector('[data-command-trigger]');
              const inp = document.querySelector('#ccs-palette-input');
              if (!modal || !inp) return {ok: false, reason: 'palette missing'};

              // Verify '/' ignored inside regular text input
              const textInp = document.querySelector('main input[type="text"], main input[type="tel"], main input');
              let slashIgnored = true;
              if (textInp) {
                textInp.focus();
                textInp.dispatchEvent(new KeyboardEvent('keydown', {key: '/', bubbles: true, cancelable: true}));
                await new Promise(r => setTimeout(r, 80));
                slashIgnored = modal.classList.contains('hidden');
              }

              // Open with Ctrl+K from trigger
              if (trig) trig.focus();
              document.dispatchEvent(new KeyboardEvent('keydown', {key: 'k', ctrlKey: true, bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 350));
              const opened = !modal.classList.contains('hidden');

              inp.value = 'INC-20A';
              inp.dispatchEvent(new Event('input', {bubbles: true}));
              await new Promise(r => setTimeout(r, 120));
              const incOpts = document.querySelectorAll('#ccs-palette-results [role="option"]').length;

              inp.value = 'GSTR-3B';
              inp.dispatchEvent(new Event('input', {bubbles: true}));
              await new Promise(r => setTimeout(r, 120));
              const gstOpts = document.querySelectorAll('#ccs-palette-results [role="option"]').length;

              inp.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowDown', bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 60));
              const activeDown = inp.getAttribute('aria-activedescendant') || '';
              inp.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowUp', bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 60));
              const activeUp = inp.getAttribute('aria-activedescendant') || '';
              const arrowCycled = Boolean(activeDown) && activeDown !== activeUp;

              document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 100));
              const closed = modal.classList.contains('hidden');
              const restored = !trig || document.activeElement === trig;

              return {ok: slashIgnored && opened && incOpts > 0 && gstOpts > 0 && arrowCycled && closed && restored, slashIgnored, opened, incOpts, gstOpts, arrowCycled, activeDown, activeUp, closed, restored};
            })()"""
        )
        record("Command Palette (Ctrl+K, '/', Arrows, Esc)", bool(pal_check and pal_check.get("ok")), json.dumps(pal_check))

        # Constellation: chips exist, click updates dossier, motion toggle flips aria-pressed
        const_check = cdp.eval_js(
            """(async () => {
              const host = document.querySelector('[data-constellation]');
              if (!host) return {ok: false, reason: 'no constellation'};
              const chips = host.querySelectorAll('[data-constellation-chips] button[data-node-id]');
              const dossier = host.querySelector('[data-constellation-dossier]');
              const mbtn = host.querySelector('[data-motion-toggle]');
              if (!chips.length || !dossier || !mbtn) return {ok: false, chips: chips.length, hasDossier: !!dossier, hasMotion: !!mbtn};
              const target = chips[Math.min(1, chips.length - 1)];
              const beforeText = dossier.textContent.trim();
              target.click();
              await new Promise(r => setTimeout(r, 120));
              const afterText = dossier.textContent.trim();
              const pressedBefore = mbtn.getAttribute('aria-pressed');
              mbtn.click();
              await new Promise(r => setTimeout(r, 80));
              const pressedAfter = mbtn.getAttribute('aria-pressed');
              return {ok: chips.length >= 2 && afterText !== beforeText && pressedBefore !== pressedAfter, chips: chips.length, dossierUpdated: afterText !== beforeText, pressedBefore, pressedAfter};
            })()"""
        )
        record("Constellation Chips & Motion Toggle", bool(const_check and const_check.get("ok")), json.dumps(const_check))

        # Polarity Toggle -> Gazette screenshot
        pol_res = cdp.eval_js(
            """(async () => {
              const btn = document.querySelector('[data-polarity-toggle]');
              if (!btn) return {ok: false};
              const before = document.documentElement.getAttribute('data-polarity');
              btn.click();
              await new Promise(r => setTimeout(r, 450));
              const after = document.documentElement.getAttribute('data-polarity');
              return {ok: before === 'deck' && after === 'gazette', before, after};
            })()"""
        )
        record("Polarity Toggle (deck -> gazette)", bool(pol_res and pol_res.get("ok")), json.dumps(pol_res))
        cdp.screenshot("home_gazette_1440.png")

        # Emulate prefers-reduced-motion: reduce (static canvas, no throw)
        cdp.call(
            "Emulation.setEmulatedMedia",
            {"features": [{"name": "prefers-reduced-motion", "value": "reduce"}]},
        )
        cdp.navigate(origin + "/", wait_after=0.35)
        rm_ok = cdp.eval_js(
            """(() => {
              const m = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
              const btn = document.querySelector('[data-motion-toggle]');
              return {matches: m, ariaPressed: btn ? btn.getAttribute('aria-pressed') : null};
            })()""",
            await_promise=False,
        )
        record("Reduced Motion Emulation", bool(rm_ok and rm_ok.get("matches") and rm_ok.get("ariaPressed") == "true"), json.dumps(rm_ok))
        cdp.call("Emulation.setEmulatedMedia", {"features": []})

        # Emulate @media print on /
        cdp.call("Emulation.setEmulatedMedia", {"media": "print"})
        cdp.pump_events(0.25)
        print_home = cdp.eval_js(
            """(() => {
              const disp = sel => {
                const el = document.querySelector(sel);
                return el ? getComputedStyle(el).display : 'absent';
              };
              const ts = document.querySelector('.ccs-print-only [data-print-timestamp]');
              return {
                header: disp('header'),
                waDock: disp('#ccs-wa-dock'),
                sticky: disp('#ccs-mobile-sticky-bar'),
                canvas: disp('.ccs-constellation-canvas'),
                constWrap: disp('.ccs-constellation-wrap'),
                dispatch: disp('#dispatch'),
                printTs: ts ? ts.textContent : '',
                bodyBg: getComputedStyle(document.body).backgroundColor,
              };
            })()""",
            await_promise=False,
        )
        ph_ok = (
            isinstance(print_home, dict)
            and print_home.get("header") == "none"
            and print_home.get("waDock") in ("none", "absent")
            and print_home.get("sticky") in ("none", "absent")
            and print_home.get("canvas") in ("none", "absent")
            and print_home.get("constWrap") in ("none", "absent")
            and print_home.get("dispatch") in ("none", "absent")
            and "IST" in str(print_home.get("printTs", ""))
            and print_home.get("bodyBg") == "rgb(255, 255, 255)"
        )
        record("Print Media Audit (/)", ph_ok, json.dumps(print_home))
        cdp.screenshot("home_print_1440.png")
        cdp.call("Emulation.setEmulatedMedia", {"media": ""})

        # Verify GST page does NOT add share-capital incorporation stamp duty
        cdp.navigate(origin + "/gst.html", wait_after=0.35)
        gst_calc = cdp.eval_js(
            """(() => ({
              prof: (document.getElementById('calc-prof-fee') || {}).textContent,
              stamp: (document.getElementById('calc-stamp-duty') || {}).textContent,
              gst: (document.getElementById('calc-gst') || {}).textContent,
              total: (document.getElementById('calc-total') || {}).textContent,
            }))()""",
            await_promise=False,
        )
        gst_ok = (
            isinstance(gst_calc, dict)
            and gst_calc.get("stamp") == "Not applicable"
            and gst_calc.get("prof") == "₹2,499"
            and gst_calc.get("gst") == "₹450"
            and gst_calc.get("total") == "₹2,949"
        )
        record("GST Non-Incorporation Stamp Duty Guard", gst_ok, json.dumps(gst_calc))

        # Verify FY Statutory Horizon Q4 TDS shows 31 MAY (never 01 MAY)
        cdp.navigate(origin + "/", wait_after=0.35)
        tds_txt = cdp.eval_js(
            """(() => {
              const cards = Array.from(document.querySelectorAll('#ccs-fy-horizon a'));
              const tds = cards.find(a => a.textContent.includes('TDS 24Q/26Q'));
              return tds ? tds.textContent : '';
            })()""",
            await_promise=False,
        )
        tds_ok = bool(tds_txt) and ("01 MAY" not in tds_txt) and any(d in tds_txt for d in ("31 JAN", "31 MAY", "31 JUL", "31 OCT"))
        record("FY Horizon TDS Statutory Date Check", tds_ok, str(tds_txt))

        # Knowledge guide in Gazette + Print
        cdp.navigate(origin + "/knowledge/pvt-ltd-incorporation-guide.html", wait_after=0.45)
        cdp.eval_js("document.documentElement.setAttribute('data-polarity', 'gazette')", await_promise=False)
        cdp.pump_events(0.2)
        cdp.screenshot("guide_gazette_1440.png")

        cdp.call("Emulation.setEmulatedMedia", {"media": "print"})
        cdp.pump_events(0.25)
        print_guide = cdp.eval_js(
            """(() => {
              const disp = sel => {
                const el = document.querySelector(sel);
                return el ? getComputedStyle(el).display : 'absent';
              };
              return {
                header: disp('header'),
                waDock: disp('#ccs-wa-dock'),
                sticky: disp('#ccs-mobile-sticky-bar'),
                canvas: disp('.ccs-constellation-canvas'),
                bodyBg: getComputedStyle(document.body).backgroundColor,
              };
            })()""",
            await_promise=False,
        )
        pg_ok = (
            isinstance(print_guide, dict)
            and print_guide.get("header") == "none"
            and print_guide.get("waDock") in ("none", "absent")
            and print_guide.get("sticky") in ("none", "absent")
            and print_guide.get("canvas") in ("none", "absent")
            and print_guide.get("bodyBg") == "rgb(255, 255, 255)"
        )
        record("Print Media Audit (guide)", pg_ok, json.dumps(print_guide))
        cdp.screenshot("guide_print_1440.png")
        cdp.call("Emulation.setEmulatedMedia", {"media": ""})

        # Mobile Drawer & Sticky Bar Keyboard Guard at 375x812
        cdp.call("Page.bringToFront")
        cdp.set_viewport(375, 812, mobile=True)
        cdp.navigate(origin + "/", wait_after=0.4)
        cdp.eval_js("document.documentElement.setAttribute('data-polarity', 'deck')", await_promise=False)
        mob_check = cdp.eval_js(
            """(async () => {
              const btn = document.querySelector('#mobile-menu-btn');
              const menu = document.querySelector('#mobile-menu');
              if (!btn || !menu) return {ok: false, reason: 'mobile menu missing'};
              btn.focus();
              btn.click();
              await new Promise(r => setTimeout(r, 120));
              const expanded = btn.getAttribute('aria-expanded');
              const focusables = Array.from(menu.querySelectorAll('a[href], button:not([disabled])')).filter(el => el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden');
              let trapped = false;
              if (focusables.length >= 2) {
                const last = focusables[focusables.length - 1];
                const first = focusables[0];
                last.focus();
                last.dispatchEvent(new KeyboardEvent('keydown', {key: 'Tab', bubbles: true, cancelable: true}));
                const wrappedFwd = document.activeElement === first;
                first.focus();
                first.dispatchEvent(new KeyboardEvent('keydown', {key: 'Tab', shiftKey: true, bubbles: true, cancelable: true}));
                const wrappedBack = document.activeElement === last;
                trapped = wrappedFwd && wrappedBack;
              }
              document.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 120));
              const closedExpanded = btn.getAttribute('aria-expanded');
              const focusRestored = document.activeElement === btn;

              // Sticky bar hidden when input focused
              const inp = document.querySelector('main input[name="name"], main input[type="tel"], main input:not([type="hidden"]):not([tabindex="-1"])');
              const bar = document.querySelector('#ccs-mobile-sticky-bar');
              let stickyHidden = false;
              if (inp && bar) {
                inp.focus();
                await new Promise(r => setTimeout(r, 350));
                const cs = getComputedStyle(bar);
                stickyHidden = cs.opacity === '0' || cs.pointerEvents === 'none' || cs.display === 'none' || cs.visibility === 'hidden' || bar.getBoundingClientRect().top >= window.innerHeight - 1;
                inp.blur();
              }
              return {ok: expanded === 'true' && trapped && closedExpanded === 'false' && focusRestored && stickyHidden, expanded, trapped, closedExpanded, focusRestored, stickyHidden};
            })()"""
        )
        record("Mobile Drawer & Sticky Bar Guard (375x812)", bool(mob_check and mob_check.get("ok")), json.dumps(mob_check))

        # Contact Form Validation & Dispatch Draft
        cdp.set_viewport(1440, 900, mobile=False)
        cdp.navigate(origin + "/contact.html", wait_after=0.45)
        form_check = cdp.eval_js(
            """(async () => {
              const form = document.querySelector('form[data-ccs-form]');
              if (!form) return {ok: false, reason: 'no data-ccs-form on /contact.html'};
              form.dispatchEvent(new Event('submit', {bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 120));
              const invalids = form.querySelectorAll('[aria-invalid="true"]').length;
              const alerts = Array.from(form.querySelectorAll('[role="alert"]')).filter(el => !el.hidden && el.textContent.trim()).length;

                    // Fill valid fields (including any required textarea/select)
              const nameInp = form.querySelector('[name="name"]');
              const phoneInp = form.querySelector('[name="phone"]');
              const emailInp = form.querySelector('[name="email"]');
              if (nameInp) nameInp.value = 'Rohan Menon';
              if (phoneInp) phoneInp.value = '9876543210';
              if (emailInp) emailInp.value = 'rohan@example.in';
              form.querySelectorAll('textarea[required]').forEach(t => { if (!t.value.trim()) t.value = 'Need Pvt Ltd incorporation guidance.'; });
              form.querySelectorAll('select[required]').forEach(s => { if (!s.value && s.options.length > 1) s.selectedIndex = 1; });
              form.dispatchEvent(new Event('submit', {bubbles: true, cancelable: true}));
              await new Promise(r => setTimeout(r, 200));
              const out = form.querySelector('[data-dispatch-output]') || document.querySelector('[data-dispatch-output]');
              return {
                ok: invalids > 0 && alerts > 0 && !!out && out.textContent.trim().length > 0,
                invalids,
                alerts,
                hasDispatch: !!out,
                dispatchLen: out ? out.textContent.trim().length : 0,
              };
            })()"""
        )
        record("Contact Form Validation & Dispatch", bool(form_check and form_check.get("ok")), json.dumps(form_check))

        # Final Console / PageError / HTTP / CSP summary across entire run
        c_errs, p_errs, h_errs, csp_errs = collect_error_summary(cdp.events, origin)
        record("Console Errors == 0", len(c_errs) == 0, f"{len(c_errs)}" + (f" | {c_errs[:3]}" if c_errs else ""))
        record("Page Exceptions == 0", len(p_errs) == 0, f"{len(p_errs)}" + (f" | {p_errs[:3]}" if p_errs else ""))
        record("HTTP >= 400 == 0", len(h_errs) == 0, f"{len(h_errs)}" + (f" | {h_errs[:3]}" if h_errs else ""))
        record("CSP Violations == 0", len(csp_errs) == 0, f"{len(csp_errs)}" + (f" | {csp_errs[:3]}" if csp_errs else ""))

    finally:
        if cdp:
            cdp.close()
        if proc:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
        httpd.shutdown()
        shutil.rmtree(user_data_dir, ignore_errors=True)

    passed = all(r["status"] == "PASS" for r in results)
    print("=" * 90)
    for r in results:
        print(f"[{r['status']}] {r['check']:<46} | {r['detail']}")
    print("=" * 90)
    print(json.dumps({"passed": passed, "total": len(results), "failed": sum(1 for r in results if r["status"] == "FAIL"), "screenshots_dir": SCREENSHOT_DIR}, indent=2))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
