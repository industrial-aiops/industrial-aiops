# Real Fledge delivery capture development kit

**Written, not built, loaded or validated.** The earlier extracted C++ probes are
not evidence that this real shared-library plugin works. Use a disposable Linux
Fledge instance, an existing supported development SDK and a synthetic data source.

The implementation follows the notificationDelivery interface from upstream
`C/services/common/include/plugin_api.h` and notification-service `delivery_plugin.h`.
The build uses real installed headers and `common-lib`, not replacement class shells.
The plugin performs no network calls/control/ingest. It captures the raw reason
argument, notification/delivery name and local receipt time; it deliberately omits
custom message text. It accepts only the configured synthetic notification name,
limits captures to 64 records and 256 KiB per reason, and creates a new mode-0600
file with exclusive creation/no final-component symlink following. Intermediate
parent directories must be private, real directories created by the lab operator.

## Build/install on the weekend

Install compatible Fledge development headers/libraries by the supported method;
do not disable TLS/signature checks or change the host's insecure-registry policy.
Record actual core/service/rule versions first. From the iaiops repository root:

```bash
cmake -S demo/community/fledge-capture -B /tmp/iaiops-capture-build \
  -DFLEDGE_INCLUDE=/usr/include/fledge -DFLEDGE_LIB=/usr/lib/fledge
cmake --build /tmp/iaiops-capture-build
```

The normal installed SDK must contain its transitive headers (including rapidjson).
Use your actual dev-package paths when different. Review installation destination,
then `cmake --install /tmp/iaiops-capture-build --prefix /path/to/lab/fledge`.
It installs under `plugins/notificationDelivery/iaiops_capture`. Do not install on a
production instance. The normal notification service must discover/load this plugin;
a direct call to `plugin_deliver` cannot establish that service path.

Create a private capture directory writable only by the service user. Use a new
absolute `path` for every run: the plugin refuses an existing file instead of
appending old receipts. Configure `notification=iaiops-lab`, enable the delivery
plugin, and retain startup/library-load logs plus the installed binary hash.
A partial write or fsync error permanently fails that plugin instance; later
callbacks cannot turn an incomplete run into an apparent success. Preserve the
failed receipt and create a fresh run after diagnosing disk errors.

Changing path/name requires recreation/restart of the lab notification instance;
the development plugin does not implement live reconfiguration.

## Configure and feed a single-item case

Create a notification named `iaiops-lab`, select built-in Threshold, and apply the
values in `threshold-single.json`. Enable clear-transition delivery. Add HTTP south
as the synthetic source with no asset-name prefix. Bind it to loopback or expose
its lab-container port on host loopback only. Its URL/path comes from your actual
HTTP south configuration, not the core management API.

The feeder implements the documented **array of readings** accepted by HTTP south:
`timestamp`, `asset`, and `readings`. It uses 50 → 87.3 → 50 → 91.7 → 50, making two
trigger/clear cycles without assuming above-threshold retriggering is enabled.

```bash
python3 scripts/community/fledge_lab_feed.py \
  --url http://127.0.0.1:8282/YOUR_CONFIGURED_PATH --out /tmp/fledge-feed-plan.json
```

Default is prepare-only. On the weekend add `--execute --lab-ack`, choose an unused
output path, and set `--interval-s` longer than the configured queue/evaluation
period. Literal loopback URLs only; redirects, credentials/query strings and remote
hostnames are refused. HTTP acceptance does not prove rule evaluation or delivery.

Freeze expected callback shape/path **before** replay, based on the declared
service configuration/version. `expected-single.json` is the expected newer
single-item enrichment shape; absence is a finding, not a reason to manufacture a
matching field. Set actual version fields in a copy of `versions.example.json`.

```bash
python3 scripts/community/fledge_capture_review.py \
  --capture /path/to/actual/events.jsonl \
  --expected demo/community/fledge-capture/expected-single.json \
  --versions /path/to/actual-versions.json --out /tmp/fledge-capture-review.json
```

The checker requires four ordered trigger/clear callbacks with the distinct input
values. Plugin bytes are reversibly escaped as Latin-1 code points, then decoded
as UTF-8 for JSON checking. Malformed/incomplete receipts fail review. A caller can
forge a file: retain source/binary hashes, service-load logs, feed receipts and
original capture bytes as independent context; the checker alone is not attestation.

## Window case and cleanup

Repeat in a new notification/capture run with `evaluation_data=Window`,
`window_data=Average` and a declared `time_window`. Supply the declared complete
window, wait for window closure, and calculate its expected aggregate in a
separate expected file using the checker's generic case/value-path format. The
feeder accepts `--values '[85,90,95,50]'` (up to 64 finite numbers) for a declared
window plan; choose the complete series and pacing from that configuration rather
than reusing the default single-item sequence as window evidence. Record
all inputs/boundaries. Never label an aggregate as the original triggering sample.

Disable the lab notification, remove only this lab plugin/configuration and newly
created synthetic asset data using the disposable instance's normal lifecycle.
Do not purge all assets in a shared installation. Preserve receipts before deleting
the disposable container. Full service/plugin, version comparison and window
acceptance remain pending; no upstream runtime fix is claimed.

Sources: https://github.com/fledge-iot/fledge-service-notification ;
https://github.com/fledge-iot/fledge-notify-python35 ;
https://github.com/fledge-iot/fledge-south-http (docs/index.rst)
