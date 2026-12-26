# SEAPATH collection-failure and freshness development

Development supplied; all new execution/validation is deferred to the weekend.
No runtime defect has been established, so this pack proposes tests/examples rather
than an invented production fix.

## Pinned command-fixture probe

Download `roles/deploy_prometheus_exporters/files/lvm_textfile.py` from
`seapath/ansible` commit `b7bc4567647105e99354eab5543ff43fb3cf30fa` into a private
review directory. The probe checks the exact source hash before importing it.

```bash
python3 scripts/community/seapath_lvm_probe.py \
  --source /path/to/pinned/lvm_textfile.py --out /tmp/seapath-lvm-review.json
```

It runs the actual upstream script with a synthetic `lvm` command at the front of
its temporary PATH. No real LVM command, block device, SEAPATH host or protection
workload is touched. Success, command failure, recovery and timeout cases check
that old numerical figures are removed on a failed collection.

## Native upstream test draft

`docs/community/contributions/seapath-lvm-failure-tests.patch` adds a standard-
library unittest file under the role. It covers failure after a successful file,
missing/timeout/malformed-field results, and atomic-replace failure preserving the
previous file while cleaning the temporary file. It changes no production code.

On the weekend, in a clean pinned upstream checkout:

```bash
git apply /path/to/seapath-lvm-failure-tests.patch
python3 -m unittest discover -s roles/deploy_prometheus_exporters/tests -p test_lvm_textfile.py
```

Patch application and execution have **not** been performed for this draft.
Review contribution/licensing guidance before external submission. The patch's
new upstream test file uses Apache-2.0; this repository's standalone tools are MIT.

## Source-host freshness diagnosis

```bash
python3 scripts/community/seapath_freshness_review.py \
  --metrics /var/lib/prometheus/node_exporter/seapath_lvm.prom \
  --max-age-s 180 --out /tmp/seapath-freshness-review.json
```

Run on the source host: copying a metrics file can change its timestamp and destroy
freshness evidence. `180` is an example operator-selected age budget; choose one
from the actual timer cadence and clock assumptions. The tool writes a new local
receipt only and never contacts SEAPATH or changes LVM/systemd/Prometheus settings.

A recent success is `fresh_observation`; old success is `stale`; a recent explicit
failure is `collection_failed`. Missing/malformed/racing/future-dated input stays
unavailable/unknown. None of these states establishes equipment health.

The timer can stop or the output directory can become unwritable while the last
success file remains. Thus an actual host exercise must separately observe timer
status, output-file mtime and node_exporter scrapes. The collector's reported
success is insufficient by itself. Perform these exercises only on a disposable
lab host, record restoration, and keep protection/control claims out of the report.
