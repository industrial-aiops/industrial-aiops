# Sparkplug / MQTT lifecycle follow-up — 28 December 2026

Released iaiops 0.37.0 reconnects its MQTT transport after a broker restart but
does not recreate the clean-session subscription. It also continues serving the
previous cache while disconnected. This is a collection-readiness defect in
iaiops, not evidence that a publisher or physical device failed.

The candidate keeps asynchronous reconnect handling in the Sparkplug connector.
Disconnect atomically clears values, node/device aliases and liveness state.
Reads stay unavailable until a matching successful SUBACK and a fresh observation;
old alias-only data cannot recover the pre-disconnect schema. Reconnect callbacks
never wait synchronously for a network-thread ACK. Denied, empty, mismatched and
failed subscriptions remain gaps. Initial immediately delivered retained messages
are preserved, while a failed initial subscription never exposes the new tap.

Final full CI [52319586733](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52319586733) passed; source [#323](https://github.com/industrial-aiops/industrial-aiops/pull/323) merged main `3120ca5`. PyPI remains unchanged.

## Independent install controls

Both runs use real Paho 2.2.0 clients, pinned upstream Tahu-encoded payloads and
the same digest-pinned loopback Mosquitto. The harness verifies all three upstream
source hashes. It SIGKILLs only its own publisher child to produce an actual
broker Last Will, then gracefully stops a fresh publisher before restarting only
its own labelled disposable broker. It does not publish NCMD/DCMD or access PLCs.

| Control | Result | Receipt |
|---|---|---|
| Independently installed PyPI 0.37.0 | Five restart/cache/subscription checks fail; Last Will checks pass | [original](../evidence/community/sparkplug-lifecycle-2026-12-28/released-original.json) |
| Separately installed local candidate wheel | All 11 lifecycle checks pass | [candidate](../evidence/community/sparkplug-lifecycle-2026-12-28/candidate-fixed.json) |

The local wheel retains 0.37.0 metadata for testing; it is **unpublished** and is
not the PyPI release. Its receipt records the local wheel URL, imported
site-packages path and SHA-256 of the actual tap/transport/runtime sources. These
hashes were checked against the final candidate files. Both runs report cleanup.
Original observations are retained unchanged, including the failed checks.

121 focused regressions pass across MQTT readiness, UNS cache, Sparkplug
parent-death/history, recorded Tahu frames, egress and model-free architecture.
They include denied/empty/wrong-MID SUBACK, immediate ACK, disconnect during
initial subscription, an in-flight-message invalidation race, initial retained
delivery and callback preservation. Repository Ruff check/format and changed
Python Bandit Medium+ pass. A pytest-plugin deprecation warning remains nonfatal.

## Reproduce

Use an isolated source checkout with development dependencies and Docker running.
Obtain the Tahu revision in `demo/sparkplug-tahu/source-lock.json`. Install either
the released package or a candidate wheel in an independent environment with
the `sparkplug` extra and protobuf available. Run from the checkout:

```sh
/path/to/isolated/python demo/sparkplug-tahu/verify_lifecycle.py \
  --execute --lab-ack --tahu-core /path/to/tahu/python/core \
  --out /tmp/new-lifecycle-result.json
```

The default dedicated loopback port is 18885. The output must not already exist.
Read the result's install provenance before comparing package versions. An
expected original failure exits nonzero; do not turn that into a passing claim.

This closes the bounded actual Last Will and broker-restart gate only. Full EoN
state-machine/sequence coverage, commercial implementations, retained-session
policy, TLS/auth, TCK/Compatible work and physical/customer acceptance remain
unverified. It adds no model dependency, governance bypass or MCP tool.
