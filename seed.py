"""Initial data for a new Cage vault: empty and generic by default, or an optional clearly-labeled
fictional Demo Workspace (`demo=True`) that can be cleared with one click.

Nothing is preloaded by default except one empty "Personal" project (several screens need at least one project).
Projects can also come from `~/.cage/settings.json` if it exists.
Goals are TARGETS, never results: they are always shown as goals and never count as income.

Pure Python stdlib only — zero background processes, zero third-party dependencies.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import sys
import time
import uuid
from pathlib import Path


def _id() -> str:
    return uuid.uuid4().hex[:10]


DEFAULT_PROJECTS = [{"id": "personal", "name": "Personal", "kind": "manual", "color": "#3E5BDB", "description": ""}]
KINDS = {"spike": "Open-source AI", "invest": "Investing", "git": "Software", "manual": "Project"}
CURRENCIES = ("EUR", "USD", "GBP")


def settings_projects(settings_path: Path) -> list[dict]:
    try:
        rows = json.loads(settings_path.read_text(encoding="utf-8")).get("projects") or []
    except (OSError, ValueError):
        rows = []
    return [r for r in rows if isinstance(r, dict) and r.get("id") and r.get("name")] or DEFAULT_PROJECTS


def _day_offset(days: int) -> str:
    return (_dt.date.today() + _dt.timedelta(days=days)).isoformat()


def seed(
    name: str = "you",
    settings_path: Path | None = None,
    *,
    currency: str = "EUR",
    demo: bool = False,
) -> dict:
    cur = currency.upper() if currency and currency.upper() in CURRENCIES else "EUR"
    projects = []
    for r in settings_projects(settings_path or Path.home() / ".cage" / "settings.json"):
        folder = r.get("path") or ""
        projects.append({
            "id": r["id"],
            "name": r["name"],
            "letter": r["name"][0].upper(),
            "color": r.get("color") or "#3E5BDB",
            "status": "active",
            "kind": KINDS.get(r.get("kind"), "Project"),
            "description": r.get("description") or "",
            "folder": folder,
            "repo_paths": [folder] if folder and (Path(folder) / ".git").exists() else [],
            "spike": r.get("kind") == "spike",
            "runs": r.get("runs") or "",
            "links": [],
            "kpis": [],
            "milestones": [],
            "tasks": [],
        })
    base = {
        "schema": 1,
        "profile": {"name": name or "you", "currency": cur},
        "settings": {
            "idle_minutes": 15,
            "onboarding_dismissed": False,
            "ai": {"endpoint": "http://127.0.0.1:8080/v1", "model": "", "enabled": True},
        },
        "projects": projects,
        "goals": [],
        "accounts": [],
        "budgets": [],
        "subscriptions": [],
        "health": {
            "profile": {},
            "weights": [],
            "meals": [],
            "foods": [],
            "water": [],
            "exercise": [],
            "sleep": [],
            "plan": {},
        },
        "habits": [],
        "ledger": [],
        "portfolio": {"cash": 0, "holdings": [], "paper_trades": [], "paper_start": 10000},
        "chats": [],
        "notes": "",
        "audit": [],
        "created": time.strftime("%Y-%m-%d"),
    }
    if demo:
        apply_demo(base, force=True)
    return base


def has_real_user_data(data: dict) -> bool:
    """True when the vault already holds non-demo records created by the owner."""
    for key in ("accounts", "budgets", "subscriptions", "ledger", "goals", "habits"):
        if any(not item.get("demo") for item in (data.get(key) or [])):
            return True
    for proj in data.get("projects") or []:
        if proj.get("demo"):
            continue
        if proj.get("tasks") or proj.get("milestones") or proj.get("kpis"):
            return True
    pf = data.get("portfolio") or {}
    if any(not h.get("demo") for h in (pf.get("holdings") or [])):
        return True
    if any(not t.get("demo") for t in (pf.get("paper_trades") or [])):
        return True
    return False


def demo_bundle() -> dict:
    """Generates obviously fictional sample records tagged with ``demo=True``.
    Every name uses generic sample labels — zero real names, accounts, or institutions.
    """
    today = _day_offset(0)
    projects = [
        {
            "id": "demo-app",
            "name": "Sample App (Demo)",
            "letter": "S",
            "color": "#F0592A",
            "status": "active",
            "kind": "Software",
            "description": "Fictional local-first desktop app used to preview Cage cards.",
            "folder": "",
            "repo_paths": [],
            "spike": False,
            "runs": "",
            "links": [{"label": "Cage Repo (Sample)", "url": "https://github.com/oddlyprovenai/cage"}],
            "kpis": [
                {
                    "id": "demo-kpi-tests",
                    "label": "Offline tests passing (Demo)",
                    "unit": "tests",
                    "history": [
                        {"date": _day_offset(-21), "value": 92},
                        {"date": _day_offset(-10), "value": 108},
                        {"date": today, "value": 119},
                    ],
                }
            ],
            "milestones": [
                {"id": "demo-ms-1", "title": "Encrypt local vault with AES-256-GCM (Demo)", "done": True, "date": _day_offset(-14)},
                {"id": "demo-ms-2", "title": "Publish zero-tracker docs site (Demo)", "done": False, "date": _day_offset(10)},
            ],
            "tasks": [
                {"id": "demo-tk-1", "title": "Review monthly subscription renewals (Demo)", "status": "doing", "priority": "alta", "due": today, "created": _day_offset(-2), "source": "demo", "demo": True},
                {"id": "demo-tk-2", "title": "Export encrypted offsite vault backup (Demo)", "status": "todo", "priority": "alta", "due": _day_offset(3), "created": _day_offset(-1), "source": "demo", "demo": True},
                {"id": "demo-tk-3", "title": "Verify local LLM endpoint on 127.0.0.1 (Demo)", "status": "done", "priority": "media", "due": _day_offset(-4), "created": _day_offset(-6), "source": "demo", "demo": True},
            ],
            "demo": True,
        },
        {
            "id": "demo-home",
            "name": "Personal Life (Demo)",
            "letter": "P",
            "color": "#3E5BDB",
            "status": "active",
            "kind": "Project",
            "description": "Sample household planning, reading list, and routine habits.",
            "folder": "",
            "repo_paths": [],
            "spike": False,
            "runs": "",
            "links": [],
            "kpis": [],
            "milestones": [
                {"id": "demo-ms-3", "title": "Build 6-month emergency buffer (Demo)", "done": False, "date": _day_offset(45)},
            ],
            "tasks": [
                {"id": "demo-tk-4", "title": "Import sample CSV bank statement (Demo)", "status": "todo", "priority": "media", "due": _day_offset(5), "created": today, "source": "demo", "demo": True},
            ],
            "demo": True,
        },
    ]
    accounts = [
        {"id": "demo-acc-main", "name": "Sample Checking (Demo)", "type": "cuenta", "balance": 2450.00, "updated": today, "demo": True},
        {"id": "demo-acc-save", "name": "Emergency Savings (Demo)", "type": "ahorro", "balance": 6800.00, "updated": today, "demo": True},
    ]
    budgets = [
        {"id": "demo-bud-food", "category": "Food", "monthly": 420, "demo": True},
        {"id": "demo-bud-subs", "category": "Subscriptions", "monthly": 55, "demo": True},
        {"id": "demo-bud-house", "category": "Housing", "monthly": 950, "demo": True},
    ]
    subscriptions = [
        {"id": "demo-sub-1", "name": "StreamBox Video (Demo)", "amount": 13.99, "cycle": "monthly", "next": _day_offset(4), "category": "Subscriptions", "usage": "poco", "account": "demo-acc-main", "active": True, "created": _day_offset(-60), "demo": True},
        {"id": "demo-sub-2", "name": "CloudBackup 2TB (Demo)", "amount": 9.99, "cycle": "monthly", "next": _day_offset(12), "category": "Subscriptions", "usage": "lo uso", "account": "demo-acc-main", "active": True, "created": _day_offset(-90), "demo": True},
        {"id": "demo-sub-3", "name": "Unused Audio Club (Demo)", "amount": 14.90, "cycle": "monthly", "next": _day_offset(6), "category": "Subscriptions", "usage": "nada", "account": "demo-acc-main", "active": True, "created": _day_offset(-45), "demo": True},
    ]
    ledger = [
        {"id": "demo-led-1", "date": _day_offset(-25), "project": "demo-app", "type": "income", "amount": 1850.00, "category": "Work", "note": "Sample consulting invoice (Demo)", "account": "demo-acc-main", "demo": True},
        {"id": "demo-led-2", "date": _day_offset(-20), "project": "demo-home", "type": "expense", "amount": 850.00, "category": "Housing", "note": "Sample apartment rent (Demo)", "account": "demo-acc-main", "demo": True},
        {"id": "demo-led-3", "date": _day_offset(-8), "project": "demo-home", "type": "expense", "amount": 94.50, "category": "Food", "note": "Sample weekly groceries (Demo)", "account": "demo-acc-main", "demo": True},
        {"id": "demo-led-4", "date": _day_offset(-3), "project": "demo-app", "type": "income", "amount": 620.00, "category": "Work", "note": "Sample workshop stipend (Demo)", "account": "demo-acc-main", "demo": True},
        {"id": "demo-led-5", "date": _day_offset(-1), "project": "demo-home", "type": "expense", "amount": 38.88, "category": "Subscriptions", "note": "Sample monthly services (Demo)", "account": "demo-acc-main", "demo": True},
    ]
    goals = [
        {"id": "demo-goal-1", "project": "demo-app", "label": "Monthly target example (Demo — target, not income)", "target": 1200, "unit": "€/mes", "note": "Fictional target bar", "demo": True},
        {"id": "demo-goal-2", "project": "demo-app", "label": "Release public documentation (Demo)", "target": None, "unit": "", "note": "Tracked by project milestones", "demo": True},
    ]
    habits = [
        {"id": "demo-hab-1", "name": "30 min outdoor walk (Demo)", "log": [_day_offset(-4), _day_offset(-3), _day_offset(-1), today], "demo": True},
        {"id": "demo-hab-2", "name": "Zero inbox review (Demo)", "log": [_day_offset(-5), _day_offset(-2), today], "demo": True},
    ]
    weights = [
        {"date": _day_offset(-6), "kg": 74.6, "demo": True},
        {"date": _day_offset(-4), "kg": 74.4, "demo": True},
        {"date": _day_offset(-2), "kg": 74.3, "demo": True},
        {"date": today, "kg": 74.2, "demo": True},
    ]
    foods = [
        {"id": "demo-fd-1", "name": "Oats, berries & yogurt (Demo)", "kcal": 430, "p": 24, "c": 58, "f": 11, "demo": True},
        {"id": "demo-fd-2", "name": "Grilled salmon & rice bowl (Demo)", "kcal": 640, "p": 42, "c": 62, "f": 22, "demo": True},
    ]
    meals = [
        {"id": "demo-ml-1", "date": today, "name": "Oats, berries & yogurt (Demo)", "kcal": 430, "p": 24, "c": 58, "f": 11, "demo": True},
    ]
    paper_trades = [
        {"id": "demo-pt-1", "date": _day_offset(-15), "symbol": "VWCE-PAPER", "side": "buy", "qty": 20, "price": 118.50, "demo": True},
        {"id": "demo-pt-2", "date": _day_offset(-5), "symbol": "VWCE-PAPER", "side": "buy", "qty": 10, "price": 120.10, "demo": True},
    ]
    return {
        "projects": projects,
        "accounts": accounts,
        "budgets": budgets,
        "subscriptions": subscriptions,
        "ledger": ledger,
        "goals": goals,
        "habits": habits,
        "weights": weights,
        "foods": foods,
        "meals": meals,
        "paper_trades": paper_trades,
    }


def apply_demo(data: dict, *, force: bool = False) -> dict:
    """Loads fictional demo data into ``data``. Refuses if real user data exists unless ``force=True``."""
    if not force and has_real_user_data(data):
        raise ValueError("Vault already contains your own records; clear or back up first before loading demo data.")
    clear_demo(data)
    b = demo_bundle()
    # Keep non-empty user projects; drop the empty placeholder "personal" while demo projects are active
    existing = [
        p for p in (data.get("projects") or [])
        if not (p.get("id") == "personal" and not p.get("tasks") and not p.get("milestones") and not p.get("kpis"))
    ]
    data["projects"] = b["projects"] + existing
    for key in ("accounts", "budgets", "subscriptions", "ledger", "goals", "habits"):
        data[key] = list(data.get(key) or []) + b[key]
    h = data.setdefault("health", {})
    for hk in ("weights", "foods", "meals"):
        h[hk] = list(h.get(hk) or []) + b[hk]
    if not h.get("profile"):
        h["profile"] = {"sex": "male", "age": 34, "height_cm": 178, "activity": "moderada", "goal_kcal_delta": -250, "demo": True}
    pf = data.setdefault("portfolio", {"cash": 0, "holdings": [], "paper_trades": [], "paper_start": 10000})
    pf["paper_trades"] = list(pf.get("paper_trades") or []) + b["paper_trades"]
    data["demo_mode"] = True
    return data


def clear_demo(data: dict) -> dict:
    """Removes every record tagged ``demo=True`` and restores an empty Personal project if needed."""
    data["projects"] = [p for p in (data.get("projects") or []) if not p.get("demo")]
    for p in data["projects"]:
        p["tasks"] = [t for t in (p.get("tasks") or []) if not t.get("demo")]
    if not data["projects"]:
        p0 = DEFAULT_PROJECTS[0]
        data["projects"] = [{
            "id": p0["id"],
            "name": p0["name"],
            "letter": "P",
            "color": p0["color"],
            "status": "active",
            "kind": "Project",
            "description": "",
            "folder": "",
            "repo_paths": [],
            "spike": False,
            "runs": "",
            "links": [],
            "kpis": [],
            "milestones": [],
            "tasks": [],
        }]
    for key in ("accounts", "budgets", "subscriptions", "ledger", "goals", "habits"):
        data[key] = [x for x in (data.get(key) or []) if not x.get("demo")]
    h = data.get("health") or {}
    for hk in ("weights", "foods", "meals"):
        if hk in h:
            h[hk] = [x for x in (h.get(hk) or []) if not x.get("demo")]
    if isinstance(h.get("profile"), dict) and h["profile"].get("demo"):
        h["profile"] = {}
    pf = data.get("portfolio") or {}
    if "holdings" in pf:
        pf["holdings"] = [x for x in (pf.get("holdings") or []) if not x.get("demo")]
    if "paper_trades" in pf:
        pf["paper_trades"] = [x for x in (pf.get("paper_trades") or []) if not x.get("demo")]
    data["demo_mode"] = False
    return data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Generate an empty or fictional-demo Cage vault JSON (stdlib only).")
    ap.add_argument("--demo", action="store_true", help="Include clearly-labeled fictional demo records")
    ap.add_argument("--name", default="Alex Demo", help="Profile display name (default: Alex Demo)")
    ap.add_argument("--currency", default="EUR", choices=CURRENCIES, help="Display currency")
    ap.add_argument("--out", default="-", help="Output JSON file path, or '-' for stdout")
    args = ap.parse_args(argv)
    payload = seed(
        args.name,
        Path("/nonexistent-cage-demo-settings.json"),
        currency=args.currency,
        demo=args.demo,
    )
    rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if args.out == "-":
        sys.stdout.write(rendered)
    else:
        Path(args.out).write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
