from __future__ import annotations

from playwright.async_api import async_playwright

from supra.config import get_settings

from .internal_chromium import InternalChromiumStrategy
from .real_chrome import RealChromeStrategy

__all__ = ["InternalChromiumStrategy", "RealChromeStrategy", "async_playwright", "get_settings"]
