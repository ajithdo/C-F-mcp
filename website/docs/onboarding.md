---
description: "From install to your first AI-generated Google Flow image in about five minutes with supra, or hand the whole setup to your AI assistant."
---

# Onboarding

From install to your first AI-generated image in about 5 minutes — or hand the whole thing to your AI assistant.

!!! warning "Before you begin"
    supra is an **independent project, not affiliated with Google**. It drives a headed browser on *your own* Google Flow session — treat it as your own account risk. It works with any Google account that has Flow access, and every video generation bills your Flow credits (images spend none but count against a daily image quota).

## Prerequisites

- Python 3.11+ (`uv` installs a managed Python — no global install needed)
- A Google account with Flow access (a paid AI Pro/Ultra plan only affects credit allowances)
- Google Chrome installed
- A display for the one-time browser login

---

## Step 1 — Install

Install the CLI:

```bash
uv tool install git+https://github.com/ajithdo/C-F-mcp
```

Install Chromium (one-time, required by the browser transport):

```bash
uv tool run --from git+https://github.com/ajithdo/C-F-mcp playwright install chromium
```

Verify the installation:

```bash
supra --version
```

```
supra, version X.Y.Z
```

---

## Step 2 — Authenticate

Use `--browser chrome` — the default `auto` picks the same real Chrome when it is installed, and only this strategy marks the profile as a real-Chrome profile.

```bash
supra auth login --browser chrome
```

A Chrome window opens at the Flow sign-in page. Sign in with your Google account (2FA included) and keep going until the Flow editor loads — **supra closes the window for you** and verifies the session automatically. Closing it yourself also works.

```
Session saved.
Profile dir: ~/.local/share/supra/profile_default
Renamed profile from default to your-name (derived from Google account).
```

On first run, the profile is created as `default` then auto-renamed to your email's local-part (e.g. `your.name@gmail.com` → `your-name`). Single-account users never have to think about profiles. To use a custom name, pass `--profile myname`.

---

## Step 3 — Generate

### Your first image

Generate a text-to-image with the `--tool creative-director` flag, which expands your prompt with Google's 5-component formula before any credits are spent. Prompt tools call an LLM, so set `SUPRA_CLI_LLM_API_KEY` first ([configuration](CONFIGURATION.md#supra_cli_llm_api_key)).

```bash
supra image t2i \
  "a lighthouse in a storm, moody, cinematic" \
  --tool creative-director
```

```
Flow project created: project/abc123
Generating images…
✓ ~/Downloads/supra/images/2026-07-20/8f3a1b2c_1.png
```

Files are saved to the output directory automatically — by default `~/Downloads/supra/images/`. Route outputs to S3, MinIO, or GCS with [external storage](EXTERNAL_STORAGE.md).

### Turn it into a video

Turn that still into an 8-second Veo clip. This step costs 1 Veo credit.

```bash
supra video i2v \
  ~/Downloads/supra/images/2026-07-20/8f3a1b2c_1.png \
  "slow cinematic push-in" \
  --aspect 9:16
```

```
Generating video… (~60-90s)
✓ ~/Downloads/supra/videos/2026-07-20/9e4d7f2a.mp4
```

Video outputs land in `~/Downloads/supra/videos/`.

---

## Step 4 — Success!

Your first generation is ready. Image generations are free — only Veo video costs credits.

**Try next:**

- `supra video t2v "..."` — text-to-video
- `supra character create` — reusable face + body reference
- `supra image batch` — manifest-driven batch generation
- `supra mcp run` — let your AI assistant drive it

---

## Troubleshooting

If something goes wrong on this path, here are the most common errors and exactly how to fix them.

### AuthBrowserRejectedError (exit 14)

Google's sign-in rejected the login browser for advertising automation (`navigator.webdriver`).

**Fix:** Install Google Chrome from [chrome.com](https://chrome.com), then restart your terminal and run:

```bash
supra auth login --browser chrome
```

### No profiles found (exit 2)

You ran a generation command before authenticating.

**Fix:** Run the one-time login first:

```bash
supra auth login --browser chrome
```

### Authentication expired (exit 3)

Your browser session is no longer valid.

**Fix:** Re-authenticate:

```bash
supra auth login --browser chrome
```

### Profile locked (exit 11)

Another process holds this profile directory.

**Fix:** Close any running `supra serve` daemon or stray Chrome windows, then retry.

---

## Let your assistant drive it

Everything above, an agent can do for you. Start the MCP server and point Claude Code, Cursor, Codex, or VS Code at it.

```bash
supra mcp run
```

```
serving over stdio:
  • supra_generate_image
  • supra_generate_video
ready — your assistant can drive Flow.
```

Just ask in plain language — the agent picks the model, aspect, and prompt tooling. See [Agent-driven](agents.md) for the full setup.

---

## Where to next

- [**Authentication →**](AUTHENTICATION.md) — profiles, reCAPTCHA, and the headed-browser transport in depth.
- [**User Guide →**](USER_GUIDE.md) — 15 task-oriented walkthroughs.
- [**Agent-driven (MCP) →**](agents.md) — wire supra into your agent.
- [**Known issues →**](KNOWN_ISSUES.md) — WAF/403 pacing, credit traps, and current limitations.
