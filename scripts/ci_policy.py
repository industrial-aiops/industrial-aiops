"""Conservative PR routing and prose checks; no third-party diff action or network."""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

ROOT_DOCS = {"README.md", "README.zh-CN.md", "CHANGELOG.md", "CONTRIBUTING.md"}
FULL_JOBS = (
    "gate",
    "integration-contracts",
    "dependency-audit",
    "margo-descriptor",
    "immutable-host",
)


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, check=True, timeout=30
    ).stdout


def prose_path(path: str) -> bool:
    parts = PurePosixPath(path).parts
    if not parts or any(p in {"..", "."} for p in parts) or any(ord(c) < 32 for c in path):
        return False
    return path in ROOT_DOCS or (
        parts[0] == "docs" and path.endswith(".md") and len(parts) > 1 and parts[1] != "evidence"
    )


def changes(root: Path, base: str, head: str) -> tuple[str, list[dict]]:
    if not all(re.fullmatch(r"[0-9a-f]{40,64}", value) for value in (base, head)):
        raise ValueError("Missing or invalid comparison SHA")
    ancestor = git(root, "merge-base", base, head).decode().strip()
    raw = git(root, "diff", "--raw", "--no-abbrev", "--no-renames", "-z", ancestor, head, "--")
    fields = raw.decode("utf-8").split("\0")
    if fields[-1] != "" or (len(fields) - 1) % 2:
        raise ValueError("Unexpected diff inventory")
    rows = []
    for meta, path in zip(fields[0:-1:2], fields[1:-1:2], strict=True):
        old_mode, mode, _, _, status = meta.removeprefix(":").split()
        rows.append({"path": path, "status": status, "old_mode": old_mode, "mode": mode})
    return ancestor, rows


def plan(root: Path, event: str, base: str = "", head: str = "") -> dict:
    if event != "pull_request":
        return {"mode": "full", "reason": "non-pr-event", "files": []}
    try:
        ancestor, rows = changes(root, base, head)
    except (ValueError, UnicodeError, subprocess.SubprocessError, OSError):
        return {"mode": "full", "reason": "comparison-unavailable", "files": []}
    docs = bool(rows) and all(
        row["status"] in {"A", "M"}
        and row["mode"] == "100644"
        and row["old_mode"] in {"000000", "100644"}
        and prose_path(row["path"])
        for row in rows
    )
    return {
        "mode": "docs" if docs else "full",
        "reason": "prose-only-pr" if docs else "non-prose-or-ambiguous-change",
        "merge_base": ancestor,
        "head": head,
        "files": rows,
    }


def prose_lines(text: str) -> list[str]:
    """Ignore fenced examples when inspecting new prose links."""
    result, fence = [], ""
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if not fence:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = ""
            result.append("")
        else:
            result.append("" if fence else line)
    return result


def check_document(root: Path, path: str, old: str, new: str) -> list[str]:
    errors = []
    if "\0" in new or re.search(r"^(?:<<<<<<< |>>>>>>> |\|\|\|\|\|\|\| )", new, re.MULTILINE):
        errors.append("NUL byte or unresolved merge marker")
    before, after = prose_lines(old), prose_lines(new)
    added = []
    for tag, _, _, start, end in difflib.SequenceMatcher(
        a=before, b=after, autojunk=False
    ).get_opcodes():
        if tag in {"insert", "replace"}:
            added.extend(after[start:end])
    for line in added:
        targets = re.findall(r"!?\[[^\]\n]*\]\((<[^>\n]+>|[^\s)]+)(?:\s+\"[^\"]*\")?\)", line)
        definition = re.match(r"^ {0,3}\[[^\]]+\]:\s*(<[^>]+>|\S+)", line)
        if definition:
            targets.append(definition[1])
        for target in targets:
            url = urlsplit(target.strip("<>"))
            if url.scheme or url.netloc or not url.path:
                continue
            raw_path = unquote(url.path)
            resolved = (
                root / raw_path.lstrip("/")
                if raw_path.startswith("/")
                else root / Path(path).parent / raw_path
            ).resolve()
            if not resolved.is_relative_to(root.resolve()) or not resolved.exists():
                errors.append(f"Missing/outside-repository local link: {target}")
    return errors


def check_docs(root: Path, selection: dict) -> dict:
    if selection.get("mode") != "docs":
        raise ValueError("Documentation check requires a verified prose-only PR")
    errors = {}
    for row in selection["files"]:
        path = row["path"]
        # Read Git objects, not an arbitrary path/symlink from the working tree.
        new = git(root, "show", f"{selection['head']}:{path}")
        old = (
            b"" if row["status"] == "A" else git(root, "show", f"{selection['merge_base']}:{path}")
        )
        if max(len(old), len(new)) > 2_000_000:
            errors[path] = ["Document exceeds 2 MB prose-check limit"]
            continue
        try:
            problems = check_document(root, path, old.decode("utf-8"), new.decode("utf-8"))
        except (UnicodeError, ValueError):
            problems = ["Invalid UTF-8 or malformed link"]
        if problems:
            errors[path] = problems
    return {"ok": not errors, "documents": len(selection["files"]), "errors": errors}


def gate_ok(mode: str, selection: str, documentation: str) -> bool:
    return selection == "success" and (
        (mode == "docs" and documentation == "success")
        or (mode == "full" and documentation == "skipped")
    )


def result_ok(mode: str, jobs: dict) -> bool:
    if not gate_ok(
        mode,
        jobs.get("changes", {}).get("result", ""),
        jobs.get("documentation", {}).get("result", ""),
    ):
        return False
    for name in FULL_JOBS:
        expected = "success" if mode == "full" or name == "gate" else "skipped"
        if jobs.get(name, {}).get("result") != expected:
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("plan", "docs", "gate", "result"))
    args = parser.parse_args()
    root = Path.cwd()
    if args.command == "gate":
        mode = os.environ.get("CI_MODE", "")
        ok = gate_ok(
            mode,
            os.environ.get("CI_SELECTION_RESULT", ""),
            os.environ.get("CI_DOCUMENTATION_RESULT", ""),
        )
        print(json.dumps({"mode": mode, "scope_ready": ok}))
        raise SystemExit(0 if ok else 1)
    if args.command == "result":
        jobs = json.loads(os.environ["CI_NEEDS"])
        mode = jobs.get("changes", {}).get("outputs", {}).get("mode", "")
        print(json.dumps({"mode": mode, "jobs": {k: v.get("result") for k, v in jobs.items()}}))
        raise SystemExit(0 if result_ok(mode, jobs) else 1)
    selection = plan(
        root,
        os.environ.get("CI_EVENT", ""),
        os.environ.get("PR_BASE_SHA", ""),
        os.environ.get("PR_HEAD_SHA", ""),
    )
    if args.command == "docs":
        report = check_docs(root, selection)
        print(json.dumps(report, ensure_ascii=True))
        raise SystemExit(0 if report["ok"] else 1)
    print(json.dumps(selection, ensure_ascii=True))
    if output := os.environ.get("GITHUB_OUTPUT"):
        with Path(output).open("a") as stream:
            stream.write(f"mode={selection['mode']}\n")
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with Path(summary).open("a") as stream:
            stream.write(
                f"## CI scope\n\nMode: **{selection['mode']}**. "
                f"Reason: `{selection['reason']}`. Changed paths: {len(selection['files'])}.\n\n"
                "Only prose-only PRs skip protocol/runtime lanes; skipped tests are NOT RUN.\n"
            )


if __name__ == "__main__":
    main()
