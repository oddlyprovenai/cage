"""Tests for U2: WCAG 2.2 AA accessibility, English-only interface, and zero-tracker GitHub Pages showcase."""
from __future__ import annotations

import http.client
import importlib
import json
import re
import shutil
import subprocess
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PASSWORD = "a-strong-demo-passphrase-123"


@pytest.fixture()
def i18n_env(tmp_path, monkeypatch):
    home = tmp_path / "cage"
    home.mkdir()
    monkeypatch.setenv("CAGE_HOME", str(home))
    monkeypatch.setenv("CAGE_OFFLINE", "1")
    import seed
    import server
    import vault
    importlib.reload(vault)
    importlib.reload(seed)
    importlib.reload(server)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), server.H)
    server.S.port = srv.server_address[1]
    server.S.sessions = {}
    server.S.dek = None
    server.S.setup_token = "tok-i18n-777"
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield type("E", (), {"server": server, "vault": vault, "port": server.S.port, "home": home})
    srv.shutdown()
    srv.server_close()


def _call(e, method, path, body=None, cookie=None, csrf=None):
    c = http.client.HTTPConnection("127.0.0.1", e.port, timeout=10)
    h = {"Host": f"127.0.0.1:{e.port}"}
    if body is not None:
        h["Content-Type"] = "application/json"
        h["Origin"] = f"http://127.0.0.1:{e.port}"
    if cookie:
        h["Cookie"] = cookie
    if csrf:
        h["X-Cage-CSRF"] = csrf
    c.request(method, path, body=None if body is None else json.dumps(body), headers=h)
    r = c.getresponse()
    raw = r.read()
    try:
        js = json.loads(raw)
    except ValueError:
        js = raw.decode("utf-8", errors="replace")
    return r.status, js, r


def test_accessibility_landmarks_roles_and_focus_rings():
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "web" / "app.css").read_text(encoding="utf-8")
    app_js = (ROOT / "web" / "app.js").read_text(encoding="utf-8")

    # Skip link & main landmark focus target
    assert 'class="skip-link"' in html and 'href="#view"' in html
    assert '<main id="view" class="view" tabindex="-1">' in html
    # ARIA tablist, modal dialog, and polite live toast
    assert 'role="tablist"' in html
    assert 'id="modal"' in html and 'role="dialog"' in html and 'aria-modal="true"' in html
    assert 'id="toast"' in html and 'role="status"' in html and 'aria-live="polite"' in html
    # Visible keyboard focus ring & skip-link styles
    assert ":focus-visible" in css and ".skip-link:focus" in css
    # Roving tablist keyboard handler & modal focus trap
    assert "ArrowRight" in app_js and "ArrowLeft" in app_js
    assert 'role="switch"' in app_js and 'for="pfName"' in app_js and 'role="alert"' in app_js


def test_interface_is_english_only(i18n_env):
    # The Spanish draft only covered the shell, so it was left out: one fully English interface.
    assert _call(i18n_env, "GET", "/i18n.js")[0] == 404
    assert "i18n.js" not in (ROOT / "install.sh").read_text(encoding="utf-8")
    app_js = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
    assert 'NumberFormat(loc()' in app_js and 'const loc = () => "en-US"' in app_js
    assert "pfLang" not in app_js and "i18n" not in app_js
    st2, js, r = _call(i18n_env, "POST", "/api/setup", {"token": "tok-i18n-777", "password": PASSWORD, "name": "Elena", "lang": "es"})
    assert st2 == 200
    cookie, csrf = r.getheader("Set-Cookie").split(";")[0], js["csrf"]
    d = _call(i18n_env, "GET", "/api/data", cookie=cookie, csrf=csrf)[1]["data"]
    assert "lang" not in d["profile"]


def test_static_github_pages_zero_trackers_and_verified_numbers():
    pages_html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    pages_css = (ROOT / "docs" / "styles.css").read_text(encoding="utf-8")
    pages_js = (ROOT / "docs" / "site.js").read_text(encoding="utf-8")
    assert (ROOT / "docs" / ".nojekyll").is_file()
    assert not list((ROOT / "docs" / "screenshots").glob("sim-*"))  # real screenshots only, no simulated ones

    # Zero trackers, zero inline scripts/styles, zero external stylesheet/script/font URLs
    assert "Content-Security-Policy" in pages_html
    assert "style=" not in pages_html and "<script>" not in pages_html
    assert not re.search(r'<(?:script|link|img)[^>]+(?:src|href)="https?://', pages_html, re.I)
    assert "fonts.googleapis" not in pages_html and "googletagmanager" not in pages_html

    # Oddly Proven brand identity & verified FACT-SHEET numbers
    for color in ("#0E1116", "#F7F5EF", "#F0592A", "#88D445"):
        assert color in pages_css or color in pages_html
    for fact in ("0 MB", "127.0.0.1", "0.20", "-0.3%", "+11.4%"):
        assert fact in pages_html
    assert "lab@mac-studio ~ %" in pages_html
    assert "20 MB" not in pages_html and 'data-set-lang' not in pages_html  # unmeasured figures and half-translated pages stay out

    # OPSEC check across all Pages files
    home_pat = "/" + "Users" + r"/[A-Za-z0-9_]+"
    legacy_pat = r"\b(?:" + "For" + "ge|" + "Man" + r"do)\b|46/50|0\.92"
    for rel in ("docs/index.html", "docs/styles.css", "docs/site.js", "docs/USER-GUIDE.md", "docs/MACOS-PACKAGING.md", "CONTRIBUTING.md"):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        assert not re.search(home_pat, txt), f"Path leak in {rel}"
        assert not re.search(legacy_pat, txt, re.I), f"Legacy/wrong term in {rel}"

    node = shutil.which("node")
    if node:
        res = subprocess.run([node, "--check", str(ROOT / "docs" / "site.js")], capture_output=True, text=True, check=False)
        assert res.returncode == 0, res.stderr
