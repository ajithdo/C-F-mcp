# SPDX-License-Identifier: MIT
"""Build the once-per-session MCP ``instructions`` brief (#1604).

Reads ``docs/OVERVIEW.md`` through :mod:`supra.docs_catalog` so both CLI
(``supra docs overview``) and MCP share one source of truth, while honoring the
``--no-spend`` truth rule (#495/#496) so unregistered tools are never advertised.
"""

from __future__ import annotations

from supra import docs_catalog
from supra.errors import ConfigurationError

_MCP_PREFACE = (
    "Use registered MCP tools (not shell `supra` commands). Always confirm with the user "
    "before starting a credit-spending generation or raising `max_credits`. Read `supra://docs` "
    "for the topic index or `supra://docs/<topic>` (from `error.docs`) when a call fails.\n\n"
)

_FALLBACK_OVERVIEW = (
    "# supra Agent Overview\n\n"
    "Call `supra_auth_status` before generation. Inspect models with `supra_list_models` "
    "and capabilities with `capabilities://self`. Cap video spend with `max_credits` (confirm with "
    "the user before raising it). Never blindly resend when `charged` is `yes` or `maybe` "
    "(`next_action: reconcile`). On any error, inspect `next_action`, `charged`, and read "
    "`error.docs` (`supra://docs/<topic>`)."
)

_NO_SPEND_INSTRUCTIONS = """\
# supra MCP Agent Brief (NO-SPEND mode)

This server runs in **NO-SPEND mode**: all credit-spending tools (`supra_generate_image`,
`supra_generate_video`, `supra_upscale_video`, `supra_extend_video`, `supra_edit_video`,
`supra_movie_run`, `supra_generate_audio`) are NOT registered and any call to them fails
as an unknown tool. Do not attempt paid generation or work around the policy; ask the
operator to restart without `--no-spend` / `SUPRA_MCP_NO_SPEND` if generation is needed.

## Available Surfaces
- **Discovery & status (0 credits):** `supra_auth_status`, `supra_get_credits`,
  `supra_list_projects`, `supra_list_models`, `supra_list_tools`, `supra_usage_stats`,
  `supra_doctor_composer`, `supra_feedback` (an issue draft from a local incident bundle),
  `capabilities://self`.
- **Characters, media & recovery (0 credits):** `supra_character_list`,
  `supra_character_show`, `supra_character_voices`, `supra_character_create` (from local image),
  `supra_media_trash`, `supra_media_restore`, `supra_download_media`, `supra_check_media`.
- **Agent instructions (0 credits):** `supra_instructions_add`, `supra_instructions_apply`,
  `supra_instructions_list`, `supra_instructions_rm`, `supra_instructions_set_enabled`,
  `supra_instructions_toggle_mode`.
- **Local media, narration & image upscale:** `supra_video_assemble`, `supra_video_transcribe`,
  `supra_video_captions`, `supra_voice_tts` (`supra_narrate` is its deprecated name),
  `supra_upscale_image`. The image upscale tool accepts
  `2k` within the image quota and refuses `4k` before opening a browser because its cost is unknown.
- **Documentation resources:** read `supra://docs` for the topic index, `supra://docs/{topic}`
  for a single topic, `supra://docs/{topic}/{section}` for one `##` section of a topic, and
  `supra://docs/known-issues` for known issues.

## Errors, `charged`, `next_action`, and `docs`
Every application failure returns an RFC 9457 error envelope (a call that fails the tool's
input schema returns only a plain validation message) with `charged` (`no|maybe|yes`),
`next_action` (`retry`, `retry_after`, `wait`, `reauth`, `fix_input`, `reconcile`, `consent`,
`none`), `retryable`, and `docs` (`supra://docs/<topic>`). Read the topic named in `error.docs`
rather than retrying blindly. `consent` (exit 46) means Flow wants the account owner to accept
its upload terms: ask the owner, do not retry, and never run `supra auth accept-upload-terms`
yourself.
"""


def build_mcp_instructions(*, no_spend: bool = False) -> str:
    """Return MCP initialization ``instructions`` matching the active spend policy."""
    if no_spend:
        return _NO_SPEND_INSTRUCTIONS
    try:
        body = docs_catalog.read(docs_catalog.resolve("overview")).strip()
    except ConfigurationError:
        body = _FALLBACK_OVERVIEW
    return _MCP_PREFACE + body
