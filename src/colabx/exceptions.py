class ColabXError(Exception):
    """Base exception for user-facing ColabX errors."""


class BrowserInstallError(ColabXError):
    """Raised when Playwright or its browser runtime is not available."""


class AutomationError(ColabXError):
    """Raised when Colab browser automation cannot continue."""
