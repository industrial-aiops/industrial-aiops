"""JUnit timing summaries must retain failures/skips and reject invalid timing data."""

import runpy
from pathlib import Path

import pytest

API = runpy.run_path(str(Path(__file__).parents[1] / "scripts/ci_test_report.py"))


def test_report_retains_outcomes_and_all_phases(tmp_path):
    (tmp_path / "base.xml").write_text("""<testsuites><testsuite>
      <testcase classname="core" name="slow" time="2.50"/>
      <testcase classname="core" name="failed" time="0.25"><failure/></testcase>
      <testcase classname="core" name="unavailable" time="0"><skipped/></testcase>
    </testsuite></testsuites>""")
    (tmp_path / "wire.xml").write_text(
        '<testsuite><testcase name="wire" time="1"><error/></testcase></testsuite>'
    )
    result = API["summarize"](tmp_path)
    assert result["tests"] == 4 and result["reports"] == 2
    assert (result["passed"], result["failed"], result["skipped"]) == (1, 2, 1)
    assert result["test_seconds"] == 3.75
    assert result["slowest"][0]["name"] == "core::slow"


@pytest.mark.parametrize(
    "text",
    [
        "<!DOCTYPE a><testsuite/>",
        '<!ENTITY x "value"><testsuite/>',
        '<testsuite><testcase time="nan"/></testsuite>',
        '<testsuite><testcase time="-1"/></testsuite>',
    ],
)
def test_report_rejects_unsupported_xml_and_invalid_duration(tmp_path, text):
    (tmp_path / "bad.xml").write_text(text)
    with pytest.raises(ValueError):
        API["summarize"](tmp_path)


def test_report_refuses_missing_data(tmp_path):
    with pytest.raises(ValueError, match="No JUnit"):
        API["summarize"](tmp_path)


def test_report_rejects_alternative_encoding_of_entity_declarations(tmp_path):
    (tmp_path / "utf16.xml").write_bytes("<!DOCTYPE a><testsuite/>".encode("utf-16"))
    with pytest.raises((ValueError, UnicodeError)):
        API["summarize"](tmp_path)
