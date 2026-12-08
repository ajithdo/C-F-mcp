"""CLI tests for `supra video edit`."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any, ClassVar
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from supra.api.dto import ProjectInfo
from supra.api.video import VideoResult, VideoStarted, VideoStatus
from supra.cli import main

_PID = "11111111-1111-1111-1111-111111111111"
_MID = "22222222-2222-2222-2222-222222222222"
_WF = "33333333-3333-3333-3333-333333333333"
_MP4_BYTES = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom"
_PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16


def test_video_edit_help_lists_options_and_no_count() -> None:
    res = CliRunner().invoke(main, ["video", "edit", "--help"])
    assert res.exit_code == 0, res.output
    assert "--ref" in res.output
    assert "--max-credits" in res.output
    assert "--resolution" in res.output
    assert "--count" not in res.output


def test_video_edit_rejects_more_than_five_refs(tmp_path: Path) -> None:
    clip = tmp_path / "clip.mp4"
    clip.write_bytes(_MP4_BYTES)
    args = ["video", "edit", str(clip), "glow"]
    for i in range(6):
        img = tmp_path / f"r{i}.png"
        img.write_bytes(b"\x89PNG\r\n\x1a\n")
        args.extend(["--ref", str(img)])
    res = CliRunner().invoke(main, args)
    assert res.exit_code == 2
    assert "at most 5" in res.output


def test_video_edit_rejects_missing_source_file(tmp_path: Path) -> None:
    res = CliRunner().invoke(main, ["video", "edit", str(tmp_path / "nope.mp4"), "glow"])
    assert res.exit_code == 2
    assert "SOURCE" in res.output


def test_video_edit_uuid_requires_project_when_uncatalogued(tmp_path: Path) -> None:
    with (
        patch("supra.cli_video_edit._resolve_profile", return_value="default"),
        patch("supra.cli_video_extend.default_project", return_value=None),
        patch("supra.cli_video_extend.lookup_project_in_catalog", return_value=None),
    ):
        res = CliRunner().invoke(main, ["video", "edit", _MID, "add snow", "--json"])
    assert res.exit_code == 11, res.output
    error = json.loads(res.stdout)["error"]
    assert "--project is required: video edit" in error["detail"]
    assert error["charged"] == "no"


def test_video_edit_json_and_out_file_and_no_max_credits(tmp_path: Path, monkeypatch: Any) -> None:
    clip = tmp_path / "in.mp4"
    downloaded = tmp_path / "dl.mp4"
    dest = tmp_path / "final.mp4"
    ref_img = tmp_path / "ref.png"
    clip.write_bytes(_MP4_BYTES)
    downloaded.write_bytes(_MP4_BYTES)
    ref_img.write_bytes(_PNG_BYTES)

    captured: dict[str, Any] = {}

    class _FakeClient:
        def __init__(self, **_kwargs: Any) -> None:
            pass

        async def __aenter__(self) -> _FakeClient:
            return self

        async def __aexit__(self, *_exc: Any) -> None:
            return None

        async def edit_video(self, **kwargs: Any) -> VideoResult:
            captured.update(kwargs)
            if kwargs.get("on_started"):
                kwargs["on_started"](
                    VideoStarted(
                        media_id=_MID, project_id=kwargs["project_id"] or _PID, workflow_id=_WF
                    )
                )
            return VideoResult(
                status=VideoStatus(media_id=_MID, status="MEDIA_GENERATION_STATUS_SUCCESSFUL"),
                local_path=downloaded,
                project_id=kwargs["project_id"] or _PID,
                workflow_id=_WF,
                quoted_credits=9,
            )

    monkeypatch.setenv("SUPRA_CLI_MAX_CREDITS", "5")
    monkeypatch.setenv("SUPRA_CLI_DB_PATH", str(tmp_path / "supra.db"))
    from supra.config import reset_settings

    reset_settings()
    try:
        with (
            patch("supra.cli_video_edit._resolve_profile", return_value="default"),
            patch("supra.cli_video_edit._make_provider_dir", return_value=tmp_path),
            patch("supra.cli_video_edit.resolve_extend_project", return_value=_PID),
            patch("supra.cli_video_edit.FlowApiClient", _FakeClient),
        ):
            res = CliRunner().invoke(
                main,
                [
                    "video",
                    "edit",
                    str(clip),
                    "golden lantern glow",
                    "--ref",
                    str(ref_img),
                    "--resolution",
                    "720p",
                    "--no-max-credits",
                    "--out-file",
                    str(dest),
                    "--json",
                ],
            )
        assert res.exit_code == 0, res.output
        payload = json.loads(res.output)
        assert payload["status"] == "ok"
        assert payload["command"] == "video edit"
        assert payload["media_id"] == _MID
        assert payload["quoted_credits"] == 9
        assert payload["local_path"] == str(dest)
        assert dest.is_file()
        assert captured["req"].max_credits is None
        assert len(captured["req"].reference_images) == 1
    finally:
        reset_settings()


class _RecordingClient:
    """A FlowApiClient that records project creation and the edit, and spends nothing."""

    created: ClassVar[list[str]] = []
    edits: ClassVar[list[dict[str, Any]]] = []

    def __init__(self, **_kwargs: Any) -> None:
        pass

    async def __aenter__(self) -> _RecordingClient:
        return self

    async def __aexit__(self, *_exc: Any) -> None:
        return None

    async def create_project(self, *, title: str) -> Any:
        self.created.append(title)
        return ProjectInfo(project_id=_PID, title=title)

    async def edit_video(self, **kwargs: Any) -> VideoResult:
        self.edits.append(kwargs)
        return VideoResult(
            status=VideoStatus(media_id=_MID, status="MEDIA_GENERATION_STATUS_SUCCESSFUL"),
            local_path=None,
            project_id=kwargs["project_id"],
            workflow_id=_WF,
        )


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[type[_RecordingClient]]:
    from supra.config import reset_settings

    monkeypatch.setenv("SUPRA_CLI_DB_PATH", str(tmp_path / "supra.db"))
    monkeypatch.delenv("SUPRA_CLI_PROJECT", raising=False)
    monkeypatch.delenv("SUPRA_CLI_FLOW_HOST", raising=False)
    reset_settings()
    _RecordingClient.created = []
    _RecordingClient.edits = []
    monkeypatch.setattr("supra.cli_video_edit._resolve_profile", lambda _p: "default")
    monkeypatch.setattr("supra.cli_video_edit._make_provider_dir", lambda _p: tmp_path)
    monkeypatch.setattr("supra.cli_video_edit.FlowApiClient", _RecordingClient)
    yield _RecordingClient
    reset_settings()


def test_unsupported_local_video_is_exit_11_before_any_project(
    tmp_path: Path, client: type[_RecordingClient]
) -> None:
    not_a_video = tmp_path / "notes.mp4"
    not_a_video.write_text("plain text, not a container")
    res = CliRunner().invoke(main, ["video", "edit", str(not_a_video), "glow", "--json"])
    assert res.exit_code == 11, res.output
    error = json.loads(res.stdout)["error"]
    assert error["charged"] == "no"
    assert "cannot upload this file" in error["detail"]
    assert client.created == []
    assert client.edits == []


def test_labs_host_is_exit_36_before_any_project(
    tmp_path: Path, client: type[_RecordingClient], monkeypatch: pytest.MonkeyPatch
) -> None:
    from supra.config import reset_settings

    clip = tmp_path / "in.mp4"
    clip.write_bytes(_MP4_BYTES)
    monkeypatch.setenv("SUPRA_CLI_FLOW_HOST", "labs.google")
    reset_settings()
    res = CliRunner().invoke(main, ["video", "edit", str(clip), "glow", "--json"])
    assert res.exit_code == 36, res.output
    assert client.created == []


def test_the_default_project_pin_is_honoured(
    tmp_path: Path, client: type[_RecordingClient], monkeypatch: pytest.MonkeyPatch
) -> None:
    from supra.config import reset_settings

    pinned = "99999999-9999-9999-9999-999999999999"
    clip = tmp_path / "in.mp4"
    clip.write_bytes(_MP4_BYTES)
    monkeypatch.setenv("SUPRA_CLI_PROJECT", pinned)
    reset_settings()
    res = CliRunner().invoke(main, ["video", "edit", str(clip), "glow", "--json"])
    assert res.exit_code == 0, res.output
    assert client.created == []
    assert client.edits[0]["project_id"] == pinned


def test_a_local_video_without_a_project_gets_one_after_validation(
    tmp_path: Path, client: type[_RecordingClient]
) -> None:
    clip = tmp_path / "in.mp4"
    clip.write_bytes(_MP4_BYTES)
    res = CliRunner().invoke(main, ["video", "edit", str(clip), "golden glow", "--json"])
    assert res.exit_code == 0, res.output
    assert len(client.created) == 1
    assert client.edits[0]["project_id"] == _PID


def test_an_empty_prompt_is_a_usage_error(tmp_path: Path) -> None:
    clip = tmp_path / "in.mp4"
    clip.write_bytes(_MP4_BYTES)
    res = CliRunner().invoke(main, ["video", "edit", str(clip), "   "])
    assert res.exit_code == 2
    assert "PROMPT" in res.output


def test_references_on_an_existing_clip_are_exit_11_before_any_browser(
    tmp_path: Path, client: type[_RecordingClient]
) -> None:
    ref = tmp_path / "ref.png"
    ref.write_bytes(_PNG_BYTES)
    res = CliRunner().invoke(
        main,
        ["video", "edit", _MID, "add snow", "--project", _PID, "--ref", str(ref), "--json"],
    )
    assert res.exit_code == 11, res.output
    error = json.loads(res.stdout)["error"]
    assert error["charged"] == "no"
    assert "not ported" in error["detail"]
    assert client.created == []
    assert client.edits == []


@pytest.mark.parametrize("verb", ["r2v", "gen"])
def test_a_video_clip_in_r2v_ref_is_a_usage_error_naming_video_edit(
    tmp_path: Path, client: type[_RecordingClient], verb: str
) -> None:
    """#1540: a clip plus a reference image is `video edit`, so r2v refuses it (exit 2)."""
    clip = tmp_path / "in.mp4"
    clip.write_bytes(_MP4_BYTES)
    ref = tmp_path / "ref.png"
    ref.write_bytes(_PNG_BYTES)
    res = CliRunner().invoke(
        main, ["video", verb, "glow", "--ref", str(clip), "--ref", str(ref), "--project", _PID]
    )
    assert res.exit_code == 2, res.output
    assert 'supra video edit <clip> "<prompt>" --ref <image>' in res.output
    assert client.created == []
