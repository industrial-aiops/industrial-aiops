# Fledge actual-service capture — 27 December 2026

## What actually ran

A disposable Ubuntu 22.04 amd64 container built the real Fledge core, notification
service and capture plugin. The core reported 3.2.0 and ran storage, notification
and HTTP south microservices. HTTP south ingested only declared synthetic readings
on container loopback. The notification service loaded the actual installed shared
object and delivered its real callback arguments; this was not an extracted
function or a direct call to `plugin_deliver`.

[Small public receipt set](../evidence/fledge/full-service-2026-12-27/summary.json)
contains original callback bytes, declared expectations/configuration, input
receipts, outcomes, source identities and service-load evidence. Full setup logs,
source archives and synthetic runtime state remain outside Git in the local
`testdata/community-validation-2026-12-27/fledge-live-001` workspace directory.
No physical device, production network or customer record was used.

| Component | Exact identity |
|---|---|
| Ubuntu image | `ubuntu@sha256:0bced47fffa3361afa981854fcabcd4577cd43cebbb808cea2b1f33a3dd7f508` |
| Fledge core | `b6c427bf02dcbfce749c0c2a6a9eb7bdf73fa17a`, source reports 3.2.0 |
| Notification service / built-in Threshold | `e0e84373c5bbd2fab26c9a033c84c45812c1d260` |
| HTTP south | `4986e1779a2b13f81d1dce0c9abb0edb4df11112`, plugin reports 3.1.0 |
| Installed capture library | SHA-256 `ddad41d7ff4a9cdbe3a4a018384582f6ab97f84c21678f366f41a5e9f8f0517c` |
| Installed notification executable | SHA-256 `8fe289a8af296a863514684642fa46f7dbcfad82bdc241455c1e1610af0fb369` |
| Build tools | Python 3.10.12, GCC 11.4.0, CMake 3.22.1, SQLite 3.48.0 |

Source archives came from the exact official GitHub revisions over verified HTTPS.
Their observed hashes are in `source-receipt.json`; no vendor attestation or
release compatibility certification is claimed. Upstream source was not copied
into the MIT product. The operator's local build cache is not a published image.

## Positive cases

Both accepted fixtures declare `notification_type=toggled`, `retrigger_time=0`
and **one delivery worker**, configured before the accepted fresh runs. Expected
numbers were frozen before input. The checker verified the original arrival order;
it did not sort records to turn a failed case into a passing case.

| Case | Declared input | Actual callback result |
|---|---|---|
| Single item | 50 → 87.3 → 50 → 91.7 → 50, two seconds between HTTP requests | triggered 87.3 → cleared 50 → triggered 91.7 → cleared 50; four ordered matches |
| Window Average, two seconds | staged input below; a separate notification/capture path | triggered 91 → cleared 52 → triggered 93 → cleared 54; four ordered matches |

The actual value path is `reason.data.iaiops_lab.value`. The callback also carries
`timestamp_iaiops_lab`; this is reported evidence, not proof of source clock
accuracy. A window callback's value is an aggregate, not its last triggering sample.

For the window case, each initial pair was sent in one HTTP reading-array request.
After six seconds a closing sample was sent, then six seconds were allowed before
the next stage. This matches the pinned implementation's receive-buffer window:
the buffer that crosses the interval is included. It is not an event-time
watermark or a guarantee about production sampling windows.

| Stage | Initial pair | Closing sample | Independently declared mean |
|---|---|---|---|
| Trigger 1 | 84, 96 | 93 | 91 |
| Clear 1 | 40, 60 | 56 | 52 |
| Trigger 2 | 86, 98 | 95 | 93 |
| Clear 2 | 42, 62 | 58 | 54 |

Every mean differs from every source value in its group. The retained window
input receipt includes all original request rows/timestamps and request hashes.
The source code and full local execution script are retained with the local run.

## Failures and limits preserved

- With the default **60-second retrigger time**, the first rapid replay produced
  only one trigger/clear pair. Its two-callback capture and failed four-case review
  are retained. This is configured suppression, not a discovered Fledge defect.
