"""Pins the `supra config` key registry to the keys the code actually reads (#1726)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Literal, get_origin

import pytest
from pydantic import AliasChoices, SecretStr

from supra.config import Settings
from supra.services import config_keys
from supra.services.config_keys import REGISTRY, is_supra_key, lookup, spellings, suggest

ROOT = Path(__file__).resolve().parents[2]
_KEY = r"(?:SUPRA|FLOW_CLI)_[A-Z0-9_]+"

# Keys named in .env.template that are not registry keys, with the reason.
TEMPLATE_EXCLUSIONS = {
    "SUPRA_CLI_GEMINI_API_KEY": "removed in v0.46.0; the template only documents the removal",
    "SUPRA_CLI_GEMINI_MODEL": "removed in v0.46.0; the template only documents the removal",
}
# Literals read in src/ that are not configuration keys, with the reason.
SOURCE_EXCLUSIONS: dict[str, str] = {}


def _settings_spellings(field: str) -> tuple[str, ...]:
    alias = Settings.model_fields[field].validation_alias
    if isinstance(alias, AliasChoices):
        return tuple(str(choice) for choice in alias.choices)
    if isinstance(alias, str):
        return (alias,)
    return (f"SUPRA_CLI_{field.upper()}",)


def _specs_by_field() -> dict[str, list[config_keys.KeySpec]]:
    found: dict[str, list[config_keys.KeySpec]] = {}
    for spec in {id(s): s for s in REGISTRY.values()}.values():
        if spec.field is not None:
            found.setdefault(spec.field, []).append(spec)
    return found


def test_every_settings_field_has_exactly_one_entry() -> None:
    by_field = _specs_by_field()
    assert set(by_field) == set(Settings.model_fields)
    assert all(len(specs) == 1 for specs in by_field.values())


def test_spellings_follow_each_fields_alias_choices_in_order() -> None:
    for field, (spec,) in _specs_by_field().items():
        assert spellings(spec) == _settings_spellings(field), field


def test_every_secret_field_is_sensitive() -> None:
    checked = 0
    for field, (spec,) in _specs_by_field().items():
        if Settings.model_fields[field].annotation in (SecretStr | None, SecretStr):
            assert spec.sensitive, field
            checked += 1
    assert checked > 0


def test_environment_only_set_is_exactly_the_documented_one() -> None:
    env_only = {s.name for s in set(REGISTRY.values()) if not s.file_effective}
    assert env_only == {
        "SUPRA_CLI_EXPERIMENTAL_TRANSPORTS",
        "SUPRA_CLI_PROJECT_NAME",
        "SUPRA_CLI_AUTH_BROWSER",
        "SUPRA_CLI_LOG_REQUEST_HEADERS",
    }


def test_delegated_set_is_exactly_the_documented_one() -> None:
    delegated = {s.name: s.delegation for s in set(REGISTRY.values()) if s.delegation}
    assert delegated == {"SUPRA_CLI_PROFILE": "profile", "SUPRA_CLI_TELEMETRY": "telemetry"}


def test_sensitive_set_is_exactly_the_documented_one() -> None:
    sensitive = {s.name for s in REGISTRY.values() if s.sensitive}
    assert sensitive == {
        "SUPRA_CLI_LLM_API_KEY",
        "SUPRA_CLI_GEMINI_TTS_API_KEY",
        "ELEVENLABS_API_KEY",
        "SUPRA_CLI_DAEMON_TOKEN",
        "SUPRA_CLI_BROWSER_PROXY",
    }
    assert lookup("SUPRA_CLI_BROWSER_PROXY").mask_tail is False  # type: ignore[union-attr]
    assert lookup("SUPRA_DAEMON_TOKEN") is lookup("SUPRA_CLI_DAEMON_TOKEN")


def test_every_key_that_can_hold_a_url_hides_its_credentials() -> None:
    """A URL's user:password@ is a credential: a new URL-valued key must say how it is hidden.

    Matched by name; a key holding a fixed set of choices (a ``Literal``) cannot hold one.
    """
    url_like = re.compile(r"(URL|URI|ENDPOINT|PROXY|HOST|SERVER|DSN|ADDR(ESS)?)$")

    def fixed_choices(field: str | None) -> bool:
        info = Settings.model_fields.get(field or "")
        return info is not None and get_origin(info.annotation) is Literal

    unhidden = {
        s.name
        for s in REGISTRY.values()
        if url_like.search(s.name) and not (s.url or s.sensitive or fixed_choices(s.field))
    }
    assert unhidden == set()
    assert {s.name for s in REGISTRY.values() if s.url} == {
        "SUPRA_CLI_LLM_BASE_URL",
        "SUPRA_CLI_STORAGE_URI",
    }


def test_keys_outside_settings_and_their_flags() -> None:
    outside = {s.name for s in REGISTRY.values() if s.field is None}
    assert outside == {
        "SUPRA_CLI_PROJECT_NAME",
        "SUPRA_CLI_AUTH_BROWSER",
        "SUPRA_CLI_LOG_REQUEST_HEADERS",
        "SUPRA_CLI_EXPERIMENTAL_TRANSPORTS",
        "SUPRA_CLI_TELEMETRY",
    }
    assert lookup("SUPRA_CLI_EXPERIMENTAL_TRANSPORTS").file_effective is False  # type: ignore[union-attr]
    assert lookup("SUPRA_CLI_TELEMETRY").delegation == "telemetry"  # type: ignore[union-attr]
    assert lookup("SUPRA_CLI_PROFILE").delegation == "profile"  # type: ignore[union-attr]
    assert lookup("SUPRA_MCP_NO_SPEND").name == "SUPRA_MCP_NO_SPEND"  # type: ignore[union-attr]


def test_deprecated_keys_name_their_replacement() -> None:
    expected = {
        "SUPRA_CLI_HEADLESS": "SUPRA_CLI_BROWSER_VISIBILITY",
        "SUPRA_CLI_PREFER_CLASSIC": "SUPRA_CLI_UI_MODE",
        "SUPRA_CLI_FORCE_AGENT_UI": "SUPRA_CLI_UI_MODE",
    }
    for name, replacement in expected.items():
        assert lookup(name).deprecated_by == replacement  # type: ignore[union-attr]
    assert {s.name for s in REGISTRY.values() if s.deprecated_by} == set(expected)
    assert all(s.deprecated_by in REGISTRY for s in REGISTRY.values() if s.deprecated_by)


def test_every_template_key_is_in_the_registry() -> None:
    text = (ROOT / ".env.template").read_text(encoding="utf-8")
    keys = set(re.findall(rf"\b{_KEY}", text)) - set(TEMPLATE_EXCLUSIONS)
    assert not {k for k in keys if k not in REGISTRY}


def test_every_key_read_in_src_is_in_the_registry() -> None:
    pattern = re.compile(
        rf"(?:os\.getenv\(|os\.environ\.get\(|os\.environ\[|envvar=)\s*[\"']({_KEY})[\"']"
    )
    read: set[str] = set()
    for path in (ROOT / "src" / "supra").rglob("*.py"):
        read.update(pattern.findall(path.read_text(encoding="utf-8")))
    assert read, "the source scan found nothing; the pattern is broken"
    assert not {k for k in read - set(SOURCE_EXCLUSIONS) if k not in REGISTRY}


def test_lookup_is_case_insensitive_and_resolves_aliases() -> None:
    spec = lookup("supra_cli_max_credits")
    assert spec is not None and spec.name == "SUPRA_CLI_MAX_CREDITS"
    assert lookup("supra_daemon_port") is lookup("SUPRA_CLI_DAEMON_PORT")
    assert lookup("NOPE") is None


def test_suggest_returns_the_closest_canonical_name() -> None:
    assert suggest("SUPRA_CLI_MAX_CREDIT") == "SUPRA_CLI_MAX_CREDITS"
    assert suggest("NOPE") is None


def test_is_supra_key() -> None:
    assert is_supra_key("supra_cli_x") and is_supra_key("FLOW_CLI_X")
    assert not is_supra_key("PATH")


@pytest.mark.parametrize("name", ["SUPRA_CLI_LLM_TIMEOUT", "SUPRA_CLI_LLM_MAX_TOTAL_SECONDS"])
def test_prompt_tool_timeout_keys_are_registered(name: str) -> None:
    spec = REGISTRY.get(name)
    assert spec is not None
    assert not spec.sensitive
