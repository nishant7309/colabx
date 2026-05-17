from __future__ import annotations

import re
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .config import AppPaths, ensure_paths, load_state, save_state
from .exceptions import AutomationError, BrowserInstallError

COLAB_URL = "https://colab.research.google.com/"
COLAB_NEW_NOTEBOOK_URL = "https://colab.research.google.com/#create=true"
EXIT_RE = re.compile(r"__COLABX_EXIT_CODE__=(\d+)")


@dataclass
class BrowserOptions:
    show: bool = False
    timeout_seconds: int = 900
    slow_mo_ms: int = 0


class ColabBrowser:
    def __init__(self, paths: AppPaths, options: BrowserOptions):
        self.paths = paths
        self.options = options

    @contextmanager
    def _context(self) -> Iterator[tuple[object, object, object]]:
        try:
            from playwright.sync_api import Error as PlaywrightError
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise BrowserInstallError(
                "Playwright is not installed. Run `pip install -e .` first."
            ) from exc

        ensure_paths(self.paths)
        playwright = sync_playwright().start()
        context = None
        try:
            context = playwright.chromium.launch_persistent_context(
                user_data_dir=str(self.paths.profile),
                headless=not self.options.show,
                slow_mo=self.options.slow_mo_ms,
                downloads_path=str(self.paths.downloads),
                args=["--disable-blink-features=AutomationControlled"],
            )
            try:
                context.grant_permissions(
                    ["clipboard-read", "clipboard-write"],
                    origin="https://colab.research.google.com",
                )
            except Exception:
                pass
            page = context.pages[0] if context.pages else context.new_page()
            page.set_default_timeout(30_000)
            page.set_default_navigation_timeout(45_000)
            yield playwright, context, page
        except PlaywrightError as exc:
            message = str(exc)
            if "Executable doesn't exist" in message or "browserType.launch" in message:
                raise BrowserInstallError(
                    "Playwright Chromium is missing. Run `python -m playwright install chromium`."
                ) from exc
            raise
        finally:
            if context is not None:
                context.close()
            playwright.stop()

    def login(self, wait_for_user: bool = True) -> None:
        with self._context() as (_, _, page):
            page.goto(COLAB_URL, wait_until="domcontentloaded")
            if self.options.show and wait_for_user:
                input("Finish Google/Colab sign-in in the browser, then press Enter here...")
            state = load_state(self.paths)
            state["last_login_check_url"] = page.url
            save_state(self.paths, state)

    def open_notebook(self) -> str:
        with self._context() as (_, _, page):
            self._open_notebook_page(page)
            return page.url

    def run_cell(self, code: str) -> int | None:
        with self._context() as (_, _, page):
            self._open_notebook_page(page)
            self._paste_and_run_cell(page, code)
            state = load_state(self.paths)
            state["last_notebook_url"] = page.url
            save_state(self.paths, state)
            return self._stream_output_until_exit(page)

    def _open_notebook_page(self, page: object) -> None:
        state = load_state(self.paths)
        target = state.get("last_notebook_url") or COLAB_NEW_NOTEBOOK_URL
        page.goto(str(target), wait_until="domcontentloaded", timeout=45_000)
        self._wait_for_colab_shell(page)

    def _wait_for_colab_shell(self, page: object) -> None:
        shell_timeout = min(45, max(10, self.options.timeout_seconds))
        deadline = time.monotonic() + shell_timeout
        selectors = [
            "colab-toolbar-button",
            "colab-connect-button",
            "colab-run-button",
            "div.cell",
            "textarea",
        ]
        while time.monotonic() < deadline:
            for selector in selectors:
                try:
                    if page.locator(selector).count() > 0:
                        return
                except Exception:
                    pass
            time.sleep(1)
        if self.options.show:
            return
        raise AutomationError(
            "Colab did not finish loading. Re-run with `--show` to handle login or prompts."
        )

    def _paste_and_run_cell(self, page: object, code: str) -> None:
        try:
            page.keyboard.press("Escape")
            page.keyboard.press("Control+M")
            page.keyboard.press("B")
            page.keyboard.insert_text(code)
            page.keyboard.press("Shift+Enter")
            return
        except Exception as exc:
            if not self.options.show:
                raise AutomationError(
                    "Could not inject a notebook cell. Re-run with `--show` so Colab can be "
                    "handled visibly."
                ) from exc

        raise AutomationError("Could not inject a notebook cell.")

    def _stream_output_until_exit(self, page: object) -> int | None:
        deadline = time.monotonic() + self.options.timeout_seconds
        printed = ""
        while time.monotonic() < deadline:
            visible_text = self._collect_output_text(page)
            if visible_text and visible_text != printed:
                delta = visible_text[len(printed) :]
                print(delta, end="", flush=True)
                printed = visible_text
            match = EXIT_RE.search(visible_text)
            if match:
                return int(match.group(1))
            time.sleep(1)
        return None

    def _collect_output_text(self, page: object) -> str:
        selectors = [
            "colab-output-area",
            ".output",
            ".stream",
            "pre",
        ]
        chunks: list[str] = []
        for selector in selectors:
            try:
                texts = page.locator(selector).all_inner_texts()
            except Exception:
                continue
            chunks.extend(texts)
        return "\n".join(chunk for chunk in chunks if chunk)


def profile_has_state(profile: Path) -> bool:
    return profile.exists() and any(profile.iterdir())