- With the default **two delivery workers**, a separate replay produced four
  callbacks but the first clear arrived before its trigger. The strict checker
  failed. Those original bytes remain in `two-workers.jsonl`; a separate fresh
  one-worker case passed. General source-time/arrival-time correlation remains a
  follow-up, not a new sorting rule silently added to the checker.
- A lab `PUT enabled=false` immediately followed by `DELETE notification` returned
  200, after which the notification process trapped SIGABRT in
  `setupDeliveryExtra` / `updateInstance` / pending-config handling. The trace is
  retained. Root cause and applicability require an independent stock-delivery
  plugin control and a supported core/service version pair. No upstream defect
  claim or runtime fix has been submitted from this finding.
- Parallel `make -j2 install` reported `write jobserver: Bad file descriptor`.
  Serial `make -j1 c_install` completed the remaining install. Isolate this build
  behavior before proposing a separate upstream patch.
- The official archive host's HTTPS endpoint failed TLS negotiation in this run;
  documented S3 package paths returned 404. The source path above succeeded with
  ordinary HTTPS; normal Ubuntu package verification and the pinned SQLite
  checksum remained enabled. No host Docker registry/TLS policy was weakened.

The positive single/window gates are complete for this exact synthetic runtime.
Cleanup/config-delete, old/new version comparison, independent platform and
physical/customer gates remain open. They are not replaced by unit tests or the
successful callback checker.

## Reproduction and maintained kit changes

Use the [capture kit](../../demo/community/fledge-capture/README.md) on a disposable
Linux instance, with an unused capture path and frozen expected cases. The source
build option uses actual upstream headers and `cmake_build/C/lib`; a missing
source/header fails configuration. The real plugin compiled and loaded with the
pinned core. Build and installed-library hashes differ because installation
removes the build RPATH; the installed hash above is used by the live receipts.

The standalone feeder now works on the platform's Python 3.10, emits the HTTP
south `Z` timestamp form, and records source timestamps, request hashes and pacing.
A real loopback receiver regression checks that the receipt matches the bytes
actually sent. No product protocol, MCP tool, device-write rule, package version
or model dependency changed.

Important setup details established by this run:

1. Use the actual catalog name **`Threshold`**, not the lowercase name in some
   older API examples. Select `iaiops_capture` as the delivery channel.
2. Authenticate to the core with its supported login flow. The `Authorization`
   header carries the raw login token; a `Bearer` prefix is rejected. Obtain a
   new lab session after a core restart and never commit token bytes.
3. Create the notification disabled, apply rule/delivery configuration, then
   enable it. For the quick replay, explicitly declare retrigger time zero.
4. Set notification service `deliveryThreads` to one and restart the service
   through its normal lifecycle before asserting arrival order. Verify readiness
   and the actual one-worker startup log. Core restart can reset resources in the
   same OS process; a changed PID is not a valid readiness condition.
5. Freeze/copy raw evidence before changing configuration. Preserve failed cases.
   Do not rapidly disable/delete a notification as though the cleanup finding
   were resolved. Stop/remove only the disposable instance after archiving data.

No new Fledge upstream PR/comment was created. The existing #1748 documentation
thread remains the review entry; verified payload examples can inform a follow-up
once the separate lifecycle finding is localized.

The test container was stopped and removed after evidence export. Dependencies and
compiled sources were retained as the local-only build cache
`local/iaiops-fledge-lab:20261227` (image ID
`00579bbfc1b43d534c8ffb64d178f3d581842315d260cc0f7b0e14d94c012919`).
Its installed data was reset from the pinned source; the lab token file was removed.
Nothing was pushed to a registry. This cache avoids repeating the initial download
and compilation; it is not a distribution artifact or a customer-ready runtime.

Primary references: [pinned core](https://github.com/fledge-iot/fledge/tree/b6c427bf02dcbfce749c0c2a6a9eb7bdf73fa17a),
[pinned notification service](https://github.com/fledge-iot/fledge-service-notification/tree/e0e84373c5bbd2fab26c9a033c84c45812c1d260),
[pinned HTTP south](https://github.com/fledge-iot/fledge-south-http/tree/4986e1779a2b13f81d1dce0c9abb0edb4df11112),
and [official source-build instructions](https://fledge-iot.readthedocs.io/en/latest/building_fledge/building_fledge.html).
