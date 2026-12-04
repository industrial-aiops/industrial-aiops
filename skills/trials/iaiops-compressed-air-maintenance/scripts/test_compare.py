"""Exercise the three synthetic scenarios through the skill entry point."""

import json
import sys
from pathlib import Path

import pytest
from compare import main

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def run_sample(sample, extension, monkeypatch, capsys):
    data = ASSETS / f"{sample}.csv" if extension == "csv" else ASSETS / "examples.xlsx"
    args = ["compare.py", "--data", str(data), "--maintenance", str(ASSETS / "maintenance.json")]
    if extension == "xlsx":
        args.extend(["--sheet", sample])
    monkeypatch.setenv("IAIOPS_AGENT_READ_DIRS", str(ASSETS))
    monkeypatch.setattr(sys, "argv", args)
    main()
    return json.loads(capsys.readouterr().out)


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_matched_uses_equal_comparison_weight(extension, monkeypatch, capsys):
    report = run_sample("matched", extension, monkeypatch, capsys)
    # 100 kWh over two hours vs 40 kWh over one hour.
    assert report["status"] == "decrease_observed"
    assert report["retest_pending"] is False
    metric = report["metric"]
    assert (metric["pre_kw"], metric["post_kw"], metric["change_kw"]) == ("50", "40", "-10")
    assert metric["change_percent"] == "-20"
    assert report["coverage"]["pre"]["eligible_hours"] == "2"
    assert report["coverage"]["post"]["eligible_hours"] == "1"
    assert report["pairs"] == [{"pre": "row-3", "post": "row-2", "shared_hours": "1"}]
    sources = report["candidates"][0]["sources"]
    assert sources[0]["sheet"] == ("matched" if extension == "xlsx" else None)
    assert sources[0]["row"] == 3


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_different_operating_condition_refuses_comparison(extension, monkeypatch, capsys):
    report = run_sample("different-condition", extension, monkeypatch, capsys)
    assert report["status"] == "unable_to_compare"
    assert report["retest_pending"] is False
    assert report["metric"] is None
    assert report["pairs"] == []
    assert report["candidates"][1]["reason"] == "different_or_missing_operating_state"


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_missing_post_marks_retest_pending(extension, monkeypatch, capsys):
    report = run_sample("missing-post", extension, monkeypatch, capsys)
    assert report["status"] == "unable_to_compare"
    assert report["retest_pending"] is True
    assert report["metric"] is None
    assert report["coverage"]["post"]["eligible_candidates"] == 0


def test_opposite_duration_mix_cannot_create_a_decrease():
    from fractions import Fraction

    from compare import Candidate, Policy, match_candidates

    policy = Policy.read(json.loads((ASSETS / "maintenance.json").read_text()))
    policy.tolerances = {}
    policy.units_required = False
    candidates = []
    for side, hours in (("pre", (1, 2)), ("post", (2, 1))):
        for duration, mean_kw in zip(hours, (10, 100), strict=True):
            start, end = policy.windows[side]
            candidates.append(
                Candidate(
                    [{"id": f"{side}-{mean_kw}"}],
                    start,
                    end,
                    side,
                    Fraction(duration),
                    Fraction(mean_kw),
                    {},
                    None,
                )
            )
    pairs, _, _ = match_candidates(candidates, policy)
    assert [weight for _, _, weight in pairs] == [1, 1]
    assert sum(left.mean_kw * weight for left, _, weight in pairs) == 110
    assert sum(right.mean_kw * weight for _, right, weight in pairs) == 110


def test_path_guard_refuses_symlink_before_reading(tmp_path, monkeypatch, capsys):
    fixture_dir = tmp_path / "allowed"
    fixture_dir.mkdir()
    link = fixture_dir / "data.csv"
    link.symlink_to(ASSETS / "matched.csv")
    monkeypatch.setenv("IAIOPS_AGENT_READ_DIRS", str(fixture_dir))
    monkeypatch.setattr(
        sys,
        "argv",
        ["compare.py", "--data", str(link), "--maintenance", str(ASSETS / "maintenance.json")],
    )
    with pytest.raises(SystemExit, match="2"):
        main()
    assert "Not opened" in capsys.readouterr().err


@pytest.mark.parametrize("as_formula", [True, False])
def test_xlsx_formula_is_not_a_declared_text_state(as_formula, tmp_path, monkeypatch, capsys):
    from os import pathsep

    from openpyxl import load_workbook

    data = tmp_path / "state.xlsx"
    with (ASSETS / "examples.xlsx").open("rb") as source:
        workbook = load_workbook(source)
    sheet = workbook["matched"]
    for address in ("I2", "I3"):
        cell = sheet[address]
        cell.value = '="synthetic-state"'
        if not as_formula:
            cell.data_type = "s"
    workbook.save(data)
    workbook.close()

    monkeypatch.setenv("IAIOPS_AGENT_READ_DIRS", f"{ASSETS}{pathsep}{tmp_path}")
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "compare.py",
            "--data",
            str(data),
            "--sheet",
            "matched",
            "--maintenance",
            str(ASSETS / "maintenance.json"),
        ],
    )
    if as_formula:
        with pytest.raises(SystemExit, match="2"):
            main()
        error = capsys.readouterr().err
        assert f"{data} / matched / row 2: formula in unit_state" in error
    else:
        main()
        report = json.loads(capsys.readouterr().out)
        assert report["status"] == "decrease_observed"
        assert report["candidates"][0]["conditions"]["unit_state"] == ['="synthetic-state"']
