from __future__ import annotations

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from . import __version__
from .browser import BrowserOptions, ColabBrowser
from .config import clear_profile, ensure_paths, load_state, resolve_paths
from .doctor import collect_checks
from .exceptions import ColabXError
from .runner import Runner, RunOptions

app = typer.Typer(
    name="colabx",
    help="Run local scripts in your own Google Colab runtime from the terminal.",
    no_args_is_help=True,
)
console = Console()


def version_callback(value: bool) -> None:
    if value:
        console.print(f"colabx {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Annotated[
        bool | None,
        typer.Option("--version", callback=version_callback, help="Show version and exit."),
    ] = None,
) -> None:
    _ = version


@app.command()
def login(
    show: Annotated[
        bool,
        typer.Option("--show/--headless", help="Show the browser while checking login."),
    ] = True,
) -> None:
    """Open the local browser profile so you can sign in to Google once."""
    paths = resolve_paths()
    ensure_paths(paths)
    browser = ColabBrowser(paths, BrowserOptions(show=show))
    console.print("[colabx] opening Colab in a persistent local browser profile", markup=False)
    browser.login(wait_for_user=show)
    console.print("[colabx] login check finished", markup=False)
    console.print(f"[colabx] profile: {paths.profile}", markup=False)


@app.command()
def run(
    script: Annotated[Path, typer.Argument(help="Local Python script to run in Colab.")],
    script_args: Annotated[
        list[str] | None,
        typer.Argument(help="Arguments passed to the script after `--`."),
    ] = None,
    gpu: Annotated[
        bool,
        typer.Option("--gpu/--no-gpu", help="Require `nvidia-smi` to succeed before running."),
    ] = False,
    env: Annotated[
        list[str] | None,
        typer.Option("--env", "-e", help="Environment variable for the remote run, KEY=VALUE."),
    ] = None,
    show: Annotated[
        bool,
        typer.Option("--show/--headless", help="Show browser UI. Use --show for first runs."),
    ] = False,
    timeout: Annotated[
        int,
        typer.Option("--timeout", help="Seconds to wait for the Colab run to finish."),
    ] = 900,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Print the generated notebook cell without opening Colab."),
    ] = False,
) -> None:
    """Run a local Python script through a managed Colab notebook cell."""
    paths = resolve_paths()
    ensure_paths(paths)
    options = RunOptions(
        script=script,
        args=script_args or [],
        env_values=env or [],
        gpu=gpu,
        show=show,
        timeout_seconds=timeout,
        dry_run=dry_run,
    )
    try:
        code = Runner(paths, console).run(options)
    except ColabXError as exc:
        console.print(f"[red]error:[/red] {exc}")
        raise typer.Exit(1) from exc
    raise typer.Exit(code)


@app.command()
def status() -> None:
    """Show local profile and last notebook state."""
    paths = resolve_paths()
    state = load_state(paths)
    table = Table("Key", "Value")
    table.add_row("data_dir", str(paths.root))
    table.add_row("profile", str(paths.profile))
    table.add_row("profile_exists", str(paths.profile.exists()))
    table.add_row("last_notebook_url", str(state.get("last_notebook_url", "")))
    table.add_row("last_login_check_url", str(state.get("last_login_check_url", "")))
    console.print(table)


@app.command()
def doctor() -> None:
    """Check whether local dependencies and profile paths are ready."""
    paths = resolve_paths()
    ensure_paths(paths)
    table = Table("Check", "Status", "Detail")
    failed = False
    for check in collect_checks(paths):
        table.add_row(check.name, "ok" if check.ok else "missing", check.detail)
        failed = failed or not check.ok
    console.print(table)
    if failed:
        raise typer.Exit(1)


@app.command()
def logout(
    yes: Annotated[
        bool,
        typer.Option("--yes", "-y", help="Delete without confirmation."),
    ] = False,
) -> None:
    """Delete the local ColabX browser profile and state."""
    paths = resolve_paths()
    if not yes and not typer.confirm(f"Delete local ColabX profile at {paths.profile}?"):
        raise typer.Exit()
    clear_profile(paths)
    console.print("[colabx] local profile removed", markup=False)
