"""The DMABuf probe: it must answer, and must not pretend to when it cannot.

The probe decides whether the worker's per-frame copy can be removed at all, so its two failure modes
matter more than its success path: saying "no" because GStreamer is missing would be a finding about
the box, not about the session, and it has to be distinguishable from a real negotiation refusal.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from minimal.capture_wayland import probe_formats  # noqa: E402


def test_the_flag_exists_and_is_off_by_default():
    from minimal.__main__ import build_parser

    assert build_parser().parse_args([]).probe_formats is False
    assert build_parser().parse_args(["--probe-formats"]).probe_formats is True


def test_a_missing_gstreamer_is_its_own_answer(monkeypatch):
    """Code 2, not 0 and not 1: "this box cannot ask the question" is not "the session said no"."""
    import minimal.capture_wayland as cap

    monkeypatch.setattr(cap, "requirements", lambda: (False, "gst-launch-1.0 is not installed"))
    said = []
    code = probe_formats(log=said.append)
    assert code == 2
    assert any("not available" in line for line in said)


def test_a_failed_portal_is_its_own_answer(monkeypatch):
    """Code 1: the dialog was never answerable, so no negotiation happened either way."""
    import minimal.capture_wayland as cap

    monkeypatch.setattr(cap, "requirements", lambda: (True, ""))
    monkeypatch.setattr(cap.subprocess, "run",
                        lambda *a, **k: type("R", (), {"stdout": "video/x-raw(ANY)"})())
    monkeypatch.setattr(cap, "open_screencast",
                        lambda **k: (_ for _ in ()).throw(cap.PortalError("TimeoutError")))
    said = []
    assert probe_formats(log=said.append) == 1
    assert any("handshake failed" in line for line in said)
