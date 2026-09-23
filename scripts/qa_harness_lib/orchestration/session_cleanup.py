"""Authentication recovery state must be gone before a run is finalized."""
from pathlib import Path

from ..core import fail


def assert_session_cleanup(run_dir: Path) -> None:
    private = run_dir / ".session-recovery"
    if private.is_symlink():
        fail("session recovery cleanup contains an unsafe link", "session-cleanup")
    if not private.exists():
        return
    if not private.is_dir():
        fail("session recovery cleanup path is not a directory", "session-cleanup")
    for item in private.rglob("*"):
        if item.is_symlink() or not item.is_dir() or item.parent != private or item.name not in {"keys", "states"}:
            fail("run-owned authentication state or recovery lock remains; session cleanup required", "session-cleanup")
