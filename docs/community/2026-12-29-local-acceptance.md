# Local acceptance follow-up — 29 December 2026

Source baseline: main `7076b58`, package metadata **0.37.0**. These are new local
test results, not a package release. Main source, published artifacts and held
scan candidates are identified separately below. Full receipts and digests:
[manifest](../evidence/local-acceptance-2026-12-29/manifest.json).

| Scope | Executed result | Remaining acceptance |
| --- | --- | --- |
| #281/#284 scan export | Actual macOS FAT32 driver over a disposable 64 MiB disk image; export/revalidate, repeat subject digest, refusal to overwrite, explicit overwrite and interrupted-process recovery pass | No physical USB, exFAT, SMB or actual receiving importer; both PRs remain Draft |
| MQTT/Sparkplug transport | Eight actual Mosquitto mTLS/password/reconnect checks pass on current main source, Paho 2.1.0 | Numeric MQTT payload; not the full Sparkplug TLS payload/state/TCK matrix or physical EoN |
| Published factory 0.37.0 | Pinned GHCR image: non-root, read-only rootfs, real audit write, MCP initialization/list/one tool call (158 tools), persistent marker and valid audit chain after container recreation pass | IGEL hardware/API, production PLC and gateway acceptance remain pending |
| Published image OTLP | Actual OTel Collector 0.147.0 on an internal Docker network: default off, enabled health-only export and no-egress suppression pass | Component-level only; no WFM, Target or PR4 interoperability acceptance |
| Fledge released-source combination | Core 3.2.0 + notification 3.1.0 + asset delivery 3.1.0: 12 synthetic enable/disable/delete cycles return an empty notification list | Not packaged DEBs, historical versions, load/soak, equipment or proof that #111 is released |
| Private enterprise E6/E2 | Real local HTTPS, three certificate rejection cases, 503/lost-ACK retry, fresh-process cursor and archive recovery; six new cases and all 592 private regressions pass | Real SIEM, auditor, AD, off-box custody and elapsed six-month retention remain pending |

Public MQTT/cache/MCP/telemetry regressions: **43 passed**, zero skips after
installing the declared telemetry extra. The installed AnyIO pytest plugin emits
one deprecation warning; no product assertion fails. Repository Ruff check and
format pass. Bandit Medium+ reports zero findings for product code and new
drivers. No product implementation, model dependency or package version changes.
Private test implementation and detailed evidence stay in the private repo.

## FAT32 findings and release hold

The actual driver refuses hard links with `EOPNOTSUPP` (errno 45), exercising the
fallback without mocking the filesystem. Successful exports leave no temporary
files. The mount reports owner-only mode `0700`; this does not establish how
permissions survive physical transfer to another host.

A child process is paused immediately before replacement, after the fallback
has reserved its destination, then killed. It leaves **one zero-byte visible
placeholder and one orphan temporary file**. The validator rejects the incomplete
file; ordinary retry refuses the placeholder and explicit overwrite succeeds.
This confirms the existing documented interruption limit. It does **not** prove
crash atomicity, random power-loss safety, or full scan release acceptance.

exFAT image creation returned `Operation not permitted`; an alternative native
image command also failed. No exFAT export ran. No owned SMB share was mounted.
Neither item is reported as passed. Keep IA-06 importer, authorized equipment,
physical media and interruption acceptance gates open for #281/#284.

## Reproduce the Docker component tests

Use a disposable development checkout with Python, uv and Docker. These commands
do not require a PLC, LLM, customer credentials or a remote lab. Downloads are
explicit; all test traffic stays on loopback or an owned internal Docker network.
Use new output filenames for every run.

```sh
uv sync --locked --extra sparkplug --extra modbus --extra telemetry
docker pull eclipse-mosquitto@sha256:75d6662dee52c947dc9dd9c29f1d8d7ffef78ddaf38001caa09755681e8bbc98
docker pull ghcr.io/industrial-aiops/iaiops@sha256:37543749590665e3897be8235a3e4b05dae3559eb66fa4c89203635bd5f81be4
docker pull otel/opentelemetry-collector-contrib@sha256:e7c92c715f28ff142f3bcaccd4fc5603cf4c71276ef09954a38eb4038500a5a5
uv run --no-sync python scripts/community/mqtt_tls_lab.py --execute --lab-ack --out /tmp/iaiops-mqtt-tls-new.json
uv run --no-sync python scripts/community/published_container_lab.py --execute --lab-ack --out /tmp/iaiops-runtime-new.json
uv run --no-sync python scripts/community/published_otlp_lab.py --execute --lab-ack --out /tmp/iaiops-otlp-new.json
uv run --no-sync pytest -q tests/test_mqtt_subscription_ready.py tests/test_sparkplug_historical_cache.py tests/test_sparkplug_parent_death.py tests/test_mcp_stdio_live.py tests/test_margo_telemetry.py
```

