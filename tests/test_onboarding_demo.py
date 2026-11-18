"""Tests for U1: zero-data first-run onboarding, fictional Demo Mode, and documentation."""
from __future__ import annotations

import http.client
import importlib
import json
import os
import re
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
def fresh_env(tmp_path, monkeypatch):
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
    server.S.setup_token = "tok-onboard-999"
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


def test_seed_cli_is_stdlib_only_and_generates_fictional_demo(tmp_path):
    out_file = tmp_path / "demo.json"
    proc = subprocess.run(
        [sys.executable, "-I", str(ROOT / "seed.py"), "--demo", "--name", "Alex Demo", "--currency", "USD", "--out", str(out_file)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert proc.returncode == 0
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert data["demo_mode"] is True
    assert data["profile"] == {"name": "Alex Demo", "currency": "USD"}
    assert len(data["accounts"]) >= 2 and all(a.get("demo") is True for a in data["accounts"])
    assert len(data["subscriptions"]) >= 2 and all("(Demo)" in s["name"] for s in data["subscriptions"])
    assert data["portfolio"]["holdings"] == []  # real holdings remain empty; only paper_trades populated
    assert len(data["portfolio"]["paper_trades"]) >= 1
    # Verify seed import never loads cryptography or urllib.request
    imp = subprocess.run(
        [sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {str(ROOT)!r}); import seed; print('cryptography' in sys.modules, 'urllib.request' in sys.modules)"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert imp.stdout.split() == ["False", "False"]


def test_setup_with_demo_and_one_click_clear(fresh_env):
    st, js, r = _call(
        fresh_env,
        "POST",
        "/api/setup",
        {"token": "tok-onboard-999", "password": PASSWORD, "name": "Alex", "currency": "GBP", "demo": True},
    )
    assert st == 200
    cookie, csrf = r.getheader("Set-Cookie").split(";")[0], js["csrf"]
    d = _call(fresh_env, "GET", "/api/data", cookie=cookie, csrf=csrf)[1]["data"]
    assert d["demo_mode"] is True
    assert d["profile"]["currency"] == "GBP"
    assert any("(Demo)" in p["name"] for p in d["projects"])
    assert len(d["ledger"]) >= 3

    # Clear demo data in one API call
    st2, cleared, _ = _call(fresh_env, "POST", "/api/demo", {"action": "clear"}, cookie=cookie, csrf=csrf)
    assert st2 == 200
    d2 = cleared["data"]
    assert d2["demo_mode"] is False
    assert d2["accounts"] == [] and d2["ledger"] == [] and d2["subscriptions"] == []
    assert [p["id"] for p in d2["projects"]] == ["personal"]


def test_demo_load_refuses_when_real_records_exist_and_clear_preserves_user_records(fresh_env):
    st, js, r = _call(
        fresh_env,
        "POST",
        "/api/setup",
        {"token": "tok-onboard-999", "password": PASSWORD, "name": "Maria", "demo": False},
    )
    assert st == 200
    cookie, csrf = r.getheader("Set-Cookie").split(";")[0], js["csrf"]

    # Load demo on empty vault succeeds
    st_load, loaded, _ = _call(fresh_env, "POST", "/api/demo", {"action": "load"}, cookie=cookie, csrf=csrf)
    assert st_load == 200 and loaded["data"]["demo_mode"] is True

    # Add a real user account + real ledger entry alongside demo data
    d = loaded["data"]
    d["accounts"].append({"id": "real-acc", "name": "My Real Credit Union", "type": "cuenta", "balance": 500.0, "updated": "2026-11-18"})
    d["ledger"].append({"id": "real-tx", "date": "2026-11-18", "project": "", "type": "income", "amount": 500.0, "category": "Work", "note": "Real invoice"})
    st_save, _, _ = _call(fresh_env, "POST", "/api/data", {"data": d, "version": loaded["version"]}, cookie=cookie, csrf=csrf)
    assert st_save == 200

    # Clearing demo data preserves the real user records!
    st_clr, clr, _ = _call(fresh_env, "POST", "/api/demo", {"action": "clear"}, cookie=cookie, csrf=csrf)
    assert st_clr == 200
    after = clr["data"]
    assert after["demo_mode"] is False
    assert [a["id"] for a in after["accounts"]] == ["real-acc"]
    assert [tx["id"] for tx in after["ledger"]] == ["real-tx"]

    # Loading demo data now refuses with 400 because real user records exist
    st_refuse, err, _ = _call(fresh_env, "POST", "/api/demo", {"action": "load"}, cookie=cookie, csrf=csrf)
    assert st_refuse == 400 and "records" in err["error"]

    # Requires authentication & CSRF
    assert _call(fresh_env, "POST", "/api/demo", {"action": "clear"})[0] == 401


def test_onboarding_assets_and_docs_opsec(fresh_env):
    st, body, _ = _call(fresh_env, "GET", "/onboarding.js")
    assert st == 200 and "welcomeCard" in body
    assert "style=" not in (ROOT / "web" / "onboarding.js").read_text(encoding="utf-8")
    assert "onboarding.js" in (ROOT / "install.sh").read_text(encoding="utf-8")

    home_pat = "/" + "Users" + r"/[A-Za-z0-9_]+"
    legacy_terms = ("For" + "ge", "Man" + "do")
    for doc_rel in ("docs/USER-GUIDE.md", "docs/MACOS-PACKAGING.md", "CONTRIBUTING.md", "README.md"):
        p = ROOT / doc_rel
        assert p.is_file(), f"Missing {doc_rel}"
        txt = p.read_text(encoding="utf-8")
        assert not re.search(home_pat, txt), f"Personal path leak in {doc_rel}"
        assert all(term not in txt for term in legacy_terms), f"Forbidden term in {doc_rel}"
