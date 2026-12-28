# Four-direction maintenance and community validation — 28 December 2026

Independent dependency review, Sparkplug lifecycle work, Fledge diagnostics and
OPC/SEAPATH labs ran in separate worktrees and disposable services. Package
metadata remains iaiops 0.37.0; none of this publishes a package or certifies field
interoperability. Customer/device acceptance remains a separate task.

## Dependency batch

| PR | Scope | Result / main merge |
|---|---|---|
| [#315](https://github.com/industrial-aiops/industrial-aiops/pull/315) | pytest 9.2.0 / Ruff 0.17.8 | merged `ccf5999` |
| [#316](https://github.com/industrial-aiops/industrial-aiops/pull/316) | dotenv 1.2.4 / PyYAML 6.0.5 / Typer 0.29.5 | merged `c76c807` |
| [#313](https://github.com/industrial-aiops/industrial-aiops/pull/313) | actions/cache v6 | merged `f4171b0` |
| [#314](https://github.com/industrial-aiops/industrial-aiops/pull/314) | setup-buildx v4 | merged `25c3d92` |
| [#317](https://github.com/industrial-aiops/industrial-aiops/pull/317) | pysoem 1.1.14 | **open / held for EtherCAT acceptance** |

Each merged original head passed its selected CI checks and a matching-head merge
guard. The combined source passes 79 relevant MQTT/core cases plus 95 CLI cases,
and whole-repository Ruff/format on the new Ruff version.
[Action smoke run 52314458604](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52314458604)
actually saved/restored a v6 cache and built a two-platform OCI artifact with
QEMU/Buildx v4, `push: false`. No registry credentials, image publication or package
release were used to validate the publishing action upgrade.

pysoem's upstream delta changes native operation handling, FoE buffering and PDO/DC
ordering, beyond packaging. Both 1.1.13 and 1.1.14 pass native imports, Master API
presence and invalid-interface refusal on Darwin arm64 and Linux arm64. No real
interface was opened. These checks do not establish wire/device behavior; #317
stays unmerged until an authorized EtherCAT fixture validates the relevant paths.

The first actual scheduled full CI, [52269929517](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52269929517),
passed on `e35c88f` with event `schedule`. The first Dependabot cycle is also
observed. Ten-run timing analysis remains pending.

## Sparkplug

[Own PR #323](https://github.com/industrial-aiops/industrial-aiops/pull/323), merged as
`3120ca5` after [full CI 52319586733](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52319586733),
reproduces five failures in released 0.37.0 after a real broker restart and fixes
subscription readiness/cache invalidation. The independently installed unpublished
candidate passes all 11 lifecycle checks, including actual broker Last Will, plus
121 related regressions. Exact imported-source hashes and original/fixed receipts
are included in that PR's lifecycle run record. This is an iaiops defect, not a
new Tahu defect or upstream Tahu contribution. Retain broader EoN, TLS, TCK and
equipment acceptance separately.

## Fledge

The unchanged original Queue source on the notification cleanup build passes
50 repetitions in 253.798 seconds. Its no-manager path deliberately sleeps five
seconds per iteration. The earlier 120-second whole run is incomplete, not a
demonstrated Queue product failure. No speculative Queue source change is made.
[Bounded repeat receipt](../evidence/community/runtime-labs-2026-12-28/fledge-queue-50.json).
This is not a fresh complete original-service build or a release matrix.

[Upstream #1758](https://github.com/fledge-iot/fledge/pull/1758) adds the recursive
recipe prefix to `c_install`. Original and candidate full C/C++ build-tree installs
under amd64 emulation use the identical `make -j2 c_install` target: original exits
2 with jobserver bad-FD errors; candidate exits 0. [Control summary and raw-log hashes](../evidence/community/runtime-labs-2026-12-28/fledge-install-emulated.json).
No services ran in the install container.

Native Ubuntu 22.04 / GNU make 4.3 uses the exact pinned recipes in a reduced CMake
tree: original exits 0 but warns about unavailable jobserver and falls back to
`-j1`; candidate exits 0 without that warning. [Native receipt](../evidence/community/runtime-labs-2026-12-28/fledge-jobserver-native.json).
The [first native receipt](../evidence/community/runtime-labs-2026-12-28/fledge-jobserver-initial-control.json)
was labelled NOT_REPRODUCED because the harness initially required a nonzero
original exit. The corrected harness preserves the native serial-fallback vs
emulated hard-failure distinction. It does not claim a native full Fledge build.
The [GNU make manual](https://www.gnu.org/software/make/manual/html_node/MAKE-Variable.html)
explains the indirect-MAKE recursive-recipe requirement.

Notification-service #111 and core documentation #1748 remain separate existing
PRs. This build fix makes no additional notification lifecycle or field claim.

## OPC Foundation / UA Cloud Library

[Upstream #329](https://github.com/OPCFoundation/UA-CloudLibrary/pull/329),
`4a16773`, refreshes the multipart draft to current main `5df6c0c`. The real
authorized ASP.NET multipart endpoint and PostgreSQL 16 storage reproduce trailing
NUL bytes from `MemoryStream.GetBuffer()` capacity. Decoding `ToArray()` in both XML
and values parts fixes the upload. The test verifies exact Unicode JSON and NUL
absence, using its own GUID namespace and deleting only its accepted upload.

Final identical regression source plus original controller: **99 pass / 1 fail**,
PostgreSQL 22021 in the new case. Candidate controller: **100 pass / 0 fail / 0
skip**. SDK 11.0.101/net11.0, actual auth/EF/storage, isolated private Docker network
and disposable fixture DB; not a public internet deployment. [Source/log hashes and results](../evidence/community/runtime-labs-2026-12-28/opc-multipart.json).
No public Cloud Library endpoint was used. Earlier pinned net10 dependency restore
was blocked by the vulnerability audit; audit remained enabled, and current
upstream's patched net11 dependencies restored successfully. No auth, audit,
certificate checks or request limits were weakened.

## SEAPATH

Current upstream `d66f410` already covers the old draft's LVM failure/atomic-write
tests; retire that draft instead of submitting duplicate work. Native `tox -e
unit` passes **835 tests, 99.84% statement/branch coverage**, above the unchanged 99%
ratchet. `prepare.sh` prerequisite checks pass, but Galaxy returns HTTP 503; full
Ansible/Molecule/target deployment remains NOT RUN.

A real temporary systemd oneshot/timer runs the hash-verified unmodified upstream
collector with a synthetic LVM executable. Official node_exporter 1.13.1 is
checksum-verified and exposes only the textfile collector on loopback. All six
cases pass: fresh success, command failure without old numeric observations,
recovery, stopped timer with stale success, atomic replacement refused by an
unwritable directory, and recovery. [Service receipt](../evidence/community/runtime-labs-2026-12-28/seapath-service.json).
The declared four-second age limit is a lab fixture, not a recommended site policy.
No real LVM commands, block devices or SEAPATH inventory are used.

Both final service/build probes pass in [52319854087](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52319854087),
head `975b472`; [executed script/workflow hashes](../evidence/community/runtime-labs-2026-12-28/provenance.json).
An earlier service-harness run failed because it compared literal exposition
strings; node_exporter normalizes float representation/label order. The corrected
check compares metric names, labels and numeric values. Both failures are harness
development observations, not SEAPATH product defects. All lab units/processes
are removed. Physical equipment/customer acceptance stays NOT RUN.

## Reuse and next actions

The runtime probes live under `scripts/community/`. After integration, explicitly
run the disposable hosted lab with:

```sh
gh workflow run community-runtime-lab.yml --ref main -f lab_ack=true
```

The lab workflow is manual with acknowledgement; it adds no per-PR, nightly or
device deployment work. Existing full quality CI is unchanged. Keep full raw logs
locally; public receipts include bounded synthetic outputs and source/log hashes.

- Track review/CI on OPC #329, Fledge #1758 and existing notification #111.
- Own #323 is merged; review/integrate this runtime-evidence PR after full CI.
- Validate #317 on an authorized EtherCAT fixture before merging.
- Keep real WFM/device, Fledge release matrix, Galaxy/Molecule and customer gates
  separate; absence of access or observations never counts as a pass.
