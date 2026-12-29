# Local acceptance follow-up — 29 December 2026

The tested baseline was `7076b58` with package metadata **0.37.0**.
[PR #327](https://github.com/industrial-aiops/industrial-aiops/pull/327) added these checks to
`main` at `56cc8bbb`. Use that commit to reproduce the drivers. The FAT32
probe uses a separate pinned #284 build as described below.
The [manifest](../evidence/local-acceptance-2026-12-29/manifest.json) identifies
the tested sources, release artifacts and driver digests.

| Scope | Executed result | Remaining acceptance |
| --- | --- | --- |
| #281/#284 scan export | A 64 MiB FAT32 image exercised export, repeat validation, overwrite refusal and recovery with an unchanged subject digest | Physical USB, exFAT, SMB and the receiving importer remain open. Both PRs are Drafts. |
| MQTT/Sparkplug transport | Eight Mosquitto tests passed with Paho 2.1.0 on main source using numeric MQTT payloads | Sparkplug frame and lifecycle coverage over TLS, TCK and physical EoN |
| Published factory 0.37.0 | Default UID 10001, read-only root filesystem, 158 tools, 14 named templates and two verified audit rows after recreation | IGEL hardware and API, production PLC and gateway |
| Published image OTLP | Collector 0.147.0 received zero records by default, two exports when enabled and zero under no-egress | WFM, Target and PR4 interoperability |
| Fledge release sources | Core 3.2.0, notification 3.1.0 and asset 3.1.0 completed 12 synthetic cleanup cycles | Official packages, historical combinations, prolonged load and equipment |

All **101 targeted tests passed** with zero skips. The AnyIO pytest plugin
emitted one deprecation warning. Ruff and Bandit Medium+ passed. The private
enterprise repository tracks its own HTTPS and archive verification.

## What changed after review

At `64afe8a` a valid MQTT connection passed a negative test. The session wrapper
translated an assertion raised inside the session into a connection error.
The revised driver evaluates success after the session exits. It requires the
expected TLS verification code or a new matching broker diagnostic for each
refusal. A timeout by itself cannot pass. A live control with valid credentials
now produces an error receipt, including under optimized Python. Both anonymous
broker volumes were removed and an independent run's volume remained available.

The published image now chooses its own user. The runtime probe checks the
root mount flag, the actual template names and a nonempty, intact audit chain.
Every telemetry case uses its own receiver output and waits for clean shutdown.
The default case leaves the exporter setting unset. Each enabled export must
carry all four gauges, the expected audit counts and no extra point attributes.
Each driver reserves its output before taking action. An incomplete check or
failed cleanup marks the run as an error.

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
uv run --no-sync python -m pytest -q -rs tests/test_local_acceptance.py tests/test_community_review_tools.py tests/test_contribution_tracker.py tests/test_mqtt_subscription_ready.py tests/test_sparkplug_historical_cache.py tests/test_sparkplug_parent_death.py tests/test_mcp_stdio_live.py tests/test_margo_telemetry.py
```

The MQTT driver generates temporary CAs and client and server certificates.
It uses an isolated encrypted credential store. It checks the wrong CA, missing
client certificate, wrong password, wrong hostname, expired certificate,
successful read, disconnect invalidation and a fresh read after resubscription.
The reconnect fix is on main and remains unreleased. The other Docker drivers
use the unmodified published image. The Collector runs with the host UID and
writes into a private bind directory. Resources carry a unique label per run.

## Reproduce the held-candidate filesystem probe

Install the exact #284 commit in a separate environment. This keeps the
candidate out of the main checkout. Run the block from the repository root
on macOS with the upstream repository configured as `origin`. If the pinned
commit is unavailable, stop and check the candidate revision.

```sh
(
set -eu
LAB=$(mktemp -d /tmp/iaiops-fat-lab.XXXXXX)
echo "Lab results in $LAB"
git fetch origin refs/pull/284/head
git archive --format=tar --output="$LAB/candidate.tar" 799667f4431204d6c498bc61a246059c9f064531
mkdir "$LAB/candidate"
tar -xf "$LAB/candidate.tar" -C "$LAB/candidate"
uv venv "$LAB/venv"
uv pip install --python "$LAB/venv/bin/python" "$LAB/candidate"
hdiutil create -size 64m -type UDIF -fs 'MS-DOS FAT32' -volname IAIOPS_FAT32 "$LAB/fat32.dmg"
mkdir "$LAB/mount"
hdiutil attach -nobrowse -mountpoint "$LAB/mount" -plist "$LAB/fat32.dmg" > "$LAB/attach.plist"
trap 'hdiutil detach "$LAB/mount"' EXIT
"$LAB/venv/bin/python" scripts/community/scan_filesystem_lab.py --execute --lab-ack --mountpoint "$LAB/mount" --out "$LAB/result.json"
)
```

The driver never formats or mounts a device. It creates and removes its own
directory within the explicitly supplied mount and uses synthetic stored scan
rows only. The shell detaches the owned mount on exit. Confirm detachment
and keep the receipt before removing the disposable image.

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
