"""Every shipped ``SupraError`` subclass, whichever test modules ran first (#1663, #1715)."""

from __future__ import annotations

import importlib
import re
from pathlib import Path

import supra.errors as errors_module
from supra.errors import SupraError

_SRC = Path(__file__).resolve().parents[1] / "src" / "supra"


def import_error_modules() -> None:
    """Import every module that subclasses a class from :mod:`supra.errors`."""
    names = {
        n
        for n, v in vars(errors_module).items()
        if isinstance(v, type) and issubclass(v, SupraError)
    }
    assert names, "no error classes found: the walk below would check nothing"
    base = re.compile(r"^class \w+\((?:\w+\.)?(\w+)\)", re.M)
    for path in _SRC.rglob("*.py"):
        if path.name != "errors.py" and names & set(base.findall(path.read_text("utf-8"))):
            parts = path.relative_to(_SRC).with_suffix("").parts
            importlib.import_module(".".join(("supra", *parts)).removesuffix(".__init__"))


def all_error_classes() -> list[type[SupraError]]:
    import_error_modules()
    seen: list[type[SupraError]] = []
    stack: list[type[SupraError]] = [SupraError]
    while stack:
        cls = stack.pop()
        if cls not in seen:
            seen.append(cls)
            stack.extend(cls.__subclasses__())
    # Shipped classes only: other test modules define throwaway subclasses.
    return [c for c in seen if c.__module__.startswith("supra")]
