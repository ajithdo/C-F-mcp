---
description: "Install supra with uv, add the Chromium it drives through Playwright, and sign in to Google Flow once. Requirements and a check that it works."
---

# Installation

## Requirements

- A Google account with Flow access — every video generation bills your own Flow credits, and images count against a daily image quota (a paid AI Pro/Ultra plan only affects credit allowances).
- [`uv`](https://docs.astral.sh/uv/) to install the tool.
- A Chromium the browser transport can drive (installed via Playwright, below).
- A display for the one-time browser login (headless CI without a prerecorded profile won't work — see [Known issues](KNOWN_ISSUES.md)).

## Install the CLI

```bash
uv tool install git+https://github.com/ajithdo/C-F-mcp
```

This puts `supra` on your `PATH`. Verify:

```bash
supra --version
```

## Install the browser engine

supra drives Flow through a real Chrome session managed by Playwright. Install Chromium once:

```bash
uv tool run --from git+https://github.com/ajithdo/C-F-mcp playwright install chromium
```

!!! note "Why a browser at all?"
    Google's auth + reCAPTCHA stack rejects Playwright's bundled Chromium in most headless setups, so supra uses a headed browser transport (`ui_automation`). This is the project's defining trade-off — it works end-to-end against live Ultra/Pro accounts, but needs a saved profile and a display for the first login. See [Known issues](KNOWN_ISSUES.md).

## Configuration

- **Output directory** — CLI outputs default to `supra` in your platform's Downloads folder, typically `~/Downloads/supra`; override with `SUPRA_CLI_OUTPUT_DIR`. Scripts/tests write to `./tmp/`.
- **Batch pacing** — `SUPRA_CLI_JITTER_RANGE` (or `--jitter MIN-MAX`) tunes the delay between batch submissions.
- **Environment** — copy the project's `.env.template` to **`.env`**, either beside where you run `supra` or at `$SUPRA_CLI_HOME/.env`; the CWD one wins on conflict. It lists every variable. Both are gitignored; never commit either. A `.env.local` is **not** read by supra.

## Upgrade

```bash
supra update            # runs the installer that put supra here: uv tool / pipx / pip
supra update --check    # only report installed vs latest
```

Every other command shows a banner when a newer release is on PyPI (`SUPRA_CLI_UPDATE_CHECK=0`
silences it). Installed from a checkout? `supra update` refuses (exit 11) — `git pull` and
reinstall instead. Full behaviour: [USAGE § `supra update`](USAGE.md#supra-update).

Next: [**Authentication →**](AUTHENTICATION.md).
