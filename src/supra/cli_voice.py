"""Speech synthesis commands: ``supra voice tts``."""

from __future__ import annotations

from pathlib import Path

import click

from supra._cli_helpers import spends_credits
from supra.cli_audio import TTS_HELP, run_tts, tts_options
from supra.services.audio_narration import Provider


@click.group()
def voice() -> None:
    """Synthesize speech from text.

    Flow Character voice presets are listed by `supra character voices`.
    """


@spends_credits(False)
@voice.command("tts", help=TTS_HELP)
@tts_options
def tts_command(
    text: str | None,
    text_file: Path | None,
    out_file: Path,
    provider: Provider,
    voice: str | None,
    rate: str,
    pitch: str,
    as_json: bool,
    output_format: str = "table",
) -> None:
    run_tts(
        text=text,
        text_file=text_file,
        out_file=out_file,
        provider=provider,
        voice=voice,
        rate=rate,
        pitch=pitch,
        as_json=as_json,
        output_format=output_format,
        cli_command="voice tts",
    )
