> Retired 2026-12-28: current upstream already covers this draft. Do not submit. See ../2026-12-28-four-directions.md for unit/service evidence. Historical proposed body follows.

# Upstream draft — not submitted; tests not run

Add focused failure-path tests for the LVM textfile collector: after a successful
run, command errors/timeouts/malformed reports should replace the old numerical
metrics with a failed-collection result. Also exercise atomic-replace failure:
the previous receipt is preserved and temporary output is removed.

This proposes test coverage, not a confirmed runtime bug or storage/control change.
The native unittest patch and a separate source-host freshness example are written.
Patch application, native tests and actual timer/node_exporter checks are pending
the weekend lab window. Add verified receipts before submitting this text upstream.
