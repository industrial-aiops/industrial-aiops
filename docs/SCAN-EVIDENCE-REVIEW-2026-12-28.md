# Scan evidence V1 refresh — 29 December 2026

PR #281 remains a Draft and release hold. Its original head was `2d449ab`.
The branch now contains main `2fc8e18` (package metadata 0.37.0), including the
published-era changes and later unreleased fixes. This is not a new release.

## Reconciliation and implementation

- Keep the current main MQTT readiness test. The old branch's repeated-publish
  workaround is superseded and is not restored by this merge.
- Retain current main's lab/PR4/Sparkplug architecture, verification history,
  dependencies, governance and package metadata while preserving HLD §18 and
  the scan exchange implementation. No new protocol, network probe or MCP tool.
- Keep source UUID and field provenance distinct from verified asset identity.
  Export is local/offline, unsigned and explicitly `source.assertion=unverified`.
- Bound actual input reads as well as reported file size. Reject directories and
  non-regular inputs; a POSIX FIFO is refused without waiting for a writer.
  Translate excessive JSON parser nesting into a scan contract error.

The synchronized original passed 208 related cases. Four final loader regressions
fail against the unchanged original loader: stale file-size metadata bypasses the
read bound, directory input leaks a lower-level exception, excessive nesting leaks
a parser exception, and FIFO input waits for a writer (the test child is bounded
by a three-second timeout). The candidate passes all **212** related cases.
The nesting control runs in a separate interpreter so test-framework recursion
settings do not determine the result.

Whole-repository Ruff check/format passes (869 Python files); Bandit Medium+ over
the changed production modules has zero findings. A pytest-plugin deprecation
warning is nonfatal. Full PR CI and installed-package acceptance are separate
from these local source tests and are tracked on the PR.

## Copyable offline checks

From this branch checkout:

```sh
uv sync --locked
uv run --no-sync pytest -q tests/test_scan_evidence_v1.py tests/test_scan_store.py \
  tests/test_discovery_identify.py tests/test_discovery_runner.py \
  tests/test_discovery_report.py tests/test_cli_scan.py
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
```

`scan export` consumes a previously stored scan. Do not generate a real network
scan merely to try the exporter. The shared files under
`tests/data/scan_evidence_v1/` are explicitly self-built fixtures, not observations
from supported physical devices. PR #284 adds offline CLI validation and the
run/export shortcut on top of this branch; it is not included in PR #281 itself.

## Acceptance still pending

- [ ] IA-06: runnable importer in the actual receiving asset platform, with its
  owner's contract review and import/error/conflict receipts.
- [ ] Authorized target-device export with source/version/protocol field review.
  Do not infer physical identity or support from the self-built fixtures.
- [ ] Actual FAT/exFAT/SMB no-hard-link medium, including interruption, retry,
  existing-file and cleanup behavior. Injected unsupported-link tests are unit
  evidence only. The portable fallback reserves an empty filename before replace;
  a crash may leave that reservation. This path is not claimed as crash-atomic
  media acceptance, and readers must validate the complete file before importing.
- [ ] Release decision after these gates; keep both #281 and #284 Draft and do
  not publish the scan-evidence feature as accepted V1.

The exporter/validator does not implement permanent asset IDs, cross-observation
asset merging, organization permissions, scientific semantics or a signed source
identity. Existing scan authorization, pacing and device-write boundaries remain.
