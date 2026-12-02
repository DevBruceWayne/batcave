"""Sıfır-token Git durum okuyucu (aktif dal, değişen dosyalar ve son commitler)."""

from __future__ import annotations

import subprocess
from pathlib import Path


def _run_git(cwd: Path, *args: str) -> str:
    try:
        res = subprocess.run(
            ["git", "-C", str(cwd), *args],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
        )
        return res.stdout.strip() if res.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def get_git_snapshot(project_dir: Path, commit_limit: int = 3) -> dict[str, object]:
    """Git reposu varsa aktif dal, kirli dosya sayısı ve son commitleri döndürür."""
    root = project_dir.resolve()
    branch = _run_git(root, "rev-parse", "--abbrev-ref", "HEAD")
    if not branch:
        return {"is_git_repo": False}

    status_raw = _run_git(root, "status", "--short")
    dirty_files = [ln.strip() for ln in status_raw.splitlines() if ln.strip()]
    log_raw = _run_git(root, "log", f"-n{commit_limit}", "--oneline")
    recent_commits = [ln.strip() for ln in log_raw.splitlines() if ln.strip()]

    return {
        "is_git_repo": True,
        "branch": branch,
        "dirty_count": len(dirty_files),
        "dirty_files": dirty_files[:8],
        "recent_commits": recent_commits,
    }