The MQTT driver generates disposable CAs and client/server certificates, uses the
actual encrypted credential store, and checks wrong CA, missing client certificate,
wrong password, wrong hostname, expired server certificate, successful read,
disconnection invalidation and SUBACK/fresh-read recovery. It runs **main source**;
the source reconnect fix is not claimed to be in the published 0.37.0 image.
The other two drivers run the unmodified, digest-pinned published image.
The OTLP driver uses a private bind directory and a collector running as the
invoking host UID; it asserts all four metric names, the sole service resource
attribute and absence of datapoint attributes. It does not connect through a WFM.
All owned containers, runtime volumes and internal networks are removed.

## Reproduce the held-candidate filesystem probe

Install commit `799667f4431204d6c498bc61a246059c9f064531` in a separate environment;
the scan implementation is absent from released main. On macOS:

```sh
LAB=$(mktemp -d /tmp/iaiops-fat-lab.XXXXXX)
hdiutil create -size 64m -type UDIF -fs 'MS-DOS FAT32' -volname IAIOPS_FAT32 "$LAB/fat32.dmg"
mkdir "$LAB/mount"
hdiutil attach -nobrowse -mountpoint "$LAB/mount" -plist "$LAB/fat32.dmg" > "$LAB/attach.plist"
git worktree add --detach ../iaiops-scan-fs-candidate 799667f4431204d6c498bc61a246059c9f064531
uv venv "$LAB/venv"
uv pip install --python "$LAB/venv/bin/python" ../iaiops-scan-fs-candidate
"$LAB/venv/bin/python" scripts/community/scan_filesystem_lab.py --execute --lab-ack --mountpoint "$LAB/mount" --out "$LAB/result.json"
hdiutil detach "$LAB/mount"
git worktree remove ../iaiops-scan-fs-candidate
```

The driver never formats or mounts a device. It creates and removes its own
directory within the explicitly supplied mount and uses synthetic stored scan
rows only; it does not discover or scan a network. Detach the owned mount even
if a probe fails. Keep the receipt before removing the disposable image.

## Fledge source provenance and bounded replay

[Released-source receipt](../evidence/local-acceptance-2026-12-29/fledge-release-summary.json)
records exact core, service, plugin and installed binary hashes. The existing
[source lab](2026-12-27-fledge-live.md) is the prerequisite; the cached core
commit `b6c427b` is exactly the upstream v3.2.0 tag. Download notification
`fba6f20` and asset `c9840bf` from their upstream GitHub source archives, then
build each against that core with `-DFLEDGE_SRC=/lab/core` and
`-DFLEDGE_INSTALL=/usr/local/fledge`, followed by `cmake --build` and
`cmake --install`. This avoids a misleading build against missing system headers.

Recreate the owned lab process after installation so old loaded libraries do
not remain in use. A stale configuration category required a unique lab service
name (`iaiops-release-validation`) after restart; no existing operator service
was modified. The final 12 cycles use the same serial synthetic Threshold/asset
enable-disable-delete sequence as the existing cleanup reproducer. The receipt
does not compare original/fixed develop source or close #111's upstream review.

## OPC Foundation #329

The linked comment is an Azure Pipelines bot message from 28 December, not a new
maintainer change request. [Live PR](https://github.com/OPCFoundation/UA-CloudLibrary/pull/329)
was approved by `barnstee` and merged at **2026-12-28 19:30:58 UTC**, commit
`a425a08`. `dotnet-format` and both `build` checks are successful.
[Targeted receipt](../evidence/local-acceptance-2026-12-29/opc-329.json).
No `/azp run`, duplicate PR or outbound comment is needed. Track upstream release
and downstream adoption separately.

## Remaining environment work

Full Margo Linux reference WFM/Target VMs are not provisioned locally. Current
Docker allocation is eight CPUs and about 7.65 GiB RAM; no VM manager was present.
No resource settings, user workloads or remote lab hosts were changed. The OTLP
component test above does not substitute for WFM lifecycle, state preservation,
PR4/multi-vendor or physical deployment acceptance. Keep those in the worklist.

Raw successful and failed setup logs remain in the workspace's local testdata
archive. Setup corrections to the MQTT password-file restart fixture, candidate
child import directory and collector output capture are harness changes, not
claimed product fixes. No generated private key, password file or disk image is
committed. The public receipts preserve the interruption and NOT RUN limits.
