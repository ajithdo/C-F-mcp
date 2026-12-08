"""Generate a single image via Google Flow on a logged-in Pro/Ultra profile.

This script is a minimal, runnable example of how to drive Google Flow's
image generation surface from Python. It uses the same code path as the
``supra image t2i`` CLI command — the production-validated UI-mimicry
transport that mirrors the editor flow a human developer uses on a
Google AI Pro or Ultra subscription.

Requirements
------------
- An active **Google AI Pro or Ultra subscription**. supra does not
  bypass billing, plan tiers, or usage limits — it consumes them on the
  authenticated profile's behalf.
- A Playwright Chromium user-data-dir already signed in to Flow. Create
  one once via::

      supra auth login --profile <your-profile-name>

  Set the profile name via the ``--profile`` flag or the
  ``SUPRA_EXAMPLE_PROFILE`` environment variable.

What it does
------------
1. Opens a Playwright-managed Chromium against the named profile.
2. Navigates to Flow's editor on a logged-in session.
3. Creates a new Flow project, types the prompt, submits.
4. Captures the ``batchGenerateImages`` response and downloads the PNG to
   the output directory.

The public endpoint exercised is
``aisandbox-pa.googleapis.com/flowMedia:batchGenerateImages`` — the same
URL Flow's own UI hits when you click *Create* in the editor.

Usage
-----
Default profile name via env var, default prompt::

    SUPRA_EXAMPLE_PROFILE=<your-profile> python examples/single_image_t2i.py

Custom prompt + explicit profile::

    python examples/single_image_t2i.py \\
        --profile <your-profile> \\
        --prompt "a quiet mountain lake at dawn, cinematic photography"

Output is written to ``~/supra-output/<UTC-timestamp>/image_00.png`` by
default (your home directory, not the current working directory — so running
the example from inside the supra repo does not pollute the repo root).
Override with ``--output-dir``.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
import time
from pathlib import Path

from supra import profile_store
from supra.api.client import FlowApiClient
from supra.api.image import Aspect, GenerateImageRequest, Model
from supra.api.submit_policy import BrowserVisibility

_DEFAULT_PROMPT = "a quiet mountain lake at dawn, cinematic photography"


async def _run(profile_dir: Path, prompt_text: str, output_dir: Path) -> Path:
    # Pass the transport name (string) so FlowApiClient owns the
    # setup/teardown lifecycle. Passing a pre-built instance is the
    # advanced caller-owned-lifecycle path; for a polished example,
    # the string path is what users should mirror.
    async with FlowApiClient(
        profile_dir=profile_dir, visibility=BrowserVisibility.HEADED, transport="ui_automation"
    ) as client:
        project = await client.create_project(title="supra example")
        req = GenerateImageRequest(
            prompt=prompt_text,
            aspect=Aspect.PORTRAIT,
            model=Model.NARWHAL,
        )
        image = await client.generate_image(project_id=project.project_id, req=req)
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "image_00.png"
        return await client.download_image(image, target)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--profile",
        default=os.getenv("SUPRA_EXAMPLE_PROFILE"),
        help=(
            "Profile name (must be signed in via "
            "`supra auth login --profile <name>`). "
            "Defaults to $SUPRA_EXAMPLE_PROFILE."
        ),
    )
    parser.add_argument(
        "--prompt",
        default=_DEFAULT_PROMPT,
        help="Prompt text to generate from.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory to write the PNG. Defaults to ~/supra-output/<UTC>/.",
    )
    args = parser.parse_args()

    if not args.profile:
        print(
            "error: --profile is required (or set SUPRA_EXAMPLE_PROFILE). "
            "Run `supra auth login --profile <name>` first to create one.",
            file=sys.stderr,
        )
        sys.exit(2)

    profile_dir = profile_store.profile_dir(args.profile)
    if not profile_dir.exists():
        print(
            f"error: profile dir does not exist: {profile_dir}. "
            f"Run `supra auth login --profile {args.profile}` first.",
            file=sys.stderr,
        )
        sys.exit(2)

    output_dir = args.output_dir or (
        Path.home() / "supra-output" / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    )
    saved = asyncio.run(_run(profile_dir, args.prompt, output_dir))
    print(f"\nImage saved: {saved} ({saved.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
