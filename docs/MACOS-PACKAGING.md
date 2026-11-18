<!-- generated-by: gemini-ultra -->
# macOS `.app` Launcher & Packaging Guide

Cage ships as a zero-daemon desktop web app for macOS: a lightweight `Cage.app` bundle wakes an on-demand `launchd` user agent (`127.0.0.1:8787`), opens your default browser, and lets the Python server shut itself down to **0 MB RAM** after 2 minutes of inactivity.

This document explains how `Cage.app` and `install.sh` work, how to customize or rebuild the `.app` bundle and `.icns` icon using native macOS tools, and how to optionally sign, notarize, or package Cage into a distributable `.dmg` archive.

---

## 1. Bundle Architecture (`brand/Cage.app`)

```text
brand/Cage.app/
└── Contents/
    ├── Info.plist          # Bundle metadata (org.cage.app, LSUIElement=true)
    ├── MacOS/
    │   └── Cage            # POSIX shell launcher (wakes org.cage.server & opens URL)
    └── Resources/
        └── Cage.icns       # Multi-resolution macOS icon
```

### Why `LSUIElement = true`?
`Info.plist` sets `<key>LSUIElement</key><true/>` so `Cage.app` acts as an instant launcher without leaving an idle wrapper process or duplicate icon bouncing in the Dock. Once `Cage` wakes `org.cage.server` and opens `http://127.0.0.1:8787`, the launcher script exits immediately (`0 MB`).

### How the launcher script works (`Contents/MacOS/Cage`)
1. Checks whether `http://127.0.0.1:${CAGE_PORT:-8787}/api/state` responds (`curl -s --noproxy '*'`).
2. If asleep, runs `launchctl kickstart "gui/$(id -u)/org.cage.server"` to start the Python server on demand.
3. Polls loopback readiness for up to ~9 seconds (`30 × 0.3s`).
4. On first run (when `~/.cage/setup-token` exists), opens `http://127.0.0.1:8787/#setup=<token>` so you can create your vault password immediately; on subsequent runs, opens `http://127.0.0.1:8787/`.

---

## 2. On-Demand `launchd` Service (`install.sh`)

`./install.sh` installs Cage outside `~/Downloads` (because macOS TCC restricts `launchd` background jobs from reading inside `~/Downloads`):

| Path | Role |
|---|---|
| `~/Library/Application Support/Cage/app/` | Installed server, `web/` static files, and isolated `.venv` (`cryptography>=42`) |
| `~/.cage/` (`chmod 700`) | Encrypted `vault.json`, `meta.json`, `backups/`, and `server.log` |
| `~/Library/LaunchAgents/org.cage.server.plist` | On-demand user service (`RunAtLoad=false`, `KeepAlive=false`, `Nice=5`, `LowPriorityIO=true`) |
| `~/Applications/Cage.app` | User-space macOS application bundle (Spotlight & Launchpad indexed) |
| `~/Desktop/Cage.app` | Symbolic link to `~/Applications/Cage.app` |

### Memory profile
- **Closed**: `0 MB` (`org.cage.server` is not running; `reaper()` exits after `CAGE_IDLE_EXIT=120` seconds with no active session).
- **Locked / Open**: `~20 MB` locked, `~23 MB` unlocked (`Python 3` stdlib + `cryptography`).
- **Optional 24/7 Paper Agent (`./install.sh --with-agent`)**: Registers `org.cage.agent.plist` (`~25 MB` while active) for scheduled paper-only market/news snapshots. Real-money execution stays locked off.

---

## 3. Rebuilding `Cage.icns` from Source (macOS Native Tools)

If you customize `brand/cage-logo.png` (a `1024×1024` PNG), regenerate `Cage.icns` with macOS built-in `sips` and `iconutil` (zero third-party dependencies):

```text
lab@mac-studio ~ % mkdir -p Cage.iconset
lab@mac-studio ~ % for sz in 16 32 128 256 512; do
  sips -z $sz $sz brand/cage-logo.png --out "Cage.iconset/icon_${sz}x${sz}.png" >/dev/null
  dbl=$((sz * 2))
  sips -z $dbl $dbl brand/cage-logo.png --out "Cage.iconset/icon_${sz}x${sz}@2x.png" >/dev/null
done
lab@mac-studio ~ % iconutil -c icns Cage.iconset -o brand/Cage.app/Contents/Resources/Cage.icns
lab@mac-studio ~ % rm -rf Cage.iconset
```

---

## 4. Optional Code Signing, Notarization & `.dmg` Packaging

When building locally via `./install.sh`, macOS runs `Cage.app` without Gatekeeper quarantine because the files are created locally on your machine. If you build a downloadable `.dmg` or `.zip` release for other macOS users, sign and notarize the bundle with an Apple Developer ID Application certificate:

### Step 1 — Ad-hoc sign (local testing) or Developer ID sign (release)

```text
lab@mac-studio ~ % chmod +x brand/Cage.app/Contents/MacOS/Cage
lab@mac-studio ~ % # Local ad-hoc signature (no Apple Developer account required):
lab@mac-studio ~ % codesign --force --deep --sign - brand/Cage.app
lab@mac-studio ~ % codesign --verify --verbose brand/Cage.app
```

For public distribution with an Apple Developer ID certificate (set `DEVELOPER_ID_APP` in your local environment, never commit certificates or team IDs to Git):

```text
lab@mac-studio ~ % codesign --force --options runtime --timestamp \
  --sign "$DEVELOPER_ID_APP" brand/Cage.app
```

### Step 2 — Create a clean `.dmg` installer image

To distribute a self-contained installer folder containing `Cage.app`, `install.sh`, and the source tree:

```text
lab@mac-studio ~ % mkdir -p dist/Cage-Installer
lab@mac-studio ~ % cp -R README.md LICENSE install.sh server.py vault.py seed.py signals.py \
  obsidian.py research.py hq.py inbox.py lifesrc.py offsite.py memory.py benchmark.py \
  web trading benchmarks evals brand dist/Cage-Installer/
lab@mac-studio ~ % hdiutil create -volname "Cage" -srcfolder dist/Cage-Installer \
  -ov -format UDZO dist/Cage-0.1.0-macos.dmg
```

### Step 3 — Notarize & staple (public releases only)

```text
lab@mac-studio ~ % xcrun notarytool submit dist/Cage-0.1.0-macos.dmg \
  --keychain-profile "notary-profile" --wait
lab@mac-studio ~ % xcrun stapler staple dist/Cage-0.1.0-macos.dmg
```

---

## 5. Clean Uninstall

To remove the installed app and `launchd` services while keeping (or optionally deleting) your encrypted vault:

```text
lab@mac-studio ~ % launchctl bootout "gui/$(id -u)/org.cage.server" 2>/dev/null || true
lab@mac-studio ~ % launchctl bootout "gui/$(id -u)/org.cage.agent" 2>/dev/null || true
lab@mac-studio ~ % rm -f ~/Library/LaunchAgents/org.cage.server.plist ~/Library/LaunchAgents/org.cage.agent.plist
lab@mac-studio ~ % rm -rf ~/Applications/Cage.app ~/Desktop/Cage.app ~/Library/Application\ Support/Cage
```

Your encrypted data remains untouched in `~/.cage` until you explicitly back it up and remove `~/.cage` yourself.
