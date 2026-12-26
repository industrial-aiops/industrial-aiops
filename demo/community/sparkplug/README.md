# Sparkplug data-validity diagnostic example

Development supplied; new verification and external submission are deferred to the
weekend. Use the installed iaiops environment from the same checkout/version.

```bash
python3 scripts/community/sparkplug_validity_demo.py --out /tmp/sparkplug-validity-review.json
```

The example drives the real protobuf decoder and UnsTap cache/refusal engine.
Only the monotonic clock is controlled; protobuf fixtures are locally constructed.
The declared 10-second expiry is a laboratory policy, not a guessed site default.
It publishes nothing and requires no broker/device endpoint.

| Case | Intended observation |
|---|---|
| BIRTH/current reading | 22 readable |
| Historical value 5 arrives | Current value remains 22 |
| Original expiry is crossed | Read refused; backlog did not refresh freshness |
| New current reading | 24 readable |
| Parent NDEATH | Child reading refused even if cached |
| Node rebirth | Old child cache stays absent |
| Device rebirth removes old Temperature | Removed metric is not current |
| Device rebirth introduces Pressure | New current metric readable as 30 |

The eight-case pre-deferral receipt is historical. The release/engine used by the
weekend rerun must be recorded separately. A refusal establishes observation
unavailability, not equipment failure, downtime or validated site semantics.

Before sharing upstream, compare these cases against a pinned independent Tahu
encoder and an isolated broker/Last-Will lifecycle. Record encoder versions, frame
hashes, clean-session/reconnect behavior and callback arrival times. The local
replay alone is not Sparkplug specification/TCK conformance or physical gateway
interoperability. Do not expand protocol guarantees from an example. The proposal
at `docs/community/contributions/sparkplug-validity-proposal.md` is not posted.
