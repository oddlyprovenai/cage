<!-- generated-by: gemini-ultra -->
# Cage User Guide

Cage is a local-first, encrypted personal dashboard ("Life OS") for macOS. It organizes your projects, money, subscriptions, health logs, shared AI memory, and a paper-only investing research notebook inside a single encrypted vault on your own machine.

---

## 1. Core Guarantees

- **Encrypted on disk (`AES-256-GCM` + `scrypt`)**: Everything you enter is stored in `~/.cage/vault.json` encrypted with a Data Encryption Key (DEK) wrapped by your password via `scrypt`. Without your password, the vault cannot be decrypted.
- **Loopback-only (`127.0.0.1`)**: The Python `stdlib` HTTP server binds strictly to `127.0.0.1` (default port `8787`), enforces `Host` and `Origin` checks, requires a per-session `HttpOnly; SameSite=Strict` cookie plus `X-Cage-CSRF` header, and serves a strict `Content-Security-Policy` with zero inline scripts or external CDNs.
- **Zero background bloat (`0 MB` when closed)**: Cage registers an on-demand macOS `launchd` user agent (`RunAtLoad=false`, `KeepAlive=false`). When you close your browser tab and stop interacting for 2 minutes (`IDLE_EXIT=120`), the server wipes the in-memory key and exits cleanly (`0 MB` RAM when closed, `~20 MB` locked, `~23 MB` open).
- **Provenance on every figure**: Every numeric card displays a provenance badge showing *where* the figure came from, *when* it was read, and whether it is `up to date`, `outdated`, `no data`, or `differs` across sources. Goals are always labeled as **targets**, never counted as actual income.
- **Paper-only investing by default**: Real-money execution paths remain locked off by default. In our walk-forward tests across 42 strategy variants, the best candidate reached a deflated Sharpe ratio of `0.20` and returned `-0.3%` out of sample versus `+11.4%` for simple buy-and-hold after costs—so Cage tells you honestly when there is no measured edge.

---

## 2. Installation & First-Run Setup

### One-command install on macOS (macOS 12+, Python 3.10+)

```text
lab@mac-studio ~ % git clone https://github.com/oddlyprovenai/cage.git && cd cage && ./install.sh
```

What `./install.sh` sets up:
1. Copies the application code into `~/Library/Application Support/Cage/app` and creates an isolated `.venv` with `cryptography>=42`.
2. Creates `~/.cage` (`chmod 700`) to store your encrypted vault and daily backups.
3. Registers `~/Library/LaunchAgents/org.cage.server.plist` as an **on-demand** service (never starts on boot on its own).
4. Installs `~/Applications/Cage.app` (and a Desktop shortcut) bearing the Cage icon.

### First-run onboarding (zero data required)

1. **Open `Cage.app`** from `~/Applications` or your Desktop. If the local server is asleep, `Cage.app` wakes `org.cage.server` via `launchctl kickstart` and opens `http://127.0.0.1:8787/#setup=<one-time-token>`.
   - *Running directly from Terminal?* If you start `python3 server.py` manually and visit `http://127.0.0.1:8787/`, Cage prompts for the one-time setup code stored in `~/.cage/setup-token` (`cat ~/.cage/setup-token`). The file is deleted the moment your vault is created.
2. **Choose your name, currency (`EUR`, `USD`, or `GBP`), and password** (minimum 12 characters). Your initial is rendered dynamically into the Cage brand mark (`/logo.svg`).
3. **Pick your starting workspace**:
   - **Start empty (real vault)** *(default)*: Creates a clean vault with a single empty `Personal` project and a step-by-step **Welcome** checklist on **Today**.
   - **Load sample demo data (fictional)**: Populates clearly labeled `(Demo)` sample projects, accounts, budgets, subscriptions, habits, health logs, and paper trades so you can explore every chart immediately. Click **Clear demo data** in the orange banner (or in **Account**) at any time to remove all `(Demo)` items in one click.

### Generating sample JSON from the CLI

You can inspect the exact schema or generate a standalone fictional seed file without starting the server or loading any third-party packages:

