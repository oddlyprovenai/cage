<!-- generated-by: gemini-ultra -->
# Contributing to Cage

Thank you for helping improve Cage. Cage is built around strict privacy, memory-footprint, and honesty invariants—every pull request must keep these guarantees intact.

## Non-Negotiable Architecture & Security Rules

1. **Loopback-only (`127.0.0.1`)**: Never bind `server.py` to `0.0.0.0` or weaken `_host_ok()`, `_origin_ok()`, `SameSite=Strict` session cookies, or the `X-Cage-CSRF` header check.
2. **Strict CSP (`web/index.html` & `web/*.js`)**:
   - `Content-Security-Policy` allows `'self'` only—no `'unsafe-inline'`, no `'unsafe-eval'`, and no external fonts, scripts, or analytics.
   - Never add inline `<script>` blocks, inline `style="..."` attributes, or `http://` / `https://` URLs inside `web/index.html` (enforced by `tests/test_server.py::test_no_inline_scripts_or_styles_in_page`).
   - Any new frontend script in `web/` must be added to `STATIC` in `server.py`, `web/index.html`, and `install.sh`.
3. **0 MB Closed / ~23 MB Open Footprint**:
   - Do not add background daemons that run by default or heavy runtime Python/JS frameworks.
   - `server.py` must import cleanly in an isolated Python process **without** eagerly loading `cryptography` or `urllib.request` (enforced by `test_starts_without_cryptography_loaded`).
4. **Provenance & Honest Numbers**:
   - Every UI `.card` displaying currency, percentages, weights, or decimal figures must render a `M.prov(...)` provenance chip (or carry `data-noprov="reason"` when showing static controls).
   - Goals are targets, never counted as income.
   - Real-money trading stays **off and locked** by default; paper simulation and honest out-of-sample metrics (deflated Sharpe, buy-and-hold comparison) come first.
5. **Zero Personal Data (OPSEC)**:
   - Never commit personal names, usernames, absolute home-directory paths, emails, hostnames, API keys, or real screenshots. Use generic terminal prompts (`lab@mac-studio ~ %`) and fictional `(Demo)` data.

## Local Development & Offline Test Suite

```text
lab@mac-studio ~ % python3 -m venv .venv
lab@mac-studio ~ % .venv/bin/pip install "cryptography>=42" "solders>=0.21" "mnemonic>=0.21" "base58>=2.1" "numpy>=1.26" "scikit-learn>=1.4" "scipy>=1.11" "pytest>=8"
lab@mac-studio ~ % for f in web/*.js; do node --check "$f"; done
lab@mac-studio ~ % node tests/test_engine.mjs && node tests/test_prov.mjs
lab@mac-studio ~ % CAGE_OFFLINE=1 .venv/bin/python -m pytest -q
```

All tests must pass offline (`CAGE_OFFLINE=1`) before opening a pull request.

## License

Contributions are licensed under the [Apache License 2.0](LICENSE).
