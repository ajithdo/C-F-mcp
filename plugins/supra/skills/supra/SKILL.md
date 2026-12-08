---
name: supra
version: "1.2"
skillopt_epoch: 0
description: Use when the user wants to drive Google Flow (Veo image-to-video, Veo text-to-video, Imagen / Nano Banana image generation) or create local speech narration from the terminal. The CLI is `supra` (or `flow`); install with `uv tool install git+https://github.com/ajithdo/C-F-mcp` or run ad-hoc with `uvx --from git+https://github.com/ajithdo/C-F-mcp supra ...`. Flow commands run in real Chrome; for measured request shapes it starts headless only to mint the reCAPTCHA token and sends the request over direct HTTP, and the other surfaces drive the Flow web UI headed; audio narration uses an external TTS provider and needs no Flow account.
optimization_notes: |
  Known weak spots for the SkillOpt training loop (targets for epoch 1+):
  - Wrong subcommand: agents emit 'supra video create' instead of 'supra video t2v', 'supra video i2v' or 'supra video generate'
  - Output flag confusion: '--out-file' takes a FILE path (single asset); '-o/--output' selects output format (json|table|id); '--out' (image) / '--out-dir' (video) take a DIRECTORY
  - Prerequisite gap: Playwright Chromium install step skipped on fresh machines
  - Profile parallelism anti-pattern: two generations launched on the same profile in parallel (crashes Chromium)
  - Browser setting confusion: agents toggle the deprecated SUPRA_CLI_HEADLESS to fix a refusal; the setting is SUPRA_CLI_BROWSER_VISIBILITY (default auto: headless mint), and a refused submit is already retried once from a fresh headless browser
  - UUID reuse: agents call 'supra image upload' again for an already-uploaded UUID instead of passing it directly to --ref
  - Model alias confusion: '--model imagen' / '--model quality' instead of '--model image4' / '--model nano2'
  - Auth recovery: agents suggest 'supra auth refresh' / 'supra auth reset' which do not exist; an expired session is renewed with 'supra auth renew' (headless, no sign-in), and a revoked one needs 'supra auth login'
---

# supra skill

