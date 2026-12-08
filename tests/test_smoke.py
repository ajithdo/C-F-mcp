"""Smoke tests that run without auth or network."""

from __future__ import annotations

import subprocess
import sys
from importlib.metadata import version as _pkg_version


def test_help_exits_zero() -> None:
    """`supra --help` should print and exit 0."""
    result = subprocess.run(
        [sys.executable, "-m", "supra", "--help"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "supra" in result.stdout.lower() or "usage" in result.stdout.lower()


def test_imports_succeed() -> None:
    """All public modules import without error."""
    import supra  # noqa
    import supra.auth  # noqa
    import supra.cli  # noqa
    import supra.api.client  # noqa
    import supra.api.dto  # noqa

    assert supra.__version__ == _pkg_version("supra-mcp")