```text
lab@mac-studio ~ % python3 seed.py --demo --name "Alex Demo" --currency EUR --out demo-vault-preview.json
```

---

## 3. Navigating Every Tab

| Tab | Purpose & Key Workflows |
|---|---|
| **Today** | Daily briefing: quick task entry (`Enter`), overdue/due-today/in-progress counters, active milestones, real recorded monthly income, upcoming subscription renewals, and connection status. |
| **Connect** | Step-by-step connection wizard for optional read-only integrations (IMAP email, private `.ics` calendar URL, macOS Reminders, iPhone Health `export.zip`, bank CSV statements, offsite backup path, and optional Blockchair API key). Every card includes an instant **Test** button. |
| **Projects** | Kanban board (`To Do`, `In Progress`, `Done`), project milestones, custom KPI sparklines, local Git commit history (last 180 days, read-only inside `$HOME`), and read-only Obsidian project notes. |
| **Finances** | Checking, savings, cash, and debt accounts; monthly category budgets with 80% / 100% alerts; cash-flow charts; and browser-local bank CSV import with duplicate detection and CSV formula-injection protection. |
| **Subscriptions** | Tracks recurring weekly, monthly, quarterly, and yearly charges; flags renewals due in the next 7 days; highlights low/unused services ("Cancellation candidates"); and converts expected renewals into recorded ledger expenses in one click. |
| **Health** | Mifflin-St Jeor TDEE & macro targets, 7-day moving-average weight trend, food library, weekly meal planner, water tracking, and read-only import of Apple Health `export.zip` from `~/Downloads`. |
| **Investment / Agent** | Educational risk-profile quiz, target vs. actual asset allocation, paper-trading simulator, and walk-forward research studies with deflated Sharpe ratios. Real-money modes stay locked off by default. |
| **Memory & Benchmark** | Two-tier AI memory (`~/.cage/memory/` plain-text project context for local models vs. encrypted vault secrets that never leave the server) plus a read-only viewer for [SPIKE](https://github.com/oddlyprovenai/spike) specialist evaluations (`13` specialists sharing a `Qwen3.5-4B` base; `1` adapter accepted by its gate so far; blind router holdout `116/130 = 0.89`). |
| **Assistant** | Chat with any OpenAI-compatible **local** server on `127.0.0.1` / `localhost` (`SPIKE`, `llama.cpp`, `Ollama`, `LM Studio`). Non-local endpoints and HTTP redirects are rejected by code. Automatically pauses AI calls when free RAM drops below `3.0 GB` (`MIN_FREE_GB`) and falls back to deterministic rule-based suggestions. |
| **Reports & Account** | 12-month income vs. expense breakdown, CSV export, profile & currency settings, auto-lock timer (`1`–`240` min), revocable CLI access (`hq.py`), encrypted vault export, and offsite daily backups with automatic restore verification. |

---

## 4. Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `1` – `9` | Jump directly to tabs 1 through 9 |
| `n` | New task modal |
| `g` | Quick expense modal |
| `a` | Quick add menu (expense, task, subscription, meal, weight, KPI, goal, project) |
| `⌘K` / `Ctrl+K` | Global search palette (projects, tasks, sections, transactions) |
| `?` | Open interactive Cage Guide & module checklists |
| `Esc` | Close active modal, palette, or tour |

---

## 5. Backups, Updates & Troubleshooting

- **Updating Cage**: Pull the latest commits and re-run `./install.sh`. Your encrypted `~/.cage` directory is never overwritten.
- **Daily & Offsite Backups**: On sign-in and save, Cage rotates up to 30 daily encrypted snapshots in `~/.cage/backups/daily/` and (if configured in **Account → Backups**) up to 14 copies on an external USB volume or iCloud Drive, running a real decryption restore check on every backup.
- **"Cage shut down due to inactivity"**: By design, Cage exits after 2 minutes with no active session so it consumes `0 MB` when closed. Launch **Cage.app** again to wake it up.
- **Forgotten password**: Because Cage uses envelope encryption (`AES-256-GCM` + `scrypt`) with zero cloud escrow, a lost password cannot be reset. Keep your password in a trusted password manager or offline safe.
