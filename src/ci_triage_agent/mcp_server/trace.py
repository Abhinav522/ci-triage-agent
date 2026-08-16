"""Cleaning and truncation for GitLab job traces.

Pure functions, no network. The GitLab trace API returns each line prefixed
with a timestamp and a stdout/stderr stream marker, e.g.

    2026-08-03T19:50:25.276904Z 00O Running with gitlab-runner 19.2.0

Neither is useful for diagnosing a build failure, and together they are
roughly a third of the payload.
"""

import re

_PREFIX = re.compile(r"^\d{4}-\d{2}-\d{2}T[\d:.]+Z \d{2}[OE]\+?\s?")


def clean_trace(raw: str) -> str:
    """Strip GitLab's per-line timestamp and stream-marker prefix."""
    return "\n".join(_PREFIX.sub("", line) for line in raw.splitlines())


def tail(text: str, tail_lines: int, max_lines: int = 2000) -> str:
    """Return the last `tail_lines` lines, with an explicit truncation notice.

    The notice matters: without it the model cannot tell a full log from a
    fragment, and will diagnose confidently off partial evidence.
    """
    tail_lines = max(1, min(tail_lines, max_lines))
    lines = text.splitlines()
    total = len(lines)

    if total <= tail_lines:
        return f"[showing all {total} lines]\n" + "\n".join(lines)

    shown = lines[-tail_lines:]
    return (
        f"[showing last {tail_lines} of {total} lines; "
        f"use search_job_log or a larger tail_lines to see more]\n"
        + "\n".join(shown)
    )