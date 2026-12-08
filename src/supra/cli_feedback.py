"""``supra feedback [INCIDENT_ID]``: draft a GitHub issue from a local incident bundle (#1803).

It sends no incident data and files nothing. It prints the draft and a URL that opens the
repository's Bug report form prefilled; the user reviews it before submitting. The MCP twin is
``supra_feedback``.
"""

from __future__ import annotations

import functools
import re
from pathlib import Path

import click

import supra
from supra import json_output
from supra._cli_helpers import (
    OutputFormat,
    cli_leaves,
    output_format_option,
    run_with_handlers,
    spends_credits,
)
from supra.config import get_settings
from supra.services.feedback import CliCatalog, FeedbackDraft, build_draft
from supra.services.incident_reader import read_manifest
from supra.telemetry import CANONICAL_PATH_ATTR, recordable_flags

_DEFINITION_RE = re.compile(r"^[ \t]*(?:async[ \t]+)?(?:def|class)[ \t]+(\w+)", re.M)


@spends_credits(False)
@click.command("feedback")
@click.argument("incident_id", required=False)
@output_format_option(allow_id=False)
def feedback(incident_id: str | None, as_json: bool, output_format: str = "table") -> None:
    """Draft a GitHub issue from the newest local incident bundle. Sends nothing.

    \b
      supra feedback             draft from the newest complete bundle
      supra feedback ID          draft from the bundle with incident id ID

    The draft holds allow-listed metadata only: versions, OS, the command and its
    flag names, the error class, exit code and Flow host. No prompt, path, project or
    media id, token or error text; the incident id is a local correlation id. The
    printed URL opens the repository's Bug report form, prefilled, for review.
    """
    is_json = as_json or output_format == OutputFormat.JSON.value

    async def _run() -> None:
        try:
            manifest = read_manifest(get_settings().home, incident_id)
        except ValueError as exc:
            raise click.BadParameter(str(exc), param_hint="INCIDENT_ID") from None
        _emit(build_draft(manifest, feedback_catalog()), as_json=is_json)

    run_with_handlers(_run, cli_command="feedback", as_json=is_json)


def _emit(draft: FeedbackDraft, *, as_json: bool) -> None:
    if as_json:
        json_output.emit({"status": "ok", **draft.as_dict()})
        return
    click.echo(f"Title: {draft.title}\n")
    click.echo(draft.body)
    click.echo("Nothing has been sent. Open this URL to review the draft and file it on GitHub:")
    click.echo(draft.url)


@functools.cache
def feedback_catalog() -> CliCatalog:
    """The command, flag, module and package names a draft may echo, read once."""
    from importlib.metadata import packages_distributions

    from supra.cli import main  # imported here: the root group imports this module
    from supra.worker.codec import _KNOWN_TASK_TYPES  # pyright: ignore[reportPrivateUsage]

    global_flags = recordable_flags(main)
    commands = {
        getattr(cmd, CANONICAL_PATH_ATTR, " ".join(path)): recordable_flags(cmd) | global_flags
        for path, cmd, _ in cli_leaves(main)
    }
    # worker/daemon.py binds ``worker <task type>`` as the command of a queued job.
    commands |= {f"worker {task}": frozenset[str]() for task in _KNOWN_TASK_TYPES}
    return CliCatalog(
        commands=commands, frames=_defined_names(), packages=frozenset(packages_distributions())
    )


def _defined_names() -> dict[str, frozenset[str]]:
    """Each module name as ``telemetry.crash_key`` writes it -> the names its source defines."""
    package = Path(supra.__file__).parent
    names: dict[str, frozenset[str]] = {}
    for path in package.rglob("*.py"):
        parts = path.relative_to(package).with_suffix("").parts
        module = ".".join(parts[:-1] if parts[-1] == "__init__" else parts) or "supra"
        names[module] = frozenset(_DEFINITION_RE.findall(path.read_text(encoding="utf-8")))
    return names
