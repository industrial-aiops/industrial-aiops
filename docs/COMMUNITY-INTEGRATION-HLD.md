# Community integration design — refreshed against 0.37.0

Owner: wei <zhouwei008@gmail.com>. The original November execution plan is
historical. Current gaps and completed overlap are in [PR #295 review](community/PR295-REVIEW.md)
and the [worklist](COMMUNITY-WORKLIST.md). Historical 0.34.0 live receipts remain
unchanged. The [28 December installed-wheel live run](community/2026-12-28-pr295-live.md)
now supplies fresh 0.37.0 software-only evidence; broader external gates remain open.

## Architecture and ownership

These are operator-run examples under `demo/`, using the existing core and
connectors. They add no MCP tools, protocol implementation, scheduler or model
dependency. Any agent-facing future integration must use the existing governed
front ends. The examples cannot infer or confirm plant semantics or safety limits.

```mermaid
flowchart LR
  A[Simulated already-read meter points] --> B[governed uns_publish]
  B --> C[Loopback MQTT broker]
  C --> D[eKuiper quality filter and processing-time window]
  D --> E[Loopback MQTT result]
  F[Pinned Tahu encoder subprocess] --> C
  C --> G[Released iaiops MQTT tap and decoder]
```

### eKuiper contract

Use released iaiops 0.37.0 and eKuiper 2.4.2. `uns_publish` accepts the top-level
`quality` field and normalizes it into `tags.quality`; arbitrary input `tags`
are not forwarded. The demo declares quality explicitly, filters good samples,
and uses `omitIfEmpty` to suppress empty-window payloads. Missing observations
are not fabricated as zero. Windows are processing-time windows: an ISO source
timestamp is carried but is not an event-time watermark configuration.

The first acceptance covers simulated values, actual governed egress, a real
MQTT broker, real eKuiper processing and observed result messages. Reconnect,
late/out-of-order event-time behavior, TLS and physical meters remain separate.

### Tahu / Sparkplug contract

Pin Eclipse Tahu to `5736e404889d4b95910613040a99ba79589ffb13`. Generate fixtures
with its original Python API/protobuf in a separate process, then publish those
bytes through the actual broker to the installed iaiops decoder. The separate
process prevents protobuf descriptor-pool collisions and confines the pure-Python
protobuf compatibility setting required by Tahu's older generated descriptors.

This supplies independent encoder interoperability evidence. The harness's
publisher is still ours; it does not validate a complete independent EoN state
machine, a commercial device or the Sparkplug TCK. Do not label it Sparkplug
Compatible. Validate broader datatypes/device state before proposing protocol fixes.

### Margo scope clarification

The sandbox maintainer confirmed on 12 November that workload updates are not
currently specified by Margo and are not implemented in sandbox; only fresh
deployments and removals are supported. The existing successful deploy/remove
trial is therefore complete for those supported operations. An in-place update
is a future capability, not a remaining blocker for that trial.
[Maintainer response](https://github.com/margo/sandbox/issues/490#issuecomment-6815806491).

CTT #20 and #21 are merged; #18/#491 are closed. Remaining CTT Archive coverage
is tracked by #22 and the CLI follow-up by Sandbox #545. Closure is not proof of
full device conformance or corrected state preservation; see the refreshed ledger.

## Submission principles

Initial execution evidence is retained in
[`evidence/community/2026-11-13.md`](evidence/community/2026-11-13.md).
LF Energy listing was submitted as
[lfenergy-landscape#1434](https://github.com/lf-energy/lfenergy-landscape/pull/1434).
The Tahu timestamp fix discovered during this work is independently submitted as
[tahu#472](https://github.com/eclipse-tahu/tahu/pull/472).

- LF Energy entry describes the released energy repository's read-only IEC-104,
  DNP3 and IEC-61850 MMS functions. Landscape listing is distinct from LF Energy
  project hosting, membership or certification.
- Submit demonstrations and findings with exact source versions and software-only
  limits; obtain upstream agreement on contribution scope before a larger adapter.
- Capture public evidence without credentials, real plant data or private governance code.
