"""Read-only MCP tool for local media catalog lookups (#897)."""

from __future__ import annotations

from typing import Any

from supra.mcp import tools as common
from supra.mcp.server import server
from supra.services.media_recovery import check_media, resolve_asset


@server.tool(
    name="supra_check_media",
    description=(
        "Check a catalogued video media ID against Flow's own generation record without "
        "downloading the clip. Reports Flow's state and any existing local files."
    ),
)
@common._guarded  # pyright: ignore[reportPrivateUsage]
async def supra_check_media(
    media_id: str,
    profile: str | None = None,
) -> dict[str, Any]:
    """Check Flow's status record and return the shared CLI result shape."""
    # The catalog row names the profile whose browser the check opens.
    owner = resolve_asset(media_id, profile=profile, route="mcp.check_media").profile_name
    async with common._profile_lock(owner):  # pyright: ignore[reportPrivateUsage]
        result = await check_media(media_id=media_id, profile=owner)
    return {"status": "ok", **result.as_dict()}
