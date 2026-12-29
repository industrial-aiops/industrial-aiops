"""Routing must fail closed across complete PR history and required-check results."""

import json
import os
import runpy
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parents[1]
API = runpy.run_path(str(ROOT / "scripts/ci_policy.py"))


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


def commit(repo, message="fixture"):
    git(repo, "add", ".")
    git(
        repo,
        "-c",
        "user.name=wei",
        "-c",
        "user.email=zhouwei008@gmail.com",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-qm",
        message,
    )
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "core.hooksPath", "/dev/null")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/guide.md").write_text("# Initial guide\n")
    (tmp_path / "README.md").write_text("# Synthetic repository\n")
    commit(tmp_path)
    return tmp_path


@pytest.mark.parametrize(
    "path",
    ["README.md", "README.zh-CN.md", "CHANGELOG.md", "CONTRIBUTING.md", "docs/nested/guide.md"],
)
def test_only_allowlisted_prose_gets_fast_route(repo, path):
    base = git(repo, "rev-parse", "HEAD")
    p = repo / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("# Synthetic prose\n")
    head = commit(repo)
    assert API["plan"](repo, "pull_request", base, head)["mode"] == "docs"


@pytest.mark.parametrize(
    "path",
    [
        "iaiops/core/change.py",
        "tests/fixture.md",
        "skills/new/SKILL.md",
        "demo/example/README.md",
        "docs/evidence/receipt.md",
        "docs/schema.json",
        "docs/example.yaml",
        ".github/workflows/ci.yml",
        "scripts/ci_policy.py",
        "uv.lock",
        "pyproject.toml",
        "AGENTS.md",
        "new.unknown",
        ".github/dependabot.yml",
    ],
)
def test_code_configuration_evidence_and_unknown_paths_are_full(repo, path):
    base = git(repo, "rev-parse", "HEAD")
    p = repo / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("synthetic change\n")
    head = commit(repo)
    assert API["plan"](repo, "pull_request", base, head)["mode"] == "full"


def test_last_docs_commit_cannot_hide_earlier_code_change(repo):
    base = git(repo, "rev-parse", "HEAD")
    (repo / "code.py").write_text("pass\n")
    commit(repo, "code first")
    (repo / "docs/guide.md").write_text("# Documentation last\n")
    head = commit(repo)
    result = API["plan"](repo, "pull_request", base, head)
    assert result["mode"] == "full"
    assert {r["path"] for r in result["files"]} == {"code.py", "docs/guide.md"}


@pytest.mark.parametrize("mutation", ["deleted", "renamed", "executable", "symlink"])
def test_ambiguous_file_changes_are_full(repo, mutation):
    base = git(repo, "rev-parse", "HEAD")
    path = repo / "docs/guide.md"
    if mutation == "deleted":
        path.unlink()
    elif mutation == "renamed":
        path.rename(repo / "docs/renamed.md")
    elif mutation == "executable":
        path.chmod(0o755)
    else:
        path.unlink()
        path.symlink_to("../README.md")
    head = commit(repo)
    assert API["plan"](repo, "pull_request", base, head)["mode"] == "full"


@pytest.mark.parametrize("event", ["push", "schedule", "workflow_dispatch", "unknown"])
def test_every_non_pr_event_is_full(repo, event):
    assert API["plan"](repo, event)["mode"] == "full"


def test_missing_history_invalid_sha_and_empty_diff_are_full(repo):
    head = git(repo, "rev-parse", "HEAD")
    for base in ["", "--bad-option", "0" * 40, head]:
        assert API["plan"](repo, "pull_request", base, head)["mode"] == "full"


def test_merge_base_excludes_unrelated_changes_on_newer_base(repo):
    ancestor = git(repo, "rev-parse", "HEAD")
    git(repo, "checkout", "-qb", "prose-pr")
    (repo / "docs/guide.md").write_text("# PR prose\n")
    head = commit(repo)
    git(repo, "checkout", "-qb", "moving-base", ancestor)
    (repo / "unrelated.py").write_text("pass\n")
    newer_base = commit(repo)
    result = API["plan"](repo, "pull_request", newer_base, head)
    assert result["mode"] == "docs" and result["merge_base"] == ancestor


def test_docs_check_new_links_without_network_and_leaves_legacy_links(repo):
    path = repo / "docs/guide.md"
    path.write_text("# Guide\n[Legacy](absent-old.md)\n")
    base = commit(repo)
    path.write_text("# Guide\n[Legacy](absent-old.md)\n[Good](../README.md#ignored-anchor)\n")
    head = commit(repo)
    selection = API["plan"](repo, "pull_request", base, head)
    assert API["check_docs"](repo, selection)["ok"]
    path.write_text(path.read_text() + "[Broken](new-missing.md)\n")
    head = commit(repo)
    result = API["check_docs"](repo, API["plan"](repo, "pull_request", base, head))
    assert not result["ok"] and "new-missing.md" in str(result["errors"])


def test_doc_checks_encoding_merge_markers_fences_reference_and_repo_bounds(repo):
    check = API["check_document"]
    assert not check(repo, "docs/guide.md", "", "[remote](https://example.invalid/unfetched)\n")
    assert not check(repo, "docs/guide.md", "", "```md\n[example](absent.md)\n```\n")
    assert not check(repo, "docs/guide.md", "", "~~~\n[example](absent.md)\n~~~\n")
    for text in [
        "[bad](missing.md)",
        "[ref]: missing.md",
        "[outside](../../outside.md)",
        "<<<<<<< unresolved\n",
        "NUL\x00",
    ]:
        assert check(repo, "docs/guide.md", "", text)
    base = git(repo, "rev-parse", "HEAD")
    (repo / "docs/guide.md").write_bytes(b"\xff")
    head = commit(repo)
    assert not API["check_docs"](repo, API["plan"](repo, "pull_request", base, head))["ok"]


