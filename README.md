<!-- mcp-name: io.github.ajithdo/supra -->

# supra: MCP server and CLI for Google Flow (Veo 3.1, Omni, Nano Banana)

**English** | [简体中文](https://github.com/ajithdo/C-F-mcp/blob/main/README.zh-CN.md)

> **supra is an open-source MCP server and command-line tool that automates [Google Flow](https://labs.google/fx/tools/flow).** It generates Veo 3.1 and Omni video and Nano Banana and Imagen images from Claude Code, Claude Desktop, Cursor, Codex, VS Code or your terminal, billed to your own Google account's Flow credits. Use it as a Google Flow CLI or a Veo MCP server. Install it from GitHub with `uv tool install git+https://github.com/ajithdo/C-F-mcp` (MIT, macOS, Windows and Linux).

> Based on [gflow-cli](https://github.com/ffroliva/gflow-cli) by ffroliva (MIT).

[![CI](https://github.com/ajithdo/C-F-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/ajithdo/C-F-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Status: beta](https://img.shields.io/badge/status-beta-blue.svg)](docs/PROJECT_STATUS.md)
[![GitHub: ajithdo/C-F-mcp](https://img.shields.io/badge/GitHub-ajithdo%2FC--F--mcp-181717?logo=github)](https://github.com/ajithdo/C-F-mcp)

<!-- Gold sponsors appear here: filled by scripts/ci/update_sponsors.py, empty until there is one. -->
<!-- sponsors-gold:start -->

<!-- sponsors-gold:end -->

**Why it exists: automation.** supra lets agents, harnesses and scripts generate images and videos on a user's own Google Flow account, predictably, and spend the credits the user pays for along a correct, accountable path. For these users Flow's web interface is noise. The browser is used only where it is strictly necessary, to mint the reCAPTCHA token each request carries, and it runs headless by default; the measured request shapes then go to Flow over direct HTTP. Which commands use a browser, and how, is listed per command in [BROWSER_MODES](docs/BROWSER_MODES.md). The remaining limits are stated under [Architecture & current limitations](#architecture--current-limitations).

<!-- browser-modes-table -->

Which commands open a browser, with the default `SUPRA_CLI_BROWSER_VISIBILITY=auto` (copied from [BROWSER_MODES](docs/BROWSER_MODES.md), the single source):

**Headless** (direct HTTP; the browser only mints the reCAPTCHA token)

| Command | Browser mode in v0.112.0 | Why |
|---|---|---|
| `image t2i` | headless | Text-to-image with `nano2` (any aspect, count 1-4), or `nano2-lite` / `nano-pro` at 9:16, count 1, no reference: the measured image shapes |
| `image generate` | headless | Resolves to `t2i` or `i2i`; the same rules apply to the resolved command |
| `image i2i` | headless | With `nano2` and exactly one in-project reference, or one saved character passed as `--reference-entity` with its `--reference-entity-name` (count 1-4) |
| `run` | per row | Each image row routes on its own shape; a row with a `"ref"` or a character takes the UI path, and a run with any UI row launches headed for the whole run |
| `video t2v` | headless | `--model omni-1.2-flash --duration 4 --resolution 360p`, 9:16 or 16:9, count 1: the measured text-to-video key. With no `--model`, the key is built from the model selected in the account's Flow settings, and the command goes direct when that selection forms a measured key |
| `video i2v` | headless | A **local** start frame, 9:16, the default model (Veo 3.1 Lite) or `--model veo-lite`, no `--duration` / `--resolution`: the measured image-to-video key. A JPEG whose EXIF orientation is a quarter turn (a phone photo taken upright) takes the UI path |
| `video generate` | headless | Resolves to `t2v` / `i2v` / `r2v`; the rules of the resolved command apply |
| `video upscale` | headless | A catalogued clip with a workflow id and a 16:9 or 9:16 aspect, any model: 1080p and 720p over Flow's export request (token minted in the browser), the 720p original and the 270p GIF read with no token. 4K goes the same way by decision, not measured (no Ultra account; spends credits); with `SUPRA_CLI_MAX_CREDITS` set it keeps the menu ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `image upscale` | headless | 2K over Flow's upscale request with a token minted in the browser, measured on two accounts, 0 credits ([#1592](https://github.com/ffroliva/gflow-cli/issues/1592)). An account that refuses the headless token is retried once headed. 4K goes the same way by decision (not measured) |
| `video chain` | per clip | Direct when every clip is a measured shape; a chain with any UI clip launches headed for the whole chain |
| `serve` | same rules | The MCP tools and the HTTP endpoint route each request exactly as the CLI does; `browser_visibility` is the per-call twin of `--browser-visibility` |
| `mcp run` | same rules | As `serve` |

**Headless** (Flow's UI, measured headless)

| Command | Browser mode | Why |
|---|---|---|
| `video extend` | headless on `flow.google.com`; headed on labs.google | Drives Flow's Extend control; a billed headless extend was measured ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)). `SUPRA_CLI_TRANSPORT=ui_automation` keeps it headed |
| `media trash` | none or headless | Sent with no browser when the direct read is available; otherwise from a flow.google.com page, measured headless ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)). Also `media restore`. `SUPRA_CLI_TRANSPORT=ui_automation` keeps the page fallback headed |
| `image i2i --ref` | headless with one local file | One local reference file in an existing project, on a request that would go direct once the file is uploaded: a new file is uploaded and generated directly, a file already in the project is attached through Flow's UI, both from a headless browser ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)). More files, another reference, a character or an unmeasured model keep it headed |
| `image upload --project` | headless into an existing project | The same upload a local `image i2i --ref` file takes; it follows that row by decision ([#1200](https://github.com/ffroliva/gflow-cli/issues/1200)). Without `--project` the new project is created in Flow's UI, headed |
| `video upscale --scale 720p` (menu) | headless on `flow.google.com` | A clip the direct row does not cover drives the download menu; 720p and the 270p GIF measured headless, 0 credits ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `video upscale --scale 4k` (menu) | headless on `flow.google.com` (not measured) | A clip the direct row does not cover, or a capped 4K. Ultra only; spends credits on the click; follows the measured menu path by decision ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `video t2v --max-credits` | headless when only the cap needs the UI | A capped explicit measured key (for example `--model omni-1.2-flash --duration 4 --resolution 360p`) reads Flow's quote headless ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `video r2v --ref` | headless with one local image | A reference-to-video from exactly one local image (no saved asset, character or `@` mention, one output) runs Flow's composer headless; measured headless against a headed control, and a billed headless run completed ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `movie run` | headless for a plain movie | A manifest with no characters and no instruction cards runs each scene through Flow's composer headless; a billed headless run and the e2e completed ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |

**Headed** (Flow's UI)

| Command | Browser mode in v0.112.0 | Why |
|---|---|---|
| `auth login` | headed | Interactive sign-in; needs a display once |
| `auth accept-upload-terms` | headed | The account owner records Flow's video upload terms once per profile, in a terminal; headless persistence of the value is unmeasured |
| `image batch` | headed | The stay-mounted UI batch drives the composer; on an account served flow.google.com, supra cannot drive it yet (exit 36, [#639](https://github.com/ffroliva/gflow-cli/issues/639)) |
| `image upscale` (menu) | headed | The download menu runs under the kill switch, with a proxy, or when the direct request could not be sent (labs.google sends `upsampleImage` from a headed browser instead); headless was refused on one of two accounts while headed passed ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `movie run` (with characters or instruction cards) | headed | Characters and instruction cards are set up in Flow's UI, which is not measured headless |
| agent-only composer | the command's own launch (unmeasured) | Recognised only after the page loads, so it runs in the browser the command launched; no account available was served it ([#799](https://github.com/ffroliva/gflow-cli/issues/799)), so headless on it is unmeasured |
| `video r2v` (other shapes) | headed | Two or more references, a saved asset, a character or an `@` mention is not measured headless |
| `video edit` | headed | On an account served flow.google.com, the edit driver reaches the checked `jIps6` request with the submit aborted: for an existing clip by media id, headed in a $0 e2e and headless in a $0 spike; for a local clip, headed in the $0 e2e only (2026-12-08, [#1605](https://github.com/ffroliva/gflow-cli/issues/1605)); a billed headless edit is unmeasured |
| `video i2v --end-frame` | headed | Not a measured shape; a billed headless run was refused while headed completed ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |
| `video upscale --scale 1080p` (menu) | headed | 1080p of a clip the direct row does not cover drives the download menu; not measured headless |
| `scene create` | headed | Scenes are built in the UI |
| `scene show` | headed | Reads the scene in the UI |
| `character create` | headed | Character creation is a UI surface |
| `character list` | headed | Reads the project's characters in the UI (also `character show` and `character rm`) |
| `instructions add` | headed | Agent-mode instruction cards are a UI surface (every `instructions` subcommand) |
| `project create` | headed | Creates the project in the UI (also `project rename`); with `SUPRA_CLI_WIRE_WRITES=1` (off by default) a standalone create sends Flow's create request with no browser ([BROWSER_MODES](docs/BROWSER_MODES.md)) |
| `doctor --composer` | headed | Opens one project and reads which composer rendered, clicking nothing on the project page; plain `doctor` opens no browser |
| `video t2v --max-credits` (other shapes) | headed | A credit-capped video of an unmeasured shape reads Flow's quote in the UI; direct video has no wire quote |

**No browser**

| Command | Browser mode in v0.112.0 | Why |
|---|---|---|
| `video assemble` | none | Local ffmpeg processing |
| `video captions` | none | Local ffmpeg processing |
| `video transcribe` | none | Calls the configured transcription endpoint |
| `voice tts` | none | Calls the configured text-to-speech service |
| `audio narrate` (deprecated) | none | Calls the configured text-to-speech service |
| `docs` | none | Bundled documentation |
| `data list` | none | Local catalog (every `data` subcommand except `data sync`) |
| `data sync` | none on flow.google.com; headed on labs.google | Project titles, then captions and presence, read directly on flow.google.com ([#1799](https://github.com/ffroliva/gflow-cli/issues/1799), [#1815](https://github.com/ffroliva/gflow-cli/issues/1815)); on labs.google, reads each project in the profile's browser |
| `telemetry status` | none | Local settings and one weekly upload (every `telemetry` subcommand) |
| `update` | none | Runs the installer |
| `models list` | none | Live retirement dates, read at most once a day through the default profile (its cookies); the static table is the fallback; `--refresh` forces a read (also `models show`) |
| `capabilities` | none | Static capability report |
| `cancel` | none | Local job queue |
| `auth renew` | none or headless | Refreshes saved sessions headlessly, with no sign-in |
| `credits user` | none or headless | Read directly when the saved session is accepted; otherwise in the profile's browser (also `credits list`) |
| `video upscale` | none, else as above | The 270p GIF, the 720p original and an export Flow already holds are read directly with the saved session; anything needing a token runs headless, and so does any failed read ([#1554](https://github.com/ffroliva/gflow-cli/issues/1554)) |

A direct submit that Flow refuses as unusual activity is retried **once** from a new headless browser; a second refusal is final, and a headed window opens only when `--browser-visibility headed` (or `SUPRA_CLI_BROWSER_VISIBILITY=headed`) is set. Measured on Windows; macOS and Linux are unmeasured. The route rule and the conditions that force the UI path: [BROWSER_MODES](docs/BROWSER_MODES.md).

<!-- /browser-modes-table -->

An independent project, not affiliated with Google. It works on your own signed-in Flow session, so Google's terms apply to your account: read the [DISCLAIMER](DISCLAIMER.md) and [ACCOUNT_SAFETY](docs/ACCOUNT_SAFETY.md).

## supra at a glance

| | |
|---|---|
| **What it is** | One Python package that is both a CLI (`supra`) and an MCP server (`supra mcp run`, `supra serve`) for Google Flow |
| **Agent surface** | **35 MCP tools** plus resources and prompts, over stdio and Streamable HTTP; listed in the [official MCP Registry](https://registry.modelcontextprotocol.io/) as `io.github.ajithdo/supra` |
| **Terminal surface** | 70+ commands with typed exit codes, most with `--json` output; `supra --help --json` prints the whole tree for agents |
| **Video models** | Veo 3.1 Lite, Fast and Quality; Omni Flash and Omni 1.2 Flash (up to 15 s, up to 7 reference images) |
| **Image models** | Nano Banana 2.1, Nano Banana Pro, Nano Banana 2 Lite, Imagen 4 |
| **Works with** | Claude Code (plugin), Claude Desktop, Cursor, VS Code, Codex, any MCP client, shell scripts and CI |
| **Cost** | Free and MIT-licensed. Video bills your own Flow credits; images spend no credits (they count against a daily image quota) |
| **Maturity** | Releases are listed in the [changelog](https://github.com/ajithdo/C-F-mcp/blob/main/CHANGELOG.md); every release since v0.54.0 is live-verified against real Google Flow before it ships |

## What can supra do?

- **Generate video**: text-to-video, image-to-video with a start and an end frame, and reference-to-video, on Veo 3.1 and Omni (`supra video t2v | i2v | r2v`, or `supra video generate` to pick the mode for you).
- **Make long videos**: `supra video extend --segments N` continues a clip past Flow's 8 s limit with a continuous join, `supra video chain` links shots frame to frame, and `supra scene create` stitches clips server-side for free.
- **Generate images**: text-to-image and image-to-image, 1–4 per call, five aspect ratios (`supra image t2i | i2i`).
- **Keep characters consistent**: `supra character create` makes a reusable Flow Character (face, body, voice), and prompts can mention it as `@Name`.
- **Upscale**: video to 4K where Flow offers it for the item, 1080p or a GIF; images to 2K, or 4K on an Ultra plan.
- **Run batches and pipelines**: JSON batch runs where a row can build on an earlier row (`supra run`), multi-scene films from a manifest (`supra movie run`), and persistent Agent-Mode briefs (`supra instructions`).
- **Rewrite prompts**: `--tool creative-director` and two other built-in prompt tools (`reverse-engineer`, `storyboard`), or your own ([TOOLS](docs/TOOLS.md)).
- **Track spend and media**: the Veo credit balance (`supra credits`), a local media catalog (`supra data`), a health check (`supra doctor`), a bug report drafted from a local incident bundle (`supra feedback`), and output to S3, MinIO or Google Cloud Storage.

Features on the way are tracked in [#1367](https://github.com/ffroliva/gflow-cli/issues/1367).

## How do I connect Claude Code, Cursor or Codex to Google Flow?

Install supra and sign in once, then register the MCP server with your client.

```bash
uv tool install git+https://github.com/ajithdo/C-F-mcp
supra auth login --browser chrome
```

| Client | One step |
|---|---|
| **Claude Code** | `/plugin marketplace add ajithdo/C-F-mcp` then `/plugin install supra@supra` (adds the MCP server plus the `supra` and `video-production` skills) |
| **Claude Desktop** | `supra mcp setup` |
| **Cursor** | `supra mcp setup --target cursor` |
| **VS Code** | `supra mcp setup --target vscode` |
| **Codex** | Skills: from a clone, `codex plugin marketplace add .` then `codex plugin add supra@supra`; MCP: register `supra mcp run` as a stdio server |
| **Any MCP client** | command `uvx`, arguments `supra mcp run`; or `supra serve` for Streamable HTTP at `/mcp` |
| **OpenAI SDK code** | `supra serve`, then `base_url="http://127.0.0.1:8000/v1"`: `POST /v1/images/generations` and `POST /v1/images/edits` with Flow image models, `b64_json` responses, and `GET /v1/models` ([docs/MCP.md](docs/MCP.md#openai-compatible-image-endpoint)) |

The Claude Code plugin ships disabled, because enabling it starts a server that can spend your Veo credits. For a hard guarantee, register `supra mcp run --no-spend`, which never registers the credit-spending tools. Full setup: [docs/MCP.md](docs/MCP.md).

## 60-second quick start

**Before you install**, check that you have:

- Python 3.11 or newer (`uv tool install` fetches it) and [`uv`](https://docs.astral.sh/uv/getting-started/installation/);
- Google Chrome (it mints the reCAPTCHA token, headless by default, and hosts the sign-in);
- a display only for the one-time sign-in and for the commands that still drive Flow's interface ([BROWSER_MODES](docs/BROWSER_MODES.md));
- a Google account with Flow access, in a [region where Google offers Flow](https://support.google.com/flow/answer/16353544).

If PyPI, the Chromium download or Google is not reachable directly, read [Behind a proxy or a package mirror](https://github.com/ajithdo/C-F-mcp/blob/develop/docs/USER_GUIDE.md#15-behind-a-proxy-or-a-package-mirror) first.

Compatible with **macOS** (Apple Silicon & Intel), **Windows**, and **Linux** (x86_64). The headless mint and direct HTTP transport were measured on Windows; macOS and Linux are unmeasured.

```bash
# 1 · Install (uv recommended; also: pip install git+https://github.com/ajithdo/C-F-mcp)
uv tool install git+https://github.com/ajithdo/C-F-mcp
uv tool run --from git+https://github.com/ajithdo/C-F-mcp playwright install chromium     # one-time, ~150 MB
# optional extras: 'supra[tts]' for `voice tts` (Edge), 'supra[chain]' for `video chain`/`assemble`/`captions`
# later: `supra update` upgrades in place (other commands show a banner when a newer release is out)
# Windows pip install at 0.99.0 or older? Upgrade once by hand first (#1298):
#   close every supra process, then <venv>\Scripts\python.exe -m pip install --upgrade git+https://github.com/ajithdo/C-F-mcp
#   (keep your extras in the spec, e.g. "supra[patchright]", or their pins stay behind)
#   (a --user install: py -3.X -m pip install --user --upgrade git+https://github.com/ajithdo/C-F-mcp; see https://github.com/ajithdo/C-F-mcp/blob/main/docs/USAGE.md#supra-update)

# 2 · Authenticate (one-time, opens a real Chrome window)
# Behind a proxy (e.g. Clash)? Set SUPRA_CLI_BROWSER_PROXY=http://127.0.0.1:7897 first; mirrors and details: docs/USER_GUIDE.md#15-behind-a-proxy-or-a-package-mirror
supra auth login --browser chrome

# Check the session (spends nothing)
supra auth status
supra credits user          # Veo credit balance (no browser when the direct read is on and the saved session is accepted; spends nothing)
supra capabilities          # what supra can drive here: yes/no/partial per capability (no call to Flow)
supra models list           # image and video models, aliases, durations, live or static retirement dates (no browser, no spend)
supra doctor                # read-only pre-flight check; exit 33 means it found something to fix, not a crash
# Every error says whether Flow may have charged you and what to do next: docs/ERRORS.md

# 3 · Generate
supra image t2i "a hot air balloon over Tokyo at sunrise"
# or:
supra video t2v "Slow cinematic push-in on a sunlit forest clearing" --aspect 16:9
# or mint a reusable Character (face + body reference); it needs a project id:
# `supra project create` makes a project; `supra project list` shows the projects recorded in the local catalog
supra character create --project <project-id> --name "Aria" --face-prompt "..." --body-prompt "..."
# or build one from your own images (free; see docs/USAGE.md, `supra character create`):
supra character create --project <project-id> --name "Aria" --image face.png --body-image body.png
```

Outputs land under `$SUPRA_CLI_OUTPUT_DIR` (default: `supra` in your platform's Downloads folder, typically `~/Downloads/supra`), or you can route them to S3, MinIO, or Google Cloud Storage with [`SUPRA_CLI_STORAGE_URI`](docs/EXTERNAL_STORAGE.md). The first call takes 30 to 90 seconds while Chromium warms up; later calls reuse the warm session.

To save one result at an exact path, pass `--out-file PATH` (for example `supra image t2i "..." --out-file hero.png`). Use `-o/--output` to select the output format (`json|table|id`). Non-format arguments to `-o` fail fast with exit 2 reminding you to use `--out-file`. See [USAGE](docs/USAGE.md#supra-image-t2i).

Scripts that branch on exit codes can opt in to the stable core now (0 ok, 1 error, 2 usage, 3 auth, 130 interrupted) by setting `SUPRA_CLI_EXIT_CODES=2`. It becomes the default in a later release. See [ERRORS: the stable core](docs/ERRORS.md#exit-codes-the-stable-core-opt-in-in-this-release).

> **Why `--browser chrome`?** It is the only strategy that marks the profile as a real-Chrome profile, which is what later generation runs open it with. The default `auto` picks it whenever Chrome is installed — see [docs/AUTHENTICATION.md](docs/AUTHENTICATION.md).

> **Installing from a local checkout?** `uv tool install <path>` **ignores `uv.lock`** and resolves dependencies from the `pyproject.toml` ranges, so it can hand you a Playwright build this project has never tested. Playwright ships the browser driver, and an untested minor can wedge a generation silently. Carry the locked version explicitly:
>
> ```bash
> uv tool install --force --with playwright==1.65.2 .
> ```
>
> Installing from GitHub (`uv tool install git+https://github.com/ajithdo/C-F-mcp`) is unaffected — the published range is upper-bounded. Check what you actually have with `uv tool run --from git+https://github.com/ajithdo/C-F-mcp python -c "import importlib.metadata as m; print(m.version('playwright'))"`.

For the full 10-minute walkthrough with troubleshooting and multi-account setup, see **[USER_GUIDE: Journey 1](docs/USER_GUIDE.md#journey-1--first-time-setup-10-minutes)**.

## Which Google Flow models does supra support?

`supra models list` prints the full list from the installed version (including `veo-lite-lp`, a lower-priority Veo 3.1 Lite). Its `retires on` column reads retirement dates from Flow's live model catalog (page-free, cached 24 h per profile; pass `--refresh` to re-read) when a saved session is available, falling back to the built-in static dates with no browser and no spend.

| Kind | Model | Alias | Max length / refs |
|---|---|---|---|
| Video | Omni 1.2 Flash | `omni-1.2` | 15 s, 7 reference images |
| Video | Omni Flash (1.1) | `omni-flash` | 10 s, 7 reference images; Flow retires it on 2026-12-07 |
| Video | Veo 3.1 Quality | `veo-quality` | 8 s; Flow retires it on 2026-12-07 |
| Video | Veo 3.1 Fast | `veo-fast` | 8 s, 3 reference images; Flow retires it on 2026-12-07 |
| Video | Veo 3.1 Lite | `veo-lite` | 8 s, 3 reference images |
| Image | Nano Banana 2.1 | `nano2` | 10 reference images |
| Image | Nano Banana Pro | `nano-pro` | 10 reference images |
| Image | Nano Banana 2 Lite | `nano2-lite` | 3 reference images |
| Image | Imagen 4 (not in Flow's own menu) | `imagen4` | 3 reference images |

For the three models Flow retires on 2026-12-07, use `veo-lite` or `omni-1.2` instead ([known issue](KNOWN_ISSUES.md#flow-retires-omni-11-flash-veo-31-fast-and-veo-31-quality-on-2026-12-07)).

Video comes in 16:9 and 9:16; images in 16:9, 4:3, 1:1, 3:4 and 9:16. Which models and durations your account sees depends on your Flow plan; `supra capabilities` reports what this install can drive.

## How does supra protect my Flow credits and my account?

- **Only video spends credits.** Image generation spends no credits (it counts against a daily image quota), and Scene stitching is free.
- **A server that cannot spend.** `supra mcp run --no-spend` never registers the credit-spending tools, so an agent cannot call them at all.
- **Cost before commitment on multi-clip runs.** `video chain`, `video extend` and `movie run` take `--dry-run` to show the plan without submitting anything, and `chain` and `extend` ask before they spend.
- **Never billed twice.** A billed request is sent once and never retried automatically, and `supra run --resume` regenerates only the rows the local catalog does not already hold.
- **Every error says whether you were charged.** Errors carry `charged: yes | no | maybe` and a `next_action` (`retry`, `reauth`, `reconcile`) in both the CLI's `--json` output and MCP replies ([ERRORS](docs/ERRORS.md)).
- **Paced, not disguised.** supra paces its submissions, and the commands that still drive Flow's interface use randomised interaction timing. The headless browser reports itself as `HeadlessChrome`. It does no IP rotation, uses no proxy unless you set one, and does no fingerprint spoofing by default ([ACCOUNT_SAFETY](docs/ACCOUNT_SAFETY.md)).
- **Fails loudly.** When Flow's interface changes, the run stops with a distinct exit code (selector drift is exit 23) instead of guessing.

## How does supra compare with other Google Flow automation tools?

Compared from each project's own README on 2026-11-25. "—" means that README does not state it.

| | supra | [GTAI-1/flow-mcp](https://github.com/GTAI-1/flow-mcp) | [ByteLandTechnology/flow-mcp](https://github.com/ByteLandTechnology/flow-mcp) | [kodelyx/flow-agent](https://github.com/kodelyx/flow-agent) | [swissmarley/supra](https://github.com/swissmarley/supra) | [crisng95/flowkit](https://github.com/crisng95/flowkit) |
|---|---|---|---|---|---|---|
| Surfaces | CLI and MCP server (35 tools), parity enforced in CI | MCP server, local web panel | MCP server | CLI, MCP server (5 tools), OpenAI-compatible REST API | CLI | Chrome extension, local REST API, dashboards |
| Install | `uv tool install git+https://github.com/ajithdo/C-F-mcp` (GitHub) | git clone, npm build | npm, binaries | clone, `pip install -e`, unpacked Chrome extension, bridge process | npm | git clone, load unpacked extension |
| Official MCP Registry | Yes | — | — | — | no MCP | no MCP |
| MCP over HTTP | Yes (`supra serve`) | — | — | SSE (per its `docs/MCP_GUIDE.md`) | no MCP | no MCP |
| macOS / Windows / Linux | All three | macOS, Windows | All three | — | — | macOS, Linux; Windows through WSL or Git Bash |
| Licence | MIT | — | MIT | MIT (README; no licence file in the repository) | MIT | MIT |
| Video, image, start/end frames, references | Yes | Yes | Yes | Text- and image-to-video, text-to-image | Yes | Yes |
| Extend past 8 s | Yes | Yes | Yes | — | Yes (to 148 s) | — |
| Characters | Yes | Yes, with edit | Yes, with edit | — | Yes | Yes |
| Upscale | Video 4K/1080p, image 2K/4K | 1080p, 2K | — | — | 2K, 4K | Image 2K/4K export; video upscale not ported |
| OpenAI-compatible API | Images (`POST /v1/images/generations` and `/v1/images/edits` on `supra serve`); video planned ([#1365](https://github.com/ffroliva/gflow-cli/issues/1365)) | — | — | Yes | — | — |
| Pool credits across Google accounts | No (one profile per call; switch with `supra auth use`) | — | — | Yes | — | — |
| Spend lockout for agents (`--no-spend`) | Yes | — | — | — | — | — |
| `charged` field on every error | Yes | — | — | — | — | — |
| Per-call credit cap | Yes (`--max-credits`, read from Flow's own quote) | Yes (`max_credits`) | — | — | — | — |
| Video-to-video edit | Yes (`video edit`, flow.google.com; local file with up to 5 references, or a clip) | Yes | Yes | — | — | — |
| Narration audio | Yes (voice tts: edge-tts or Gemini voices) | Yes | — | — | — | Yes |
| Captions | Yes (`video captions`, `.srt` export) | Yes | — | — | — | — |
| Join clips | Yes, server-side (`scene create`) or local with music and voiceover (`video assemble`) | Yes, with music and voiceover | — | — | Yes (scene) | Yes, with music and narration |
| Bulk agent-mode image batch | Planned ([#1361](https://github.com/ffroliva/gflow-cli/issues/1361)) | Yes | — | — | — | — |
| Web control panel | Planned ([#1364](https://github.com/ffroliva/gflow-cli/issues/1364)) | Yes | — | — | — | Yes |
| Machine-readable self-description | `capabilities`, `--help --json`, `models`, `llms.txt`, agent skills | — | — | — | — | Agent skills |
| Live-verified against real Flow every release | Yes (since v0.54.0) | — | — | — | — | — |

The full list of planned items is in [#1367](https://github.com/ffroliva/gflow-cli/issues/1367). A correction to a cell is welcome as an issue or a pull request.

## Frequently asked questions

### Is supra an official Google tool?

No. It is an independent, MIT-licensed project that drives your own signed-in Google Flow session.

### Is this the supra package on npm or JSR?

No. Other projects use the name, including Node.js packages on npm and JSR. This supra is the Python package `supra-mcp` (the PyPI name `supra` belongs to an unrelated project), installed from GitHub for now and maintained at [github.com/ajithdo/C-F-mcp](https://github.com/ajithdo/C-F-mcp) and listed in the MCP Registry as `io.github.ajithdo/supra`.

### Do I need a Gemini or Vertex AI API key?

No. supra uses your Google account's Flow access and Flow credits, not the pay-per-use API.

### Does it cost anything?

The tool is free. Video generation spends your Flow credits; image generation spends none but counts against a daily image quota.

### Can an AI agent spend my credits without asking?

Not when you register `supra mcp run --no-spend`: the credit-spending tools are never registered. The Claude Code plugin also ships disabled.

### Does it run headless or on a server?

Mostly, yes. Sign-in needs a display once. After that, the measured image and video shapes mint their reCAPTCHA token in a headless Chrome and go to Flow over direct HTTP, with no visible window. Commands that still drive Flow's interface (for example `video edit`, `character create`, `video r2v` with more than one reference) open a headed window and need a display (`video extend`, `media trash`/`restore`, `image i2i` with one local reference, the 720p and 270p video exports, capped text-to-video, reference-to-video from one local image and a plain `movie run` also drive the interface, but headless); on a Linux server that means Xvfb. The per-command list is in [BROWSER_MODES](docs/BROWSER_MODES.md); macOS, Linux and accounts Flow serves on labs.google are unmeasured (see [Architecture](#architecture--current-limitations)).

### Does it work with flow.google.com as well as labs.google?

Yes. It drives both Flow frontends and chooses the driver from the host that Flow serves for your account. On flow.google.com it supports text-to-video, image-to-video and reference-to-video from local files. It also supports Nano Banana image generation, a single-segment extend, image and video upscale, and characters by `@Name`. Features that are not ported yet still use the labs driver ([Architecture](#architecture--current-limitations)).

### Which Python version?

Python 3.11 or newer. `uv tool install git+https://github.com/ajithdo/C-F-mcp` handles it for you.

### Is there a Google Flow API?

Google does not publish a public Flow API. supra drives your own signed-in Flow session and exposes it as a command-line tool, MCP tools and an OpenAI-compatible image endpoint (`supra serve`: `POST /v1/images/generations`, `/v1/images/edits`, `GET /v1/models`).

### Is there a Veo 3 CLI?

Yes. `supra video t2v`, `i2v` and `r2v` generate Veo 3.1 video from the terminal, and the same operations are MCP tools. Omni models use the same commands.

### Where is Google Flow available?

Google lists the supported countries and territories in [Where you can use Google Flow](https://support.google.com/flow/answer/16353544). supra adds no regional access. If your network needs a proxy or a package mirror, see [Behind a proxy or a package mirror](https://github.com/ajithdo/C-F-mcp/blob/develop/docs/USER_GUIDE.md#15-behind-a-proxy-or-a-package-mirror).


## Made with supra: a talking avatar

[![Avalyn, a Google Flow avatar made with supra: watch on YouTube](https://img.youtube.com/vi/4In3FZYw5S4/maxresdefault.jpg)](https://youtu.be/4In3FZYw5S4)

Avalyn is one consistent character, speaking three lines across three camera angles. Every shot was generated on Google Flow by supra (Nano Banana 2 for the portrait, Veo Omni 1.2 Flash for the takes), with no clicks in the Flow UI: a character with a voice, three reference-to-video takes, a lip-sync check per take, and `supra video assemble` to join them. The TV graphics are a [Remotion composition](https://github.com/ajithdo/C-F-mcp-remotion).

**Make your own:** the [avatar video recipe](docs/AVATAR_VIDEO_RECIPE.md) lists the requirements, the engines and every command, and [`examples/avatar-video/`](examples/avatar-video/) has the prompts and a script that runs it end to end (at most 48 Flow credits). The script checks lip sync unless `SKIP_QA` is set, and does not check the words: watch each take before you publish the cut.

## Examples

One command in, real Flow output back. Left: `supra image t2i` generating a photorealistic scene in your library. Right: a frame-to-frame transform.

![supra examples: text-to-image generation, and a before/after frame transform](https://raw.githubusercontent.com/ajithdo/C-F-mcp/main/docs/assets/examples.webp)

## Demo

![supra image t2i runs a single 9:16 prompt, streams structlog output, and writes a PNG to disk](https://raw.githubusercontent.com/ajithdo/C-F-mcp/main/docs/assets/example-run.gif)

A single `supra image t2i "..." --aspect 9:16 --model nano2` call against a logged-in Flow profile. The terminal streams the run's `structlog` JSON, then lists the written PNG. Chrome starts headless only to mint the reCAPTCHA token; the request itself goes to Flow over direct HTTP, so no browser window opens.

Reproduce the recording with [`scripts/record_demo.ps1`](scripts/record_demo.ps1) (Windows, OBS, ffmpeg, gifski). More formats, including the side-by-side split-screen: **[docs/DEMOS.md](docs/DEMOS.md)**.

## Documentation

[**docs/INDEX.md**](docs/INDEX.md) is the master routing layer. Quick links:

**Usage data:** supra stores local usage counters and, after an interactive notice (and explicit consent in the EU/EEA), uploads weekly totals without an identifier. See [the privacy notice](docs/TELEMETRY.md) and [how to turn it off](docs/TELEMETRY.md#turn-usage-uploads-off-or-on).

| Topic | Read |
|---|---|
| 🎯 **Getting started** | [User Guide](docs/USER_GUIDE.md) · [Usage](docs/USAGE.md) · [Configuration](docs/CONFIGURATION.md) |
| **Storage & catalog** | [External Storage](docs/EXTERNAL_STORAGE.md) · [Data Layer](docs/DATA_LAYER.md) |
| 🎭 **Characters** | [Characters](docs/CHARACTER.md), reusable subjects (`supra character`) |
| 🤖 **Agentic & automation** | [Instructions](docs/INSTRUCTIONS.md) (`supra instructions`, persistent brief cards) · [Movie](docs/MOVIE.md) (`supra movie`, multi-scene manifests) · [Tools](docs/TOOLS.md) (`--tool`, prompt rewriting) · [MCP server](docs/MCP.md) (`supra mcp run` / `supra serve`) |
| 🔐 **Auth & sessions** | [Authentication](docs/AUTHENTICATION.md) · [Known issues](KNOWN_ISSUES.md) |
| 📣 **Where to install from** | [Marketplaces](docs/MARKETPLACES.md) (every channel and what each actually delivers) · [Container](docs/CONTAINER.md) (why the image introspects but cannot generate) |
| 🏗️ **Internals** | [Architecture](docs/ARCHITECTURE.md) · [Security](docs/SECURITY.md) · [Usage data notice](docs/TELEMETRY.md) · [Debugging](docs/DEBUGGING.md) |
| 📦 **Releases** | [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md) · [Release protocol](RELEASE.md) · [Project status](docs/PROJECT_STATUS.md) |
| 🤝 **Contributing** | [Contributing](CONTRIBUTING.md) · [Development](docs/DEVELOPMENT.md) · [GitHub workflow](docs/GITHUB.md) |

## For AI agents & LLMs

supra ships four agent entry points. Pick the one your tool reads first.

| File | Audience | Tools |
|---|---|---|
| [**AGENTS.md**](AGENTS.md) | Universal coding-agent spec | Cursor · Codex · Aider · Antigravity · Jules · Devin · Windsurf · Zed · Warp · opencode · Copilot |
| [**CLAUDE.md**](CLAUDE.md) | Claude Code's auto-loaded memory | Claude Code |
| [**llms.txt**](llms.txt) | LLM-readable summary (llmstxt.org format) | Paste into ChatGPT, Claude, or Gemini to onboard the model |
| [`skills/supra/SKILL.md`](skills/supra/SKILL.md) | Claude Code Skill | Symlink into `~/.claude/skills/` |

An agent can also read the whole command tree from the CLI itself: `supra --help --json`. Once per session, it should read `supra docs overview` (the MCP server sends the same brief as its initialization instructions); MCP clients read every published page (or individual `##` sections) as the resources `supra://docs`, `supra://docs/{topic}`, and `supra://docs/{topic}/{section}`, and each error's `docs` member names the topic to read next.

To connect an MCP client, see [How do I connect Claude Code, Cursor or Codex to Google Flow?](#how-do-i-connect-claude-code-cursor-or-codex-to-google-flow)

Onboard any agent in one line. Paste this into your agent of choice:

> *"Read [AGENTS.md](https://github.com/ajithdo/C-F-mcp/blob/main/AGENTS.md) and [docs/INDEX.md](https://github.com/ajithdo/C-F-mcp/blob/main/docs/INDEX.md), then help me with my Flow batch."*

## Architecture & current limitations

```text
supra CLI / MCP server
   ├─ measured shapes ─→ headless Chrome mints the reCAPTCHA token ─→ direct HTTP ─→ Flow
   └─ other surfaces  ─→ headed Chrome drives Flow's interface (ui_automation)    ─→ Flow
```

**Current transport.** For the request shapes that have been measured, supra starts Chrome headless only to mint the reCAPTCHA token and sends the request to Flow over direct HTTP: text-to-image, image-to-image with one in-project reference or one saved character, the image rows of `supra run` that carry no reference, text-to-video at measured settings, image-to-video from a local start frame, the 1080p video upscale, and the 2K image upscale. `supra serve` and `supra mcp run` follow the same rules. Flow refuses some submits as unusual activity without billing them; such a refusal is retried once, from a new headless browser process (a headed one for an image upscale under `auto`). `SUPRA_CLI_BROWSER_VISIBILITY` (`auto`, `headless`, `headed`; default `auto`) or `--browser-visibility headed` shows the window. The per-command list is in [BROWSER_MODES](docs/BROWSER_MODES.md); the evidence is the [direct video and headless mint spike](https://github.com/ajithdo/C-F-mcp/blob/main/docs/superpowers/spikes/2026-11-27-direct-video-and-headless-mint.md) ([#1371](https://github.com/ffroliva/gflow-cli/issues/1371)). How the product worked before v0.108.0 is recorded once, in [ARCHITECTURE § Before v0.108.0](docs/ARCHITECTURE.md#before-v01080-a-headed-browser-for-generation).

**Two Flow frontends:** Google is moving accounts from `labs.google` to `flow.google.com` ([#639](https://github.com/ffroliva/gflow-cli/issues/639)). It is the same product with a different widget toolkit and wire protocol (`batchexecute` instead of `aisandbox-pa`). The migrated driver covers:

- text-to-video, image-to-video from local start/end frames or captioned image UUIDs catalogued in the same `--project`, and reference-to-video from local files;
- text-to-image and image-to-image from local files;
- a single-segment `video extend`.

Image generation supports Nano Banana 2.1 (`nano2`, [#958](https://github.com/ffroliva/gflow-cli/issues/958)), 2 Lite and Pro. It supports the five aspect ratios measured on that host (16:9, 4:3, 1:1, 3:4, 9:16) and counts 1–4. An existing project is required at the transport boundary. Images can tag a character by `@Name`. Reference-to-video takes a named character with `--reference-entity` and `--reference-entity-name` ([#723](https://github.com/ffroliva/gflow-cli/issues/723)). An account that is served the **agent-only** composer ([#799](https://github.com/ffroliva/gflow-cli/issues/799)) gets text-to-image and text-to-video only. An image `--ref <uuid>` ([#995](https://github.com/ffroliva/gflow-cli/issues/995)) or a video `i2v` `--initial-frame` / `--end-frame <uuid>` ([#1542](https://github.com/ffroliva/gflow-cli/issues/1542)) is bound in place, with no upload, when the catalog records it in the same `--project` with a stored Flow caption. One image `--ref <uuid>` from another project, or one supra never catalogued, is sent by its id with the default `nano2` model ([#933](https://github.com/ffroliva/gflow-cli/issues/933)).

These keep the labs driver until they are ported: other UUID media references, an entity id without a name, instructions, Imagen 4, and the rest of the matrix (`SUPRA_CLI_FLOW_HOST`, see [CONFIGURATION](docs/CONFIGURATION.md#supra_cli_flow_host)).

**Remaining limits.**

- The one-time `auth login` is interactive and needs a display.
- Reference-to-video beyond one local image, `video edit`, image-to-video with an end frame, upscales of clips the local catalog does not describe, `scene create`, `character create`, `instructions`, `movie run` with characters or instruction cards, and any other video run with a credit cap (`--max-credits`, MCP `max_credits`) other than a text-to-video of an explicit measured key still drive Flow's interface in a headed browser; `video extend` on flow.google.com drives it headless, `media trash`/`restore` run with no browser or in a headless one, image-to-image from one local `--ref` file in an existing project runs headless when the request would otherwise go direct, reference-to-video from one local image and a plain `movie run` run headless, and the 720p, GIF and (unmeasured) 4K video upscales run headless. Each UI surface was measured headless in [#1554](https://github.com/ffroliva/gflow-cli/issues/1554); the evidence for those that stay headed is in [BROWSER_MODES](docs/BROWSER_MODES.md).
- Request shapes that have not been measured fall back to the interface path.
- The headless mint was measured on Windows only, on accounts served flow.google.com. macOS, Linux and accounts Flow serves on labs.google are unmeasured.
- The headless browser reports itself as `HeadlessChrome`. It is not a stealth technique, and Google may treat it differently in future.

## Project status

**Beta.** These features run end-to-end on `ui_automation`:

- images: t2i, i2i, upload, upscale and batch;
- video: t2v, i2v, r2v, chain, extend and upscale;
- `image generate` and `video generate`, which pick the mode from the inputs;
- a six-model video picker (Veo 3.1 and Omni), plus `--duration` and `--count`.

Beyond single generations:

- `supra movie` renders multi-scene manifests;
- `supra instructions` manages persistent Agent-Mode brief cards (credits-free);
- `supra character` handles reusable subjects;
- `supra scene` does credit-free server-side stitching;
- `--tool` applies prompt-rewriting tools.

An MCP server (`supra mcp run` for stdio, `supra serve` for Streamable HTTP) exposes the core surface to AI agents. A CI-enforced CLI↔MCP parity contract keeps the two surfaces in step.

Full milestone history lives in [CHANGELOG.md](CHANGELOG.md). Where the project is heading: [ROADMAP.md](ROADMAP.md).

## Support supra

supra is maintained by one person. Every release is verified against real Google Flow, which spends real AI credits. Sponsorship pays for that verification.

Relying on supra at work, or want to reach its users? Companies can sponsor a featured banner or a sponsor row here, each with a tracked link. Details: [docs/SPONSORS.md](docs/SPONSORS.md).

Patched supra in your fork? Please [open an issue](https://github.com/ajithdo/C-F-mcp/issues) or a pull request — a fix that lands upstream helps everyone.

### Hall of fame

<!-- sponsors:start -->
No sponsors yet.
<!-- sponsors:end -->

## License & legal

[MIT License](LICENSE) © 2026 Flavio Oliva (`ffroliva`), © 2026 Supra. supra is based on [gflow-cli](https://github.com/ffroliva/gflow-cli) by ffroliva. The MIT license covers `supra`'s code only. It grants no rights to Flow, Veo model output, or any Google service. Google's own terms (Labs Additional Terms and any plan-specific subscription terms) govern your generations. See the [DISCLAIMER](DISCLAIMER.md).

## Acknowledgements

- [`edge-tts`](https://github.com/rany2/edge-tts), design inspiration for community SDKs over private cloud APIs.
- [`googleapis/python-genai`](https://github.com/googleapis/python-genai), the official Veo SDK that a future provider release may alias.
- [Keysight, *Google Labs – Flow AI with Veo3: A Network Traffic Analysis*](https://www.keysight.com/blogs/en/tech/nwvs/2025/08/04/google-flow-ai-har-analysis), an independent capture that helped validate the route patterns.

---

## Stats

[![GitHub stars](https://img.shields.io/github/stars/ajithdo/C-F-mcp?style=social&cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/ajithdo/C-F-mcp?style=social&cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp/network/members)
[![GitHub watchers](https://img.shields.io/github/watchers/ajithdo/C-F-mcp?style=social&cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp/watchers)
[![GitHub issues](https://img.shields.io/github/issues/ajithdo/C-F-mcp?cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp/issues)
[![GitHub pull requests](https://img.shields.io/github/issues-pr/ajithdo/C-F-mcp?cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp/pulls)
[![GitHub last commit](https://img.shields.io/github/last-commit/ajithdo/C-F-mcp?cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp/commits/main)
[![GitHub repo size](https://img.shields.io/github/repo-size/ajithdo/C-F-mcp?cacheSeconds=3600)](https://github.com/ajithdo/C-F-mcp)

### Project quality

[![Release](https://github.com/ajithdo/C-F-mcp/actions/workflows/release.yml/badge.svg)](https://github.com/ajithdo/C-F-mcp/actions/workflows/release.yml)
[![Type checked: pyright](https://img.shields.io/badge/type%20checked-pyright-blue.svg)](https://github.com/microsoft/pyright)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Tests: TDD](https://img.shields.io/badge/tests-TDD-brightgreen.svg)](CONTRIBUTING.md)
[![Platforms: macOS · Windows · Linux](https://img.shields.io/badge/platforms-macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-lightgrey.svg)](docs/CONFIGURATION.md)
[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-1f6feb.svg)](https://deepwiki.com/ajithdo/C-F-mcp)

If `supra` saves you time, please ⭐ the repo. It is the cheapest way to support the project.
