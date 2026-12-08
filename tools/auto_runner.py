#!/usr/bin/env python3
"""Turn a run request in the repository into a result in the repository.

The loop it closes: someone commits `runs/queue/<id>.json` naming an entry point and its
arguments; this runs it on the machine with the GPU and commits what happened to a results
branch. Nothing here decides what is safe to run — that is the point. The policy file and
the systemd unit that starts this live outside the repository, root-owned, so a commit
cannot loosen them; this process is the executor, and the sandbox it runs inside is the
bound. See `tools/runner_policy.example.toml` and `tools/neuralscreen-runner.service`.

What it does hold to:

  * no shell, ever. A request names an entry from the policy and gives a list of strings;
    they are passed to execve as they are, so `$(...)` in an argument is an argument.
  * no surprise entry points. An entry the policy does not name is refused, and refusal is
    written down and pushed like any other outcome, because a request nobody ran and nobody
    noticed is the one failure mode worth engineering against.
  * one run per id, ever. The id is the directory it lands in; `runs/done/<id>` means it
    happened, and a request whose id is there is skipped.
  * the runner's own checkout. It clones into its own directory and never touches the
    developer's working tree, which may have uncommitted work in it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
from pathlib import Path

MAX_ARG = 512
ENTRY_NAME = "entry"


class Refused(Exception):
    """The request is not something this runner will do."""


class RunnerError(Exception):
    """The runner itself could not proceed - and the reason goes in the journal.

    Anything git says is carried up rather than swallowed: a clone that fails inside a
    systemd unit with a bare exit code sends whoever reads the journal looking in the wrong
    place, which is exactly what happened the first time this ran.
    """


def fingerprint(path: Path) -> str:
    """Which copy of a file is running, in twelve characters.

    The first run inside the unit failed from a traceback that pointed at line 80 of a file
    I had already replaced: the pull landed and the install step did not, and nothing said
    so. A stamp makes "which code is running" answerable from the journal instead of
    inferable from a line number.
    """
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    except OSError:
        return "unreadable"


def log(message: str) -> None:
    print(f"[runner] {message}", file=sys.stderr, flush=True)


def git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    result = subprocess.run(["git", *args], cwd=str(repo), capture_output=True, text=True,
                            check=False)
    if check and result.returncode != 0:
        raise RunnerError(f"git {' '.join(args)} failed ({result.returncode}): "
                          f"{result.stderr.strip() or result.stdout.strip()}")
    return result


# The published copy is redacted, so its own digest is not the deployed file's. The deployed hash
# therefore travels in the publishing commit's subject, and the helper that reads it back lives
# outside this repository - so the format is shared rather than private, and tests/test_box_state.py
# pins the two against each other.
POLICY_COMMIT_SUBJECT = "policy {digest}: the file the box is running under"


def redact_policy(text: str) -> str:
    """The deployed policy, with anything that looks like a credential taken out.

    Every run now carries the policy it ran under, because the policy is the one input a request
    cannot carry and the deployed file is otherwise invisible from the repository: on 2026-11-10
    three runs were spent establishing that an entry named `port-profile-small` set NS_WORKER_CMD (a
    name tools/port_profile.sh never reads) while the ordinary `port-profile` had been pointed at the
    small model. Nothing in the deployed policy is a secret today - a deploy-key path, model paths,
    a display and a wine prefix - but this is published to a branch by a program nobody is watching,
    and a future entry naming a token would otherwise be committed by it.
    """
    out = []
    for line in text.splitlines():
        match = re.match(r"^(\s*)([A-Za-z0-9_]+)(\s*=\s*)(.*)$", line)
        if match and _SECRETISH.search(match.group(2)):
            out.append(f"{match.group(1)}{match.group(2)}{match.group(3)}<redacted>")
        else:
            out.append(line)
    return "\n".join(out) + "\n"


# Names that get redacted. Deliberately a short list of words rather than a clever pattern: a false
# positive costs a value in a log and a false negative costs a leak.
_SECRETISH = re.compile(r"TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|_KEY$", re.I)


def load_policy(path: Path) -> dict:
    raw = path.read_bytes()
    policy = tomllib.loads(raw.decode("utf-8"))
    # Kept so a result can carry the file it ran under. `text` is the file verbatim, which is what
    # makes a policy change visible in the diff of a run's own artefact.
    policy["_source"] = {"path": str(path), "sha256": hashlib.sha256(raw).hexdigest(),
                         "text": raw.decode("utf-8", "replace")}
    for key in ("repo_url", "worktree", "results_branch"):
        if key not in policy:
            raise SystemExit(f"the policy at {path} is missing {key!r}")
    policy.setdefault("request_branch", "main")
    policy.setdefault("max_timeout_s", 900)
    policy.setdefault("default_timeout_s", 300)
    policy.setdefault("verbose", True)
    entries = {}
    for entry in policy.get("entry", []):
        name = entry.get("name")
        argv = entry.get("argv")
        if not name or not isinstance(argv, list) or not all(isinstance(a, str) for a in argv):
            raise SystemExit(f"a policy entry is malformed: {entry!r}")
        entries[name] = entry
    policy["entries"] = entries
    return policy


def prepare_checkout(policy: dict) -> Path:
    """The runner's own clone, updated to the request branch. Never the user's tree."""
    worktree = Path(policy["worktree"]).expanduser()
    if not (worktree / ".git").exists():
        worktree.parent.mkdir(parents=True, exist_ok=True)
        log(f"cloning {policy['repo_url']} into {worktree}")
        clone = subprocess.run(["git", "clone", policy["repo_url"], str(worktree)],
                               capture_output=True, text=True)
        if clone.returncode != 0:
            raise RunnerError(
                f"could not clone {policy['repo_url']}: "
                f"{clone.stderr.strip() or clone.stdout.strip()}\n"
                f"  (a name that will not resolve and a key that will not authenticate both "
                f"look like this from here; the line above is git's own reason)")
    git(worktree, "fetch", "origin", "--prune")
    # -f, because this is a disposable mirror of the request branch and nothing in
    # its working tree is worth keeping. Without it a single uncommitted edit makes
    # the checkout abort - "Your local changes to the following files would be
    # overwritten" - and the unit then retries every tick, forever, without ever
    # recovering. The usual culprit is runs/next.md being edited in this clone
    # instead of committed to main. Force the switch; the reset below discards
    # whatever was there.
    git(worktree, "checkout", "-f", "-B", policy["request_branch"],
        f"origin/{policy['request_branch']}")
    git(worktree, "reset", "--hard", f"origin/{policy['request_branch']}")
    return worktree


def validate(request: dict, policy: dict, source: Path) -> tuple[dict, list[str], int, list[str], bool]:
    if not isinstance(request, dict):
        raise Refused("the request is not an object")
    # ``manual`` means "a human has to be at the screen for this one": a portal dialog
    # to click, a window to pick. Such a request must NOT be consumed by the unattended
    # ticker - if it were, it would run with no display, fail instantly, and mark the id
    # done so the human run could never happen. The ticker skips these; run_manually.sh
    # passes --include-manual and runs them. Anything truthy other than a bool is a
    # refusal rather than a guess, because "manual": "yes" silently read as False would
    # reintroduce exactly the bug this prevents.
    manual = request.get("manual", False)
    if not isinstance(manual, bool):
        raise Refused(f"manual must be true or false, not {manual!r}")
    entry_name = request.get(ENTRY_NAME)
    if not isinstance(entry_name, str) or entry_name not in policy["entries"]:
        raise Refused(f"entry {entry_name!r} is not in the policy "
                      f"(it names {sorted(policy['entries'])})")
    args = request.get("args", [])
    if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
        raise Refused("args must be a list of strings")
    for arg in args:
        if len(arg) > MAX_ARG or "\x00" in arg or "\n" in arg:
            raise Refused(f"argument is too long or carries a newline: {arg[:60]!r}")
    timeout = int(request.get("timeout_s", policy["default_timeout_s"]))
    if timeout <= 0 or timeout > policy["max_timeout_s"]:
        raise Refused(f"timeout {timeout}s is outside 1..{policy['max_timeout_s']}")
    artifacts = request.get("artifacts", [])
    if not isinstance(artifacts, list) or not all(isinstance(a, str) for a in artifacts):
        raise Refused("artifacts must be a list of strings")
    for artifact in artifacts:
        if artifact.startswith("/") or ".." in Path(artifact).parts:
            raise Refused(f"artifact {artifact!r} is not a relative path inside the repo")
    note = request.get("note", "")
    if not isinstance(note, str):
        raise Refused("note must be a string")
    return policy["entries"][entry_name], args, timeout, artifacts, manual


def wrap_for_container(entry: dict, policy: dict, argv: list[str], worktree: Path,
                       run_dir: Path) -> list[str]:
    """Put the command in the sandbox the entry asks for, or run it where we are."""
    if not entry.get("container", policy.get("container", False)):
        return argv
    image = entry.get("image", policy.get("image"))
    if not image:
        raise Refused("the entry asks for a container but the policy names no image")
    mounts = entry.get("mounts", policy.get("mounts", []))
    # No network by default: the sandbox is the bound, and a run that needs the network
    # (a build that fetches its own dependencies) says so in the policy, per entry.
    network = entry.get("network", policy.get("network", "none"))
    command = ["podman", "run", "--rm", f"--network={network}",
               "--device", entry.get("device", policy.get("device", "nvidia.com/gpu=all")),
               "--ipc=host",
               "-v", f"{worktree}:/work:ro", "-v", f"{run_dir}:/out:rw",
               "-w", "/work"]
    for mount in mounts:
        command += ["-v", str(mount)]
    return command + [image, *argv]


def gpu_probe(worktree: Path, timeout: int = 30, busy_util: float | None = None) -> dict | None:
    """One reading from tools/gpu_status.py, or None when the probe cannot answer at all.

    `busy_util` is the policy's bar, passed through so the machine's tolerance is set in the
    machine's file rather than in this repository.
    """
    script = worktree / "tools" / "gpu_status.py"
    if not script.exists():
        return None
    command = [sys.executable, str(script), "--json"]
    if busy_util is not None:
        command += ["--busy-util", str(busy_util)]
    try:
        done = subprocess.run(command, cwd=str(worktree),
                              capture_output=True, text=True, timeout=timeout)
        return json.loads(done.stdout or "{}")
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None


def describe_gpu(reading: dict | None) -> str:
    """Verdict, reasons, and the utilisation the verdict was reached at.

    The utilisation belongs in every report line, not only in the busy one: passing a 25% bar at
    24% and passing it at 3% are different numbers, and a result that says only "WARN" hides which
    one it was. The bar itself is carried too, so a result stays readable after the bar moves.
    """
    if reading is None:
        return "UNKNOWN (the probe could not answer)"
    reasons = "; ".join(reading.get("reasons") or []) or "nothing else is using the card"
    util = (reading.get("gpu") or {}).get("util_percent")
    bar = reading.get("busy_util")
    if util is None:
        where = ""
    elif bar is None:
        where = f" [util {util:.0f}%]"
    else:
        where = f" [util {util:.0f}% of the {bar:.0f}% bar]"
    return f"{reading.get('verdict', 'UNKNOWN')}{where} ({reasons})"


def wait_for_idle(worktree: Path, entry: dict, policy: dict) -> tuple[dict | None, float]:
    """Hold until the card is not contending, then give up and run anyway.

    A pristine box is not achievable - a compositor and a browser always hold some VRAM and a
    game may sit resident - so the bar is "not BUSY". BUSY means another process is taking
    compute time now; WARN means something is merely resident; either is good enough to measure
    on. The wait is capped: past the deadline the run proceeds and the result records what the
    card looked like, because a queue that never drains is worse than a marked number.
    """
    limit = float(entry.get("idle_wait_s", policy.get("idle_wait_s", 300)))
    poll = float(entry.get("idle_poll_s", policy.get("idle_poll_s", 15)))
    # The bar is the machine's, not this file's: a browser held open as a live source is a cost
    # the policy owner has decided not to count as contention.
    bar = policy.get("busy_util")
    deadline = time.monotonic() + limit
    waited = 0.0
    reading = gpu_probe(worktree, busy_util=bar)
    while (reading or {}).get("verdict") == "BUSY":
        left = deadline - time.monotonic()
        if left <= 0:
            log(f"gpu still busy after {limit:.0f}s of waiting - running anyway and recording it")
            return reading, waited
        log(f"gpu busy: {describe_gpu(reading)} - holding up to {left:.0f}s more")
        time.sleep(min(poll, left))
        waited += min(poll, left)
        reading = gpu_probe(worktree, busy_util=bar)
    if waited:
        log(f"gpu clear after {waited:.0f}s: {describe_gpu(reading)}")
    return reading, waited


def run_request(request: dict, policy: dict, worktree: Path, run_dir: Path,
                dry_run: bool = False) -> int:
    entry, args, timeout, artifacts, _manual = validate(request, policy, run_dir)
    argv = list(entry["argv"]) + args
    if entry.get("cwd"):
        os.chdir(worktree / entry["cwd"]) if not dry_run else None
    command = wrap_for_container(entry, policy, argv, worktree, run_dir)

    (run_dir / "command.txt").write_text(" ".join(command) + "\n")
    log(f"running: {' '.join(command)}")
    if dry_run:
        return 0

    # A measurement is only worth its number if the card was not contending when it started, and
    # on this box "not contending" is the best that is available.
    gpu_before, idle_waited = (None, 0.0)
    if entry.get("require_idle", policy.get("require_idle", False)):
        gpu_before, idle_waited = wait_for_idle(worktree, entry, policy)

    env = dict(os.environ)
    # A policy entry may carry environment of its own: which worker binary to run is a
    # property of the machine, and the policy is where machine properties belong.
    env.update({str(key): str(value) for key, value in (entry.get("env") or {}).items()})
    # HOME outside the run directory. Inside it, everything a program caches under $HOME -
    # Wine prefixes, mesa shader caches, GLCache - is published as part of the result: the
    # first real run committed 179,000 characters of file listing for it.
    env["HOME"] = str(state_dir(policy, "home") / run_dir.name)
    Path(env["HOME"]).mkdir(parents=True, exist_ok=True)
    env.pop("GIT_ASKPASS", None)          # a run does not need the runner's push credential
    started = time.monotonic()
    try:
        finished = subprocess.run(command, cwd=str(worktree), env=env, timeout=timeout,
                                  capture_output=True, text=True)
        code, out, err = finished.returncode, finished.stdout, finished.stderr
    except subprocess.TimeoutExpired as expired:
        code = 124
        out = (expired.stdout or b"").decode("utf-8", "replace") if isinstance(expired.stdout, bytes) else (expired.stdout or "")
        err = ((expired.stderr or b"").decode("utf-8", "replace") if isinstance(expired.stderr, bytes) else (expired.stderr or "")) + \
              f"\n[runner] killed after {timeout}s\n"
    elapsed = time.monotonic() - started

    (run_dir / "stdout.log").write_text(out or "")
    (run_dir / "stderr.log").write_text(err or "")
    for artifact in artifacts:
        source = worktree / artifact
        if source.exists():
            shutil.copy2(source, run_dir / Path(artifact).name)
        else:
            log(f"artifact {artifact} was not produced")
    gpu_after = (gpu_probe(worktree, busy_util=policy.get("busy_util"))
                 if (entry.get("require_idle", policy.get("require_idle", False))) else None)
    # The policy this run happened under, verbatim and redacted. It is the one input a request
    # cannot carry, and until now the deployed file was invisible from the repository - an entry
    # setting the wrong env name could only be found by spending runs on it. Every result now
    # carries the file, so a change to it is visible as a diff in the artefact.
    source = policy.get("_source") or {}
    if source.get("text"):
        (run_dir / "policy.toml").write_text(redact_policy(source["text"]))
    (run_dir / "result.json").write_text(json.dumps(
        {"exit_code": code, "seconds": round(elapsed, 3), "argv": argv,
         "artifacts": artifacts, "runner": fingerprint(Path(__file__)),
         "entry_env": sorted((entry.get("env") or {}).keys()),
         "policy": {"path": source.get("path"), "sha256": source.get("sha256")},
         "gpu_before": describe_gpu(gpu_before) if gpu_before is not None or idle_waited else None,
         "gpu_after": describe_gpu(gpu_after) if gpu_after is not None else None,
         "idle_waited_s": round(idle_waited, 1)}, indent=2) + "\n")
    # The report names the runner that made it, for the same reason the port's build carries a
    # stamp: a run that failed because the installed executor was old should say so in the
    # artefact, not in a journal nobody kept.
    (run_dir / "report.md").write_text(
        f"# run {run_dir.name}\n\n"
        f"runner `{fingerprint(Path(__file__))}` · entry `{entry['name']}` "
        f"· env from policy: {', '.join(sorted((entry.get('env') or {}).keys())) or 'none'}\n\n"
        f"policy `{(source.get('sha256') or 'unknown')[:12]}` at {source.get('path') or '?'}"
        f" · the file itself is beside this report as policy.toml\n\n"
        f"`{' '.join(argv)}`\n\n"
        f"exit **{code}** after {elapsed:.1f}s\n\n"
        + (f"gpu before: {describe_gpu(gpu_before)}"
           + (f" after waiting {idle_waited:.0f}s" if idle_waited else "")
           + f"; after: {describe_gpu(gpu_after)}\n\n"
           if entry.get("require_idle", policy.get("require_idle", False)) else "")
        + f"```\n{(out or '')[-4000:]}\n```\n\n"
        f"stderr:\n\n```\n{(err or '')[-4000:]}\n```\n")
    return code


def publish(worktree: Path, policy: dict, run_dir: Path, exit_code: int,
            dry_run: bool = False) -> None:
    """Commit the result on top of the results branch and push it.

    The commit is built with plumbing rather than `git commit`, and that is not pedantry:

      * its FIRST parent is the previous results tip, so every pass fast-forwards. Committing
        on the checkout instead would build each result on a fresh request branch, and the
        second push would be rejected as non-fast-forward - only the first run would ever
        publish.
      * its second parent is the request branch, so the result stays diffable against the
        code it ran on without carrying a copy of that code as its history.
      * the working tree is left on the request branch, which is what the entries ran against.

    The tree is the request branch's tree plus runs/, so a result is still readable next to
    the exact code that produced it.
    """
    if dry_run:
        log(f"would publish {run_dir} to {policy['results_branch']}")
        return
    results, request = policy["results_branch"], policy["request_branch"]
    restore_local_results(policy, worktree)
    revision = git(worktree, "rev-parse", f"origin/{request}").stdout.strip()
    (run_dir / "revision.txt").write_text(revision + "\n")

    # The tree is the request branch's code - what the run actually used - with everything the
    # results branch has accumulated under runs/ laid over it. Staging runs/ from the checkout
    # alone would drop the previous runs' results: the checkout is reset to the request branch
    # every pass, so it remembers nothing.
    git(worktree, "read-tree", f"origin/{request}")
    parents = []
    if git(worktree, "rev-parse", "--verify", f"origin/{results}", check=False).returncode == 0:
        parents.append(f"origin/{results}")
        git(worktree, "checkout", f"origin/{results}", "--", "runs")
    parents.append(f"origin/{request}")

    # A request that has run does not belong in the snapshot: the queue is the request
    # branch's business, and the results branch should show what happened, not what was asked.
    for stale in (worktree / "runs" / "queue").glob("*.json"):
        if (worktree / "runs" / "done" / stale.stem).exists():
            stale.unlink()

    git(worktree, "add", "-A", "runs")
    tree = git(worktree, "write-tree").stdout.strip()

    # An identity of its own: the runner has none, and a commit that fails for want of a name
    # would lose the run's only trace.
    message = f"run {run_dir.name}: exit {exit_code} on {revision[:12]}"
    made = git(worktree, "-c", "user.name=neuralscreen-runner",
               "-c", "user.email=runner@localhost", "commit-tree", tree,
               *[arg for parent in parents for arg in ("-p", parent)], "-m", message)
    commit = made.stdout.strip()
    push = git(worktree, "push", "origin", f"{commit}:refs/heads/{results}", check=False)
    if push.returncode != 0:
        log(f"push failed: {push.stderr.strip()}")
        raise SystemExit(2)
    log(f"published {run_dir.name} to {results} (on {revision[:12]})")


def state_dir(policy: dict, kind: str) -> Path:
    """Where runs are remembered on this machine, beside the clone but never in it.

    The clone is reset every pass, so it can hold no memory. The results branch can, but only
    if the push succeeded - and when it does not, a ledger made of remote state says "never
    ran" about a run that just took four minutes of GPU. So there are two ledgers, and the
    local one is written before the run rather than after it.
    """
    root = Path(policy["worktree"]).expanduser().parent / kind
    root.mkdir(parents=True, exist_ok=True)
    return root


def publish_policy(policy: dict, worktree: Path, dry_run: bool = False) -> None:
    """Publish the policy whenever it changes, whether or not anything ran.

    A run's copy answers "what did this run under", but only if a run happens - and when the queue
    is empty nothing publishes, so from outside "the file was never installed" and "it was installed
    and nothing has run since" are the same observation. That is not cosmetic: the tick reads the
    published copy to decide what it may queue, so a policy edit nobody can see is an edit the tick
    will not act on, and the queue stays empty because the tick is waiting for the file to change.
    Publishing on the hash breaks that circle - a change is visible within one pass, with no run.
    """
    source = policy.get("_source") or {}
    digest = source.get("sha256")
    if not digest:
        return
    marker = state_dir(policy, "policy-published") / "sha"
    if marker.exists() and marker.read_text().strip() == digest:
        return
    if dry_run:
        log(f"would publish policy {digest[:12]}")
        return
    results, request = policy["results_branch"], policy["request_branch"]
    restore_local_results(policy, worktree)
    git(worktree, "read-tree", f"origin/{request}")
    parents = []
    if git(worktree, "rev-parse", "--verify", f"origin/{results}", check=False).returncode == 0:
        parents.append(f"origin/{results}")
        git(worktree, "checkout", f"origin/{results}", "--", "runs")
    parents.append(f"origin/{request}")
    target = worktree / "runs" / "policy.toml"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(redact_policy(source.get("text", "")))
    git(worktree, "add", "-f", "runs/policy.toml")
    tree = git(worktree, "write-tree").stdout.strip()
    made = git(worktree, "-c", "user.name=neuralscreen-runner",
               "-c", "user.email=runner@localhost", "commit-tree", tree,
               *[arg for parent in parents for arg in ("-p", parent)],
               "-m", POLICY_COMMIT_SUBJECT.format(digest=digest[:12]))
    commit = made.stdout.strip()
    push = git(worktree, "push", "origin", f"{commit}:refs/heads/{results}", check=False)
    if push.returncode != 0:
        # Not fatal: the next pass tries again, and the marker is only written on success.
        log(f"policy push failed: {push.stderr.strip()}")
        return
    marker.write_text(digest + "\n")
    log(f"published policy {digest[:12]} to {results}")


def restore_local_results(policy: dict, worktree: Path) -> list[str]:
    """Put runs that never reached the branch back into the tree, so a refused push is not a
    lost run: the next pass publishes them along with its own."""
    local = Path(policy["worktree"]).expanduser().parent / "done"
    if not local.exists():
        return []
    restored = []
    for entry in sorted(local.iterdir()):
        target = worktree / "runs" / "done" / entry.name
        if entry.is_dir() and not target.exists():
            shutil.copytree(entry, target)
            restored.append(entry.name)
    if restored:
        log(f"publishing {len(restored)} run(s) that a previous push left behind: "
            f"{', '.join(restored)}")
    return restored


def done_ids(worktree: Path, policy: dict) -> set[str]:
    """The ledger: which ids the results branch already holds.

    Not the working tree, and not the local history: this checkout is reset to the request
    branch every pass, so anything it remembers from a previous run is gone. The results
    branch is the only place a run's outcome survives, which makes it the only place
    to ask "has this already happened?".
    """
    listing = git(worktree, "ls-tree", "-d", "--name-only",
                  f"origin/{policy['results_branch']}", "runs/done/", check=False)
    if listing.returncode != 0:
        return set()
    return {line.rsplit("/", 1)[-1] for line in listing.stdout.split() if line.strip()}


def publish_pending(policy: dict, worktree: Path, already: set[str], dry_run: bool = False) -> None:
    """Publish results that never reached the branch, whether or not anything is queued.

    A push can be refused - a read-only key, a remote that was briefly unavailable - and the
    run it belonged to is then sitting in the state directory, done but unpublished. Waiting
    for a new request to carry it out would mean a paused queue silently loses it, and the
    rescue would be timed by luck.
    """
    local = state_dir(policy, "done")
    if not local.exists():
        return
    pending = [d for d in sorted(local.iterdir()) if d.is_dir() and d.name not in already]
    if not pending:
        return
    log(f"{len(pending)} result(s) never reached the branch: "
        f"{', '.join(d.name for d in pending)}")
    restore_local_results(policy, worktree)
    exit_code = 0
    try:
        exit_code = int(json.loads((pending[-1] / "result.json").read_text()).get("exit_code", 0))
    except (OSError, ValueError):
        pass
    publish(worktree, policy, pending[-1], exit_code, dry_run=dry_run)


def process(policy: dict, worktree: Path, dry_run: bool = False,
            include_manual: bool = False) -> int:
    # Before the queue and unconditionally: a policy change is news even when there is nothing to
    # run, and the tick decides what it may queue from the published copy.
    publish_policy(policy, worktree, dry_run=dry_run)
    already = done_ids(worktree, policy)
    queue = sorted((worktree / "runs" / "queue").glob("*.json"))
    if not queue:
        log("nothing queued")
    attempted = state_dir(policy, "attempted")
    for request_path in queue:
        run_id = request_path.stem
        run_dir = worktree / "runs" / "done" / run_id
        # The order is the message. "on results" means finished and published, which is the
        # end of the story; "attempted here" means it ran and may not have got out, which is
        # publish_pending's job rather than a reason to run it again.
        if run_id in already:
            log(f"{run_id}: done and published, skipping")
            (attempted / run_id).unlink(missing_ok=True)   # the local marker has no further use
            continue
        if (attempted / run_id).exists():
            # Written before the run, not after: a pass that dies half way through must not
            # decide on the next pass that nothing happened. But the proof that it ran - the copy
            # into state/done - lands after it, so a marker with no copy and no result is a run that
            # left nothing at all, and the old message claimed it was being published when there was
            # nothing to publish. It sat in limbo for three days on 2026-12-04 that way: every pass
            # logged "publishing it, not running it again" and published nothing, because it was
            # never run to completion and never retried either. Cleared here, so it runs.
            if not (state_dir(policy, "done") / run_id).exists():
                log(f"{run_id}: attempted but left no result - running it again")
                (attempted / run_id).unlink(missing_ok=True)
                # The run directory was created before the run, so it is not evidence of one.
                if run_dir.exists():
                    shutil.rmtree(run_dir, ignore_errors=True)
            else:
                log(f"{run_id}: ran here and is not on {policy['results_branch']} yet "
                    f"- publishing it, not running it again")
                continue
        if run_dir.exists():
            log(f"{run_id}: already done, skipping")
            continue
        # A manual request needs a human at the screen. Leave it in the queue, untouched:
        # no attempted marker, no run directory, no unlinking. If this pass consumed it,
        # it would run with no display, fail, and mark the id done - and the human run it
        # was queued for could then never happen. Only run_manually.sh (--include-manual)
        # takes these.
        if not include_manual:
            try:
                # ``is True``, not truthiness: "manual": "yes" must fall through to
                # validate() and be refused visibly, not be parked in the queue forever
                # where nobody ever sees why it never ran.
                wants_human = json.loads(request_path.read_text()).get("manual") is True
            except Exception:                     # noqa: BLE001 - a broken file is the run's problem
                wants_human = False
            if wants_human:
                log(f"{run_id}: manual request - waiting for a human run (run_manually.sh)")
                continue
        run_dir.mkdir(parents=True)
        (attempted / run_id).write_text("")
        try:
            request = json.loads(request_path.read_text())
            shutil.copy2(request_path, run_dir / "request.json")
            request_path.unlink()
            exit_code = run_request(request, policy, worktree, run_dir, dry_run=dry_run)
        except Refused as refusal:
            exit_code = 126
            log(f"{run_id}: refused: {refusal}")
            (run_dir / "report.md").write_text(
                f"# run {run_id}\n\n**Refused.** {refusal}\n\n"
                f"Nothing was executed. The entry points this runner knows:\n\n" +
                "".join(f"* `{name}`: `{' '.join(entry['argv'])}`\n"
                        for name, entry in sorted(policy["entries"].items())))
            (run_dir / "result.json").write_text(json.dumps(
                {"exit_code": exit_code, "refused": str(refusal)}, indent=2) + "\n")
        except Exception as error:                     # noqa: BLE001 - recorded, not eaten
            exit_code = 125
            log(f"{run_id}: the runner itself failed: {error!r}")
            (run_dir / "report.md").write_text(f"# run {run_id}\n\n**The runner failed.** "
                                               f"`{error!r}`\n")
        # A copy outside the clone, so the result survives the reset that follows it - and so
        # a push that was refused can be retried by the next pass instead of the run being
        # repeated.
        local = state_dir(policy, "done") / run_id
        if not local.exists():
            shutil.copytree(run_dir, local)
        # Whatever ran may have written a home/ into the result before this was fixed; it is
        # never part of what a result means.
        stale_home = run_dir / "home"
        if stale_home.exists():
            shutil.rmtree(stale_home)
        publish(worktree, policy, run_dir, exit_code, dry_run=dry_run)
        already.add(run_id)

    # Unconditionally, and after the loop rather than before it: a queue whose only entries
    # were already attempted would otherwise return here and leave a finished run unpublished
    # until an unrelated request happened to arrive.
    publish_pending(policy, worktree, already, dry_run=dry_run)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--policy", default="/etc/neuralscreen-runner/policy.toml",
                        help="the policy, outside the repository and root-owned")
    parser.add_argument("--once", action="store_true", help="one pass, then exit (default)")
    parser.add_argument("--dry-run", action="store_true",
                       help="validate and print, run nothing, push nothing")
    parser.add_argument("--request", help="only this request file (for testing)")
    parser.add_argument("--include-manual", action="store_true",
                        help="also run requests marked \"manual\": true. The timer does NOT "
                             "pass this: a manual request needs a human at the screen for "
                             "the portal dialog or window choice, so the unattended ticker "
                             "leaves it in the queue. run_manually.sh passes it.")
    args = parser.parse_args(argv)

    policy_path = Path(args.policy)
    if not policy_path.exists():
        raise SystemExit(f"no policy at {policy_path}: install "
                         f"tools/runner_policy.example.toml as root first")
    policy = load_policy(policy_path)
    log(f"runner {fingerprint(Path(__file__))} · policy {fingerprint(policy_path)} "
        f"· entry points: {', '.join(sorted(policy['entries']))}")
    # Which ssh the unit handed us, and whether it is the one the repository ships. A unit
    # that was pulled but never reinstalled looks exactly like a rejected key: ssh reads
    # /etc/ssh/ssh_config, the sandbox will not let it, and the fetch fails saying the
    # repository's access rights are wrong.
    ssh_command = os.environ.get("GIT_SSH_COMMAND", "")
    log(f"ssh: {ssh_command or '(unset: git uses its own default)'}")
    if "/opt/neuralscreen/ssh_config" not in ssh_command:
        log("  ^ this unit is not the one in the repository: pull, reinstall it into "
            "~/.config/systemd/user/, daemon-reload, then start it again. Without -F, ssh "
            "reads /etc/ssh/ssh_config and the sandbox makes it refuse that file.")

    pause = policy.get("pause_file")
    if pause and Path(pause).exists():
        log(f"paused: {pause} exists, nothing runs")
        return 0

    try:
        worktree = prepare_checkout(policy)
    except RunnerError as error:
        log(str(error))
        return 3
    if args.request:
        source = Path(args.request)
        queue = worktree / "runs" / "queue"
        queue.mkdir(parents=True, exist_ok=True)
        target = queue / source.name
        shutil.copy2(source, target)
    return process(policy, worktree, dry_run=args.dry_run,
                   include_manual=args.include_manual)


if __name__ == "__main__":
    sys.exit(main())