@pytest.mark.parametrize(
    "mode,selection,documentation,expected",
    [
        ("docs", "success", "success", True),
        ("full", "success", "skipped", True),
        ("docs", "success", "failure", False),
        ("docs", "success", "skipped", False),
        ("full", "failure", "skipped", False),
        ("full", "cancelled", "skipped", False),
        ("", "success", "success", False),
        ("bogus", "success", "success", False),
    ],
)
def test_required_gate_cannot_succeed_on_failed_or_missing_scope(
    mode, selection, documentation, expected
):
    assert API["gate_ok"](mode, selection, documentation) is expected


@pytest.mark.parametrize("mode", ["docs", "full"])
def test_final_result_requires_all_selected_lanes(mode):
    jobs = {
        "changes": {"result": "success"},
        "documentation": {"result": "success" if mode == "docs" else "skipped"},
    }
    jobs.update(
        {
            name: {"result": "success" if mode == "full" or name == "gate" else "skipped"}
            for name in API["FULL_JOBS"]
        }
    )
    assert API["result_ok"](mode, jobs)
    jobs["gate"] = {"result": "failure"}
    assert not API["result_ok"](mode, jobs)
    jobs["gate"] = {"result": "skipped"}
    assert not API["result_ok"](mode, jobs)
    jobs["gate"] = {"result": "success"}
    jobs["integration-contracts"] = {"result": "failure"}
    assert not API["result_ok"](mode, jobs)


def test_plan_command_outputs_only_fixed_mode_to_github_output(repo):
    base = git(repo, "rev-parse", "HEAD")
    (repo / "README.md").write_text("# Changed\n")
    head = commit(repo)
    output, summary = repo / "outputs", repo / "summary"
    result = subprocess.run(
        [os.sys.executable, str(ROOT / "scripts/ci_policy.py"), "plan"],
        cwd=repo,
        env={
            **os.environ,
            "CI_EVENT": "pull_request",
            "PR_BASE_SHA": base,
            "PR_HEAD_SHA": head,
            "GITHUB_OUTPUT": str(output),
            "GITHUB_STEP_SUMMARY": str(summary),
        },
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(result.stdout)["mode"] == "docs"
    assert output.read_text() == "mode=docs\n"
    assert "NOT RUN" in summary.read_text()


def test_workflow_keeps_required_names_and_does_not_filter_the_entire_workflow():
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    triggers = workflow.get("on", workflow.get(True))
    assert "paths" not in (triggers["pull_request"] or {})
    assert triggers["schedule"] and "workflow_dispatch" in triggers and "push" in triggers
    jobs = workflow["jobs"]
    assert jobs["gate"]["name"] == "gate (py${{ matrix.python-version }})"
    assert jobs["integration-contracts"]["name"] == "integration contracts (linux, py3.12)"
    assert jobs["margo-descriptor"]["name"] == "margo descriptor (schema-valid)"
    assert jobs["gate"]["if"] == "always()"
    assert set(jobs["gate"]["needs"]) == {"changes", "documentation"}
    assert jobs["result"]["if"] == "always()"
    assert set(jobs["result"]["needs"]) == {"changes", "documentation", *API["FULL_JOBS"]}
    assert jobs["changes"]["steps"][0]["with"]["fetch-depth"] == 0
    guard = next(
        i
        for i, step in enumerate(jobs["gate"]["steps"])
        if step.get("run") == "python3 scripts/ci_policy.py gate"
    )
    for step in jobs["gate"]["steps"][guard + 1 :]:
        assert "needs.changes.outputs.mode == 'full'" in step["if"]
    # Root harnesses must not create a root-owned parent before the runner writes base.xml.
    steps = jobs["gate"]["steps"]
    prepare = next(i for i, step in enumerate(steps) if step.get("run") == "mkdir -p test-results")
    first_sudo = next(i for i, step in enumerate(steps) if "sudo -E env" in step.get("run", ""))
    assert prepare < first_sudo
    # Existing live-skip enforcement must remain present in both protocol harnesses.
    scripts = "\n".join(step.get("run", "") for step in jobs["gate"]["steps"])
    harnesses = [
        step["run"] for step in jobs["gate"]["steps"] if "harness.sh" in step.get("run", "")
    ]
    assert len(harnesses) == 2 and all("IAIOPS_REQUIRE_LIVE=1" in run for run in harnesses)
    assert "npm install --prefix tests/mcp_ts_client" in scripts


def test_dependency_batches_exclude_protocol_sdks_and_major_updates():
    config = yaml.safe_load((ROOT / ".github/dependabot.yml").read_text())
    assert config["version"] == 2
    assert {row["package-ecosystem"] for row in config["updates"]} == {
        "uv",
        "github-actions",
        "npm",
    }
    for row in config["updates"]:
        assert row["schedule"]["interval"] == "weekly"
        assert row["open-pull-requests-limit"] <= 3
        for group in row.get("groups", {}).values():
            assert set(group["update-types"]) == {"minor", "patch"}
    uv = next(row for row in config["updates"] if row["package-ecosystem"] == "uv")
    grouped = {name for group in uv["groups"].values() for name in group["patterns"]}
    assert "*" not in grouped and not grouped & {"asyncua", "pymodbus", "mcp", "cryptography"}
