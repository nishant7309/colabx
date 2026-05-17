from pathlib import Path

from colabx.config import clear_profile, ensure_paths, load_state, resolve_paths, save_state


def test_paths_and_state_roundtrip(tmp_path: Path) -> None:
    paths = resolve_paths(tmp_path / "data")
    ensure_paths(paths)

    save_state(paths, {"last_notebook_url": "https://example.test"})

    assert paths.profile.exists()
    assert load_state(paths)["last_notebook_url"] == "https://example.test"


def test_clear_profile_removes_profile_and_state(tmp_path: Path) -> None:
    paths = resolve_paths(tmp_path / "data")
    ensure_paths(paths)
    save_state(paths, {"x": 1})

    clear_profile(paths)

    assert not paths.profile.exists()
    assert not paths.state_file.exists()
