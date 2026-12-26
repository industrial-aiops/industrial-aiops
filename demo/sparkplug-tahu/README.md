# Sparkplug decoder interoperability with Eclipse Tahu

Pinned third-party input: Eclipse Tahu `5736e404889d4b95910613040a99ba79589ffb13`.
The fixture encoder imports Tahu's own Python API and protobuf in a separate
process; the consumer uses iaiops' own decoder through a real MQTT subscription.
No Tahu source is vendored or modified. Use the upstream EPL-2.0 source as provided.

This checks independent encoding/decoding, alias resolution, source timestamps,
death, rebirth and staleness. It is **not** a complete independent EoN implementation,
Sparkplug TCK run, commercial device test or Sparkplug Compatible certification.

Run an isolated anonymous broker on loopback port 18883 (test data only), install
`iaiops[sparkplug]==0.37.0`, and extract the pinned Tahu source. Then:

```sh
python verify_live.py --tahu-core /path/to/tahu/python/core --port 18883
```

The encoder uses `PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python` because the pinned
Tahu Python source contains older generated protobuf descriptors. This setting
is confined to the encoder subprocess; the installed iaiops decoder is unchanged.
The script publishes only test NBIRTH/NDATA/NDEATH payloads and never sends NCMD/DCMD.

The pinned broker command/configuration is also provided in
[`../ekuiper/README.md`](../ekuiper/README.md). This decoder test does not depend on
the eKuiper process.

## Current review and reproducible offline coverage

The live runner verifies SHA-256 of all three upstream Python source files against
`source-lock.json` before importing them, checks PUBACK completion and relies on
the installed tap's SUBACK readiness rather than a fixed pre-publish sleep.
Expanded device Int32/Boolean/String/Double, DDATA, DDEATH and parent NDEATH paths
are implemented. They have **not** been rerun against a real broker in this review.

The separately recorded upstream-encoded device/history bytes are replayed by:

```sh
python -m pytest -q tests/test_tahu_interop_fixture.py
```

Run that from the source checkout with its development dependencies. This is six
parameterized/offline cases, not live MQTT, reconnect, EoN or TCK acceptance.
See [the current review](../../docs/community/PR295-REVIEW.md) for remaining gates.
