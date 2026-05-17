from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from rich.console import Console

from .browser import BrowserOptions, ColabBrowser
from .config import AppPaths
from .exceptions import ColabXError
from .templates import build_runner_cell, parse_env


@dataclass(frozen=True)
class RunOptions:
    script: Path
    args: list[str]
    env_values: list[str]
    gpu: bool
    show: bool
    timeout_seconds: int
    dry_run: bool


class Runner:
    def __init__(self, paths: AppPaths, console: Console | None = None):
        self.paths = paths
        self.console = console or Console()

    def build_cell(self, options: RunOptions) -> str:
        env = parse_env(options.env_values)
        return build_runner_cell(
            script_path=options.script,
            args=options.args,
            env=env,
            require_gpu=options.gpu,
        )

    def run(self, options: RunOptions) -> int:
        cell = self.build_cell(options)
        if options.dry_run:
            self.console.print(cell, markup=False, soft_wrap=True)
            return 0

        browser = ColabBrowser(
            self.paths,
            BrowserOptions(show=options.show, timeout_seconds=options.timeout_seconds),
        )
        self.console.print("[colabx] opening your local Colab browser profile", markup=False)
        if options.gpu:
            self.console.print(
                "[colabx] GPU requested. If Colab opens a runtime prompt, choose a GPU "
                "runtime and continue.",
                markup=False,
            )
        exit_code = browser.run_cell(cell)
        if exit_code is None:
            raise ColabXError(
                "Timed out waiting for Colab output. The notebook may still be running; "
                "re-run with `--show` to inspect it."
            )
        return exit_code
