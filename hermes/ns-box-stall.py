#!/usr/bin/env python3
"""There is work queued and the box has stopped publishing.

The loop has two halves and only one of them was watched: the watchdog reads the tick's state and
the scheduler's incidents, both of which live on this machine. Nothing noticed the box going quiet -
2.7 days of silence on 4-7 December, with a queued request waiting the whole time and the tick
blocked on its result.

So this compares the two artefacts that say what should be happening: the queue on main says work is
owed, and the newest result on the results branch says the box last answered. A queue entry with no
done directory is pending; if anything is pending and the box has not published for a while, the box
is stalled and saying so is the whole job.

Two things it deliberately does not count as a stall:

  * a `manual` request - it waits for a person at the screen by design, so a quiet box with one
    queued is normal;
  * a quiet box with nothing queued - the runner ticks every minute and has nothing to do, which is
    what an empty queue looks like from the results branch.

The message carries no age and no timestamps, so the watchdog's once-per-distinct-text marker keeps
it to one message per stall rather than one per hour.
"""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/opt/data/neuralscreen-linux")
STALL_MINUTES = 90


def git(*args: str, timeout: int = 25) -> str:
    try:
        done = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True,
                              text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout if done.returncode == 0 else ""


def main() -> int:
    if not (REPO / ".git").exists():
        return 0
    git("fetch", "-q", "origin", "main", "results", timeout=30)

    queued = [line for line in git("ls-tree", "--name-only", "origin/main", "runs/queue/").split()
              if line.endswith(".json")]
    done = {Path(line).name for line in
            git("ls-tree", "--name-only", "origin/results", "runs/done/").split()}
    pending = []
    for path in queued:
        request_id = Path(path).stem
        if request_id in done:
            continue
        body = git("show", f"origin/main:{path}")
        try:
            request = json.loads(body or "{}")
        except ValueError:
            continue
        if request.get("manual") is True:
            continue
        pending.append(request_id)

    if not pending:
        return 0

    stamp = git("log", "-1", "--format=%ct", "origin/results").strip()
    if not stamp.isdigit():
        print(f"{len(pending)} request(s) are queued and the results branch does not exist yet - "
              f"the box has never published. Nothing can run until its runner does.")
        return 0
    hours = (datetime.now(timezone.utc) - datetime.fromtimestamp(int(stamp), timezone.utc)
             ).total_seconds() / 3600
    if hours * 60 < STALL_MINUTES:
        return 0

    print(f"{len(pending)} request(s) are queued and the box has not published since "
          f"{datetime.fromtimestamp(int(stamp), timezone.utc):%d %B} - the oldest waiting is "
          f"`{pending[0]}`. The runner is not picking the queue up.")
    print("Check its user timer on the box (`systemctl --user status neuralscreen-runner.timer`) - "
          "and note that a stopped timer stays stopped: `run_manually.sh` stops it for the duration "
          "of a manual run and restarts it on exit, which a killed shell can skip.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
