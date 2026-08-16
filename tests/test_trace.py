"""Tests for trace cleaning and truncation. No network, no token."""

from pathlib import Path

import pytest

from ci_triage_agent.mcp_server.trace import clean_trace, tail

FIXTURES = Path(__file__).parent.parent / "evals" / "fixtures"


def test_clean_strips_timestamp_and_stream_marker():
    raw = "2026-08-03T19:50:25.276904Z 00O Running with gitlab-runner 19.2.0"
    assert clean_trace(raw) == "Running with gitlab-runner 19.2.0"


def test_clean_handles_continuation_marker():
    raw = '2026-08-03T19:50:25.276963Z 00O+Preparing the "docker+machine" executor'
    assert clean_trace(raw) == 'Preparing the "docker+machine" executor'


def test_clean_preserves_leading_whitespace_in_content():
    raw = "2026-08-03T19:50:25.276921Z 00O   on green-9.saas-linux"
    assert clean_trace(raw) == "  on green-9.saas-linux"


@pytest.mark.parametrize(
    "name", ["missing_dependency", "wrong_base_image", "jre_jdk_mismatch"]
)
def test_cleaning_every_fixture_removes_all_prefixes(name):
    raw = (FIXTURES / f"{name}.log").read_text()
    cleaned = clean_trace(raw)
    assert "Z 00O" not in cleaned
    assert "Z 01E" not in cleaned
    assert len(cleaned) < len(raw)


def test_tail_shorter_than_requested_says_so():
    text = "\n".join(f"line {i}" for i in range(10))
    out = tail(text, tail_lines=200)
    assert out.startswith("[showing all 10 lines]")
    assert "line 9" in out


def test_tail_truncates_and_reports_totals():
    text = "\n".join(f"line {i}" for i in range(1000))
    out = tail(text, tail_lines=50)
    assert "[showing last 50 of 1000 lines" in out
    assert "line 999" in out
    assert "line 0\n" not in out


def test_tail_is_capped_regardless_of_request():
    text = "\n".join(f"line {i}" for i in range(5000))
    out = tail(text, tail_lines=99999)
    assert len(out.splitlines()) <= 2001  # 2000 + notice


def test_evidence_line_survives_tail_on_real_fixture():
    """The line a human would point at must be inside the default tail."""
    raw = (FIXTURES / "jre_jdk_mismatch.log").read_text()
    out = tail(clean_trace(raw), tail_lines=200)
    assert "No compiler is provided in this environment" in out