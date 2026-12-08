"""Every branch of the watchdog must exit 0, because cron reads a status as the job being broken.

The watchdog broke that contract for 24 consecutive runs on 2026-12-08 and nothing noticed: its last
statement was `[ -f "$marker" ] && rm -f "$marker"`, which is 1 when there is nothing to clear, so the
quiet path - the common one - exited non-zero. It had been "verified" twice by reading its output and
never its `$?`, and the first of those piped it into `head`, so the status observed belonged to `head`.

So these tests do not check what it says. They check that it finishes, in each of the three shapes that
decide its early exits: no output at all, a stale one, and a fresh one. The later blocks are skipped
because their helpers are not in the temp tree, which is exactly how the script is written to degrade.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WATCHDOG = REPO / "hermes" / "ns-progress-watchdog.sh"
TICK_OUTPUT = "cron/output/b639f19f57ff"


def layout(tmp_path: Path, age_minutes: int | None) -> Path:
    """A profile-shaped tree with the watchdog at scripts/ and one tick output file."""
    (tmp_path / "scripts").mkdir(parents=True)
    script = tmp_path / "scripts" / "ns-progress-watchdog.sh"
    shutil.copy2(WATCHDOG, script)
    out = tmp_path / TICK_OUTPUT
    out.mkdir(parents=True)
    if age_minutes is not None:
        stamp = out / "2026-12-08_10-00-00.md"
        stamp.write_text("Status: no_change (agent run suppressed)\n")
        when = time.time() - age_minutes * 60
        os.utime(stamp, (when, when))
    return script


def run(script: Path) -> subprocess.CompletedProcess:
    # No pipe, and the status captured directly - the mistake that hid the bug was reading output
    # through `head`, whose status is not the script's.
    return subprocess.run(["bash", str(script)], capture_output=True, text=True, timeout=120,
                          cwd=str(script.parent))


def test_a_fresh_tick_exits_zero_and_says_nothing(tmp_path: Path):
    result = run(layout(tmp_path, age_minutes=1))
    assert result.returncode == 0, result.stderr
    assert result.stdout == "", result.stdout


def test_a_stale_tick_exits_zero_while_reporting(tmp_path: Path):
    result = run(layout(tmp_path, age_minutes=120))
    assert result.returncode == 0, result.stderr
    assert "has not run for" in result.stdout


def test_no_output_at_all_exits_zero(tmp_path: Path):
    result = run(layout(tmp_path, age_minutes=None))
    assert result.returncode == 0, result.stderr
    assert "produced no output" in result.stdout


def test_the_last_statement_cannot_decide_the_status():
    """The specific shape of the bug, so it cannot come back by edit.

    A bare `[ ... ] && cmd` as the final statement makes its status the script's, and a test that is
    false at the end turns a healthy run into a cron failure.
    """
    lines = [line.rstrip() for line in WATCHDOG.read_text().splitlines() if line.strip()]
    assert lines[-1] == "exit 0", f"the watchdog ends with {lines[-1]!r} instead of an explicit exit 0"
