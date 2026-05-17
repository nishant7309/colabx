from __future__ import annotations

import importlib.util
import shutil
import sys
from dataclasses import dataclass

from .browser import profile_has_state
from .config import AppPaths


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


def collect_checks(paths: AppPaths) -> list[Check]:
    if profile_has_state(paths.profile):
        profile_detail = str(paths.profile)
    else:
        profile_detail = f"not created yet: {paths.profile}"
    return [
        Check(
            "python",
            sys.version_info >= (3, 10),
            f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
        ),
        Check(
            "playwright-package",
            importlib.util.find_spec("playwright") is not None,
            "installed" if importlib.util.find_spec("playwright") else "missing",
        ),
        Check(
            "git",
            shutil.which("git") is not None,
            shutil.which("git") or "missing",
        ),
        Check(
            "browser-profile",
            True,
            profile_detail,
        ),
        Check(
            "data-dir",
            paths.root.exists(),
            str(paths.root),
        ),
    ]