`supra` is a Python CLI that drives [Google Flow](https://labs.google/fx/tools/flow) — Veo (T2V/I2V) and Imagen / Nano Banana — from the terminal, built for automation: agents generate on the user's own Flow account predictably and spend its credits along an accountable path. For measured request shapes it starts Chrome headless only to mint the reCAPTCHA token and sends the request over direct HTTP; the remaining surfaces drive Flow's web UI through Playwright, headless where measured and headed otherwise. Every generation result reports `route` (`direct` / `ui`), `visibility` (`headless` / `headed`) and `retried`; `SUPRA_CLI_TRANSPORT=ui_automation` is the kill switch that sends every request through the UI. Per-command list: [`docs/BROWSER_MODES.md`](https://github.com/ajithdo/C-F-mcp/blob/main/docs/BROWSER_MODES.md). Source: <https://github.com/ajithdo/C-F-mcp>. Canonical command reference: [`docs/USAGE.md`](https://github.com/ajithdo/C-F-mcp/blob/main/docs/USAGE.md).

## When to invoke this skill

The user wants to:

- Generate one or many Veo videos from text prompts (T2V) or from initial frame + motion prompt (I2V)
- Generate one or many Imagen / Nano Banana images from text (T2I) or from prompt + reference images (I2I)
- Build a batch pipeline for video generations
- Create a reusable, project-scoped Flow **Character** (a named subject with reference images, optional voice + personality) for consistent subjects across generations (`supra character`)
- Compose ordered clips into a **scene** and optionally render a credit-free server-side extended video (`supra scene`)
- Stitch a multi-clip story where each clip is seeded by the previous clip's last frame (`supra video chain`)
- Create a local narration track with Edge TTS or Gemini TTS (`supra voice tts`)
- Use their Flow credits via script instead of clicking through the UI
- Automate Flow inside a content pipeline, AI video production stack, or research project

**Do NOT use this skill** when:

- The user wants production-grade reliability with SLAs — recommend the [official Gen AI SDK](https://github.com/googleapis/python-genai) instead.
- The user asks for audio or music generation unrelated to text narration — wrong tool.

## Prerequisites

Before any supra invocation, verify:

1. **Python 3.11+** is available (`python --version`).
2. **uv** is installed (`uv --version`). If not, install: `curl -LsSf https://astral.sh/uv/install.sh | sh` (or Windows equivalent from <https://docs.astral.sh/uv/>).
3. **supra** is installed OR available via uvx:
   - Quick: `uvx --from git+https://github.com/ajithdo/C-F-mcp supra --help` (no install)
   - Persistent: `uv tool install git+https://github.com/ajithdo/C-F-mcp && supra --help`
4. **Playwright Chromium** has been downloaded once: `uvx --from git+https://github.com/ajithdo/C-F-mcp playwright install chromium` (~150 MB), for Flow commands. `supra voice tts` does not need Chromium.
5. **A signed-in profile** exists for Flow commands: `supra auth status` should print `Flow session verified` and exit 0 (it probes the live session, with no credits, and may open a short-lived headless browser; exit 1 means dead or missing session). If not, run `supra auth login` and walk the user through the one-time browser sign-in. `supra voice tts` does not need a Flow profile or account.
6. **The user has Flow access** — any Google account with Flow rolled out works. If `supra image upload` returns 403, missing Flow access is the cause.

## Core commands

```bash
# Auth (one-time)
supra auth login                                          # opens Chromium, user signs in
supra auth status                                         # confirms session
supra auth renew [--profile NAME | --all] [--json]        # headless cookie refresh, no re-login
supra auth                                                # bare: list profiles or trigger first login
supra auth logout                                         # delete a saved session

# Veo video-credit balance (read-only; image models use separate daily quotas).
# Reads the balance Flow itself shows: directly (no browser) when the saved session is accepted,
# otherwise in the profile's browser. SUPRA_CLI_WIRE_READS=0 always uses the browser; the
# direct read is also off by default on macOS and skipped while any proxy is configured.
# Exit 4/6 = Flow is throttling the account (429/503): wait, do not retry in a loop.
# (Under the opt-in SUPRA_CLI_EXIT_CODES=2 these are 40/42; see docs/ERRORS.md.)
# Exit 3 = sign-in page (fix: --refresh); 31 = /about or no balance reply (NOT an auth
# problem, do not loop on login); 11 = profile in use; 7 = unrecognised reply. Tier fields are null.
supra credits user [--profile NAME] [--refresh] [--json]
supra credits list [--refresh] [--json]                   # all saved profiles; --refresh renews signed-out sessions

# What this supra can drive (no call to Flow; yes/no/partial/unknown per key, notes on partial).
# cancel.server and idempotent_submit are "no": a submitted generation runs and may still be charged.
# MCP twin: resources capabilities://self and capabilities://self/{profile} (same document; generation is "no" on a no-spend server). Keys: docs/CAPABILITIES.md
supra capabilities [--profile NAME] [--json]

# Catalog aliases
supra generations list images --json                      # supra data list images (also videos)
supra generations show MEDIA_ID                           # supra data media
supra data media MEDIA_ID --check -o json                 # Flow status: generated, running, failed, or not found
supra download MEDIA_ID --out DIR                         # supra data download (video)
supra generations purge --dry-run                          # preview supra data prune

# Image generation (Imagen / Nano Banana)
supra image upload <path> [--project ID] [--json]         # → media id (both Flow hosts)
supra image t2i "<prompt>" [--model {nano2|nano2-lite|nano-pro|image4}] \
                            [--aspect {9:16|16:9|1:1|4:3|3:4}] \
                            [-n 1..4] [--out DIR]
supra image i2i "<prompt>" --ref PATH_OR_UUID [--ref ...] [...same as t2i]
supra image generate "<prompt>" [--ref ...] [...]               # bridge: no --ref -> t2i, --ref -> i2i (#1193); --json adds "mode"
supra image upscale <mediaId> --scale {2k|4k} [--project ID] [--out DIR] [--json]  # 4K is Ultra-only
supra image batch <manifest.tsv|manifest.json> [-n 1..4] [--aspect ...] [--out DIR]  # shared project, up to 5 prompts; refuses any row ref (exit 11, like any manifest error)
supra run --config <batch.json> [--project ID]            # JSON image batch; a row's "ref" may be "batch:N" (an earlier
                                                          # row's image, in place, no upload) or a local file (uploaded once);
                                                          # --project (or "project" in the config) reuses an existing project
supra run --config <batch.json> --project ID --resume     # skip rows already on disk + in the catalog (#934)
# For accounts Flow serves flow.google.com (#639), t2i, i2i, and upscale are ported (a project is
# created when --project is omitted, #864): i2i accepts local --ref files, or a captioned
# image UUID catalogued in the same --project (referenced in place, #995), all five
# aspects. Images take a character by name (@Name, or --reference-entity with
# --reference-entity-name; #723). One cross-project or uncatalogued --ref UUID goes by id
# over direct HTTP with nano2 (#933); other cross-project/uncaptioned UUIDs, an entity id without
# a name, Imagen 4 (image4), image batch, and characters on t2v/i2v are refused there
# (exit 36); video r2v takes local --ref files and/or --reference-entity with
# --reference-entity-name, and a character alone is enough (#723, #1213).
# `supra video extend` runs there one segment per call (accepts a Flow media UUID with
# --project or a local video file with auto-created project, optional --duration 3..10,
# up to 3 --ref images, and --max-credits pre-submit quote enforcement); -n > 1,
# --scene/--resume-from, --seed and an --aspect other than the source clip's exit 36.
# An agent-only composer (#799) is different: t2i and t2v only;
# i2i, i2v, r2v and character references exit 36 there, after up to
# three free page reloads in case Flow serves the classic composer (#1142).

# A run without --project creates a new Flow project, unless SUPRA_CLI_PROJECT=<id> is set
# (#1039): t2i/i2i/t2v/i2v/r2v, `supra run` and the MCP generate tools then use that
# project. Set it once when looping, instead of leaving one project per call.

# Video generation (Veo 3.1)
supra video t2v "<prompt>" [--project ID] [--model ...] [--duration 3..15] [--resolution 360p|720p] [--out-dir DIR] [--aspect ...]  # --resolution: Omni models only; without --project a project is created first, on either host (#864); durations: 4/6/8 Veo, 4/6/8/10 omni-flash, 3-15 omni-1.2-flash
# Flow retires omni-flash, veo-fast and veo-quality on 2026-12-07 (`retires_on` in `supra models --json`): use veo-lite or omni-1.2
supra video i2v --initial-frame <image|media-UUID> "<prompt>" [--end-frame <image>] [--out-dir DIR] [...same as t2v]  # UUID = in-project asset, no re-upload (#287; pair with --project); --end-frame caps omni-1.2-flash at 10s
supra video generate "<prompt>" [--initial-frame F | --ref IMG | --reference-entity ID] [...]  # bridge: none -> t2v, frame -> i2v, --ref or --reference-entity -> r2v; frame AND --ref = exit 2 (#1193); a video clip in --ref = exit 2, use video edit (#1540)
supra video edit <file|media-UUID> "<prompt>" [--ref IMG ...] [--model omni-1.2|omni-flash] [--aspect 9:16|16:9] [--resolution 360p|720p] [--max-credits N] [--project ID] [--json]  # flow.google.com V2V edit (jIps6), 0-5 --ref (local file only) images, single clip; MCP: supra_edit_video
supra video upscale <mediaId> [--scale {4k|1080p|720p|270p}] [--project ID] [--out DIR] [--json]  # 4k = Ultra 2160p (spends credits), 1080p = Full HD, 720p = original, 270p = GIF; an explicit scale Flow does not list exits 22; no --scale = 1080p, else 720p, else the 270p GIF (never 4k)
supra video assemble <clip|catalog-id>... --out-file <path.mp4> [--music FILE] [--voiceover FILE] [--clip-volume 0..1] [--music-volume 0..1] [--voiceover-volume 0..1] [--duck|--no-duck]  # local, credit-free, needs supra[chain]; normalizes to first clip's size and frame rate
supra video transcribe <file|media-UUID> [--out-file FILE.srt] [--language CODE] [--json]  # configured Whisper-compatible endpoint; no Flow credits
supra video captions <file|media-UUID> [--srt FILE.srt] [--out-file FILE.mp4] [--position bottom|top|middle] [--margin PX] [--font-size PX] [--box-opacity 0..1] [--json]  # local PyAV/Pillow burn-in (supra[chain]); auto-transcribes when --srt omitted; no Flow credits
supra media trash <media-UUID|asset-id> [--project ID] --yes [--json]  # moves a generated item to Flow's Trash; 0 credits; MCP: supra_media_trash(confirm=true)
supra media restore <media-UUID|asset-id> [--project ID] [--json]      # brings it back; 0 credits; MCP: supra_media_restore
# `supra video` has no `batch` subcommand — that stub never worked and was
# removed. For multi-clip runs, loop `supra video t2v`/`i2v` from the shell.
supra video chain <manifest.jsonl> [--out-dir DIR] [--dry-run] \
                  [--max-links N] [--resume-from N]   # last-frame I2V chaining; veo models only
                  # --out-file out/clip.mp4 writes link i to out/clip_<i>.mp4 (#1293)

# Audio narration (no Flow account/browser/credits; text is sent to the selected provider)
supra voice tts "A clear voice speaks." --out-file voice.mp3 [--voice ID]                    # Edge: MP3
supra voice tts "A clear voice speaks." --out-file voice.wav --provider gemini [--voice ID]  # Gemini: WAV
# Edge is keyless but requires `supra[tts]`; Gemini requires SUPRA_CLI_GEMINI_TTS_API_KEY.
# Edge uses Microsoft's unofficial Read Aloud endpoint; Gemini rejects custom --rate/--pitch.

# Characters (reusable, project-scoped subjects)
supra character create --project <id> --name "<name>" --face-prompt "<prompt>" \
                       [--body-prompt "<prompt>"] [--voice <id>] [--personality "<text>"] \
                       [--model {nano2|nanopro}]
supra character create --project <id> --name "<name>" --image <face.png> [--body-image <body.png>] [--voice <name>] [--personality "<text>"]
                       # from your own images, flow.google.com; generates nothing (FREE); MCP: supra_character_create
                       # a failure after the portrait upload is not retryable: run `character list` before re-running
supra character list --project <id>
supra character show <character-id> --project <id>
supra character rm --project <id> (--id <character-id> | --name "<name>") [--yes]   # FREE; flow.google.com moves it to Trash (#1445)
supra character voices                                    # list the Gemini voice catalog

# Scenes (Add Clip / compose ordered clips)
supra scene create --project <id> <clip-id> [<clip-id> ...] \
                   [--out-file extended.mp4]               # --out-file = credit-free server-side concat
supra scene show <scene-id> --project <id>

# Agent instructions (project brief cards, credits-free setup) — --project is REQUIRED
supra instructions add TITLE --text TEXT [--ref REF]... --project ID [--disabled]
supra instructions list --project ID [--json]
supra instructions enable (TITLE | --id ID) --project ID
supra instructions disable (TITLE | --id ID) --project ID
supra instructions rm (TITLE | --id ID) --project ID
supra instructions apply FILE --project ID                # declarative full-sync (TOML/JSON)
supra instructions toggle-mode (--on | --off) --project ID # toggle master agent switch

# Discover every command, its params and whether it spends credits (stable JSON, #1203)
supra --help --json                                       # also: supra <group> [<cmd>] --help --json

# Keeping supra current (other commands show a banner when a newer release exists)
supra update [--check] [-v|--verbose] [--json]                         # upgrades via uv tool / pipx / pip; source installs refused (exit 11); on Windows pip, exit 11 also when another supra process holds a launcher (nothing changed: close it, retry); a Windows pip install at <=0.99.0 upgrades once by hand: close every supra process, then `<venv>\Scripts\python.exe -m pip install --upgrade git+https://github.com/ajithdo/C-F-mcp` (with any installed extras, e.g. `"supra[patchright]"`; docs/USAGE.md#supra-update); -v streams the installer output
supra docs [TOPIC] [--search TERM] [--json]
supra docs overview                                       # the session-start brief: read once at the start of a session

# Reporting a failure (0 credits, no account, sends nothing)
supra feedback [INCIDENT_ID] [--json]                     # issue draft + URL to the prefilled Bug report form from the newest incident bundle; allow-listed metadata only (flag names, never values); hand the URL to the user to review and file; MCP twin supra_feedback

# Usage statistics and weekly telemetry (local counters; upload after interactive notice)
supra data stats [--weeks N] [--json]
supra telemetry on
supra telemetry off [--delete]
supra telemetry status [--json]
supra telemetry show

# Read and change settings in the .env files supra loads (credit-free; MCP twin: resource supra://config, read-only)
supra config list [--show-origin] [--all] [--json]       # secrets masked; unknown SUPRA_* keys listed by name
supra config get KEY [--show-origin] [--json]           # exit 1, empty stdout when no value applies; --json: exit 0, state/value/effective (null)
supra config set KEY [VALUE] [--local] [--stdin]         # <home>/.env, or ./.env with --local; a secret: omit VALUE or --stdin
supra config unset KEY [--local]                        # also removes an unknown SUPRA_* key that list reports
supra config path [--local]

# Abort a queued job (local only; MCP twin: tasks/cancel). No --profile: task ids are global
supra cancel TASK_ID [--json]   # not yet submitted -> cancelled, exit 0, nothing charged;
                                # already submitted -> abandoned, exit 22: Flow cannot cancel it,
                                # it may still be charged (cancel.server: no)
```

Every subcommand accepts `--profile <name>` (per-subcommand, not global) to drive multiple Google accounts side-by-side.

**Credit cap:** Add `--max-credits N` to a billed video command, or set
`SUPRA_CLI_MAX_CREDITS=N` as its default. Flow's own pre-submit quote is checked; a missing
quote or one above the cap refuses with exit 45. Chain, extend and movie commands share the
same cap across submissions. Use `--no-max-credits` to ignore the environment default for a
single CLI command. MCP calls cannot clear the environment default per call. Image commands
do not use this option.

## Recipes

For character or prop sheets with filenames a film template expects, follow the [film image recipe](https://github.com/ajithdo/C-F-mcp/blob/main/docs/FILM_IMAGE_RECIPE.md). It covers reference images and the actual saved image format.

### Single image (most common)

```bash
supra image t2i "a hot air balloon over Tokyo at sunrise" --aspect 16:9
```

### Image fan-out (4 variants in parallel)

```bash
supra image t2i "variations of a minimalist fox logo" -n 4 --aspect 1:1 --out ./logos/
```

### Image-to-image with a local reference

```bash
supra image i2i "make it cinematic, golden hour" --ref hero.png
```

### Image-to-image with an already-uploaded asset UUID (no re-upload)

```bash
UUID=$(supra image upload hero.png --project "$P" --json | jq -r .media_id)
supra image i2i "stylize this asset" --ref "$UUID" --project "$P"   # same project on flow.google.com
```

### Single clip from initial frame

```bash
supra video i2v --initial-frame ./input.png "Slow cinematic push-in, soft golden light at sunset" --out-dir outputs
```

### Batch from a directory of inputs (bash)

There is no manifest-driven video batch command — that stub never worked and
was removed. Loop `supra video t2v`/`i2v` from the shell instead:

```bash
mkdir -p out
for img in ./inputs/*.png; do
  name=$(basename "$img" .png)
  supra video i2v --initial-frame "$img" "Cinematic push-in" --out-dir out
done
```

```powershell
New-Item -ItemType Directory -Force -Path out | Out-Null
Get-ChildItem ./inputs/*.png | ForEach-Object {
    supra video i2v --initial-frame $_.FullName "Cinematic push-in" --out-dir out
}
```

### Create a reusable Character for consistent subjects

```bash
# A Character is a named, project-scoped subject reused across generations.
supra character create --project "$PROJECT_ID" --name "Joaquim" \
  --face-prompt "weathered fisherman, grey beard, kind eyes" \
  --body-prompt "tall, broad-shouldered, wearing a navy wool sweater" \
  --voice <voice-id> --model nano2
supra character voices            # discover valid --voice ids first
supra character list --project "$PROJECT_ID"
```

See [`docs/CHARACTER.md`](https://github.com/ajithdo/C-F-mcp/blob/main/docs/CHARACTER.md) for the full domain model, wire protocol, and the crash-recoverable persist-before-spend saga.

### Compose clips into an extended video (credit-free)

```bash
# Concatenate ordered clips server-side via runVideoFxConcatenation — no local ffmpeg, no credits.
supra scene create --project "$PROJECT_ID" "$CLIP_A" "$CLIP_B" --out-file extended.mp4
```

### Chain clips by last frame (story stitching)

```bash
# manifest.jsonl: one JSON object per line. Link 0 = t2v; later links = i2v seeded by the
# previous clip's last frame. Each link is a pending video operation; credit
# use varies by model/duration/tier — check Flow. veo models only.
supra video chain ./story.jsonl --out-dir ./out/ --dry-run   # preview the plan first
supra video chain ./story.jsonl --out-dir ./out/             # then run for real
```

### Sync instructions and generate (3-layer pipeline)

```bash
# 1. Discover project ID from Flow editor URL (.../project/<id>/...) or create one.
# 2. Set up the brief cards (credits-free setup).
supra instructions apply brief.toml --project 6b714c4e-...
# 3. Generate using that project context (steers via reasoning path).
supra image t2i "a bicycle" --project 6b714c4e-...
```

### Use as a Python library

```python
import asyncio
from pathlib import Path
from supra.api.client import FlowApiClient
from supra.paths import profile_dir

async def make_clip(image: Path, prompt: str, out: Path) -> None:
    async with FlowApiClient(profile_dir=profile_dir("default")) as client:
        project = await client.create_project(title="supra demo")
        asset = await client.upload_image(image, project.project_id)
        op = await client.generate_video(
            project_id=project.project_id,
            prompt=prompt,
            start_asset=asset,
            aspect="9:16",
        )
        # Poll op.workflow_id with client.poll_video_status(...) and
        # client.download_video(...) when status reaches succeeded.

asyncio.run(make_clip(Path("in.png"), "Push-in", Path("out.mp4")))
```

## Layered Instructions Pipeline

The `supra` supports a 3-layer pipeline for persistent generation context (Agent Mode brief cards):

1. **Layer 1 (Setup - credits-free):** Set up the project brief cards using `supra instructions add` or `supra instructions apply`.
2. **Layer 2 (Generate):** Run generations targeting that project with `--project <id>`. Enabled brief cards are automatically resolved and folded into the prompt via the agent's reasoning path.
3. **Layer 3 (Compose):** Scene-level composition overrides via `movie.toml` `[[scene.instructions.card]]` or `[scene.instructions] disable` blocks.

### Constraints & Rules:
- **Discover Project ID First:** Persistent cards require a real project. Discover the project ID from the Flow browser editor URL (`.../project/<id>/...`) or create one.
- **DO NOT** use the ephemeral `-i / --instruction` option for anything you want to reuse; it creates a new card every call. Prefer persistent `supra instructions` cards.
- **Master Switch:** Ensure agent mode is toggled on (`supra instructions toggle-mode --on`) for cards to steer output.

## Common errors and fixes

| Error | Cause | Fix |
|---|---|---|
| `No session for profile 'default'` | First run, no auth | `supra auth login` |
| `403 Forbidden` from upload / generate | Account doesn't have Flow access | Verify in [labs.google/fx/tools/flow](https://labs.google/fx/tools/flow) |
| reCAPTCHA refuses to mint a token, or Flow refuses the submit (`PUBLIC_ERROR_UNUSUAL_ACTIVITY`) | Google bot-detection scored the page | A refused submit is not billed and is retried once from a new headless browser; if the retry is refused too, stop, wait out the 30–60 minute cooldown in `docs/ACCOUNT_SAFETY.md`, then retry (optionally with `--browser-visibility headed`). For a refused `video upscale`, first check that the clip's download options in Flow offer the scale: on one account whose menu did not, every attempt was refused and no wait cleared it. With `--json`, a mint failure has `type` `…/errors/recaptcha-mint` and exits 1; re-run only when `retryable` is true |
| `Playwright Executable doesn't exist` | Chromium not downloaded | `uvx --from git+https://github.com/ajithdo/C-F-mcp playwright install chromium` |
| Generations all fail with the same UUID | Stale Flow session | `supra auth login` again to refresh cookies |
| Quota exceeded | Burned through monthly credits | Wait for reset, or upgrade subscription |
| Every page step times out, but auth/HTTP calls work | Network reaches Google only through a proxy; the browser ignores `HTTPS_PROXY` | Set `SUPRA_CLI_BROWSER_PROXY=http://host:port` (no credentials: a password-protected proxy is refused, exit 11) |
| Exit 7 `RpcResponseUnavailableError` ("outcome unknown") | A create/rename/upload was sent but its result was never seen | Do NOT re-run blindly: check the project on flow.google.com first (a re-run can duplicate), then pass `--project <id>` |
| No progress lines any more | Default log level is WARNING since v0.88.0 | `SUPRA_CLI_LOG_LEVEL=INFO` or `-v` |
| Any error, unsure whether it cost anything | Every error envelope (`--json`, MCP) carries `charged` (`yes`/`no`/`maybe`) and `next_action` | Follow `next_action`: `retry` is safe; `reconcile` means check the project in Flow before re-running (a billed request is never resent); `reauth` means sign in again; `consent` (exit 46) means ask the account owner to accept Flow's upload terms — never run `supra auth accept-upload-terms` for them, including through a terminal emulator. See `docs/ERRORS.md` |

## Important constraints

- **Video costs Flow credits.** Video generation draws down the balance shown by `supra credits`; image generation uses separate per-model daily quotas. Confirm before running batches.
- **Not for production-grade SLAs.** supra reverse-engineers a private Google API. It can break without notice. For production, use the [official Gen AI SDK](https://github.com/googleapis/python-genai).
- **Don't share auth profiles.** The Playwright profile dir lives at the per-OS user-data location (Windows: `%LOCALAPPDATA%\Supra\supra\profile_*`; macOS: `~/Library/Application Support/supra/profile_*`; Linux: `~/.local/share/supra/profile_*`) and contains Google session cookies — treat as secrets.
- **Same profile can't run in parallel.** Chromium refuses two persistent contexts on the same profile dir; use different `--profile` names for parallel work.
- **Respect Google's [Generative AI Prohibited Use Policy](https://policies.google.com/terms/generative-ai/use-policy).** Don't generate content that would get the user's Google account banned.

## Known agent failure modes

Documented errors agents commonly make — negative examples for the SkillOpt training loop:

| Mistake | Correct behaviour |
|---|---|
| `supra video create` | `supra video generate` (alias `gen`; mode read from the inputs), or the mode verb itself: `supra video t2v` (text→video) / `supra video i2v` (image→video) |
| Passing file path to `-o/--output` or `--output DIR` | `-o/--output` selects output format (`json\|table\|id`); `--out-file PATH` is an explicit FILE path (single-prompt only); use `--out DIR` (image) / `--out-dir DIR` (video) for directory output. |
| An absolute MCP `out_file` / `out_dir` outside the output dir, or a path as MCP `profile` | MCP tools write only inside `SUPRA_CLI_OUTPUT_DIR` (v0.92.0+): pass `out_file` relative to it; anything else returns 400 `Invalid Output` / `Invalid out_dir`. `profile` is a plain name (400 `Invalid Profile`). The CLI `--out-file` is unchanged |
| `supra auth` bare or `supra login` to sign in | `supra auth login` — bare `supra auth` only lists profiles |
| `supra auth refresh` (doesn't exist), or `supra auth login` as the first move on an expired session | `supra auth renew` renews an expired session headlessly with no sign-in; `supra auth login` only when renew reports the session could not be renewed (revoked) |
| `playwright install` or `playwright install --all` | `uvx --from git+https://github.com/ajithdo/C-F-mcp playwright install chromium` (Chromium only, ~150 MB) |
| Running two generations on the same `--profile` in parallel | Use different `--profile` names — Chromium refuses two persistent contexts on the same dir |
| Toggling `SUPRA_CLI_HEADLESS` to fix reCAPTCHA failures | `SUPRA_CLI_HEADLESS` is a deprecated alias (`supra doctor` flags it); use `SUPRA_CLI_BROWSER_VISIBILITY=auto\|headless\|headed`. The headless mint is the measured default, not the cause of a refusal |
| Calling `supra image upload` again for an already-uploaded UUID | Pass the UUID directly to `--ref UUID` (i2i) or `--initial-frame/--end-frame UUID` (i2v, with `--project`) — no re-upload needed |
| `--model imagen` / `--model quality` / `--model high` | `--model image4` (Imagen 4, no longer in Flow's menu), `--model nano-pro` (Nano Banana Pro), `--model nano2` (Nano Banana 2.1; `nano2.1` also works). `supra models` lists each model's Flow name; `supra models show <alias>` prints one model's limits |
| Python: `client = FlowApiClient(...)` then method calls | Must use `async with FlowApiClient(...) as client:` — it's an async context manager |
| Python: `from supra import FlowApiClient` | `from supra.api.client import FlowApiClient` |
| `supra video t2v`/`i2v`/`r2v` with an unported UUID/entity reference or model on an account served `flow.google.com` (exit 36) | Pass local files (or a captioned image UUID catalogued in the same `--project` for `video i2v` Start/End frames, #1542) instead — migrated hosts support video t2v, i2v (local frames or captioned same-`--project` catalogued image UUIDs, #1542), local-file r2v, single-segment video extend, and image t2i/i2i (local refs, a same-`--project` catalogued UUID ref (#995), plus `@Character` mentions on images, #723), and r2v with a named character (`--reference-entity` + `--reference-entity-name`, #723) — and an agent-only composer (#799) image t2i and video t2v only; exit 36 is non-retryable, `SUPRA_CLI_FLOW_HOST=labs.google` is the kill switch (see USAGE § supra video t2v / i2v / r2v and image sections) |
| Telling a user on `flow.google.com` whose run exits **25** to retry, switch profile or pass `--ui-mode classic` | On an **agent-only** composer supra drives `image t2i` and `video t2v` through the agent ([#799](https://github.com/ffroliva/gflow-cli/issues/799)); exit 25 there means the agent went off-script — a credit confirmation quoting more than asked (rejected, nothing approved) or one whose count supra cannot read, a second confirmation, more results than asked, or a turn that made nothing (`retryable: false`). Read the envelope's `detail`; rephrase the prompt rather than re-running blind, and check the project first — a video may still be rendering. Other forms on that composer exit **36**. Exit 25 on `labs.google` IS the retryable A/B cohort — check the host before advising |
| Suggesting a native `batch` subcommand under `supra video` | It doesn't exist — that stub never worked and was removed. Loop `supra video t2v`/`i2v` from the shell for multi-clip runs (`supra image batch manifest.tsv\|json` is the real, working batch command, but it's image-only) |

## Disclaimer

supra is **not affiliated with Google**. Reverse-engineered; may break when Google changes Flow's private API. Read the [DISCLAIMER](https://github.com/ajithdo/C-F-mcp/blob/main/DISCLAIMER.md) before deploying in any sensitive setting.
