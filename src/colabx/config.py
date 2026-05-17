from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from platformdirs import user_data_dir

APP_NAME = "colabx"
APP_AUTHOR = "colabx"


@dataclass(frozen=True)
class AppPaths:
    root: Path
    profile: Path
    downloads: Path
    logs: Path
    state_file: Path


def default_root() -> Path:
    return Path(user_data_dir(APP_NAME, APP_AUTHOR))


def resolve_paths(root: Path | None = None) -> AppPaths:
    base = root or default_root()
    return AppPaths(
        root=base,
        profile=base / "browser-profile",
        downloads=base / "downloads",
        logs=base / "logs",
        state_file=base / "state.json",
    )


def ensure_paths(paths: AppPaths) -> None:
    paths.root.mkdir(parents=True, exist_ok=True)
    paths.profile.mkdir(parents=True, exist_ok=True)
    paths.downloads.mkdir(parents=True, exist_ok=True)
    paths.logs.mkdir(parents=True, exist_ok=True)


def load_state(paths: AppPaths) -> dict[str, Any]:
    if not paths.state_file.exists():
        return {}
    try:
        return json.loads(paths.state_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def save_state(paths: AppPaths, state: dict[str, Any]) -> None:
    ensure_paths(paths)
    paths.state_file.write_text(json.dumps(state, indent=2, sort_keys=True), encoding="utf-8")


def clear_profile(paths: AppPaths) -> None:
    if paths.profile.exists():
        shutil.rmtree(paths.profile)
    if paths.state_file.exists():
        paths.state_file.unlink()
