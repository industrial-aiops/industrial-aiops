# TDengine native-client CI preparation

CI-only maintenance of the existing 3.3.5.0 fixture. This changes no production
connector, dependency range, server version or customer library installation.

## Observed gap

The full integration job had four native-client skips because loading `libtaos.so`
reported `cannot enable executable stack as shared object requires`. Those were
visible in the [baseline log](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52079157936)
and [retained timing rollout](evidence/ci/2026-12-27/rollout.json); a green job did
not establish native transport acceptance for those four cases.

The exact pinned x86-64 vendor library has one GNU_STACK program header with flags
7 (read/write/execute). The [upstream compatibility harness](https://github.com/taosdata/TDengine/blob/e31c915666f79d461a7c39b9e25c5777b01a2e12/test/ci/run_upgrade_compat_container.sh#L78-L91)
documents the legacy flag and prepares its own non-executable-stack copies for
compatibility tests. Our helper is independently implemented from the ELF layout;
no upstream script is vendored or copied into this MIT repository.

## Narrow preparation boundary

`scripts/prepare_tdengine_ci_client.py` accepts only the exact known library:

| Input/output | SHA-256 |
|---|---|
| Existing official client archive | `b4f8fe356d202022c9bc0c662c0a92db6c9463423eeb23cbbe5ef502f6c6d2be` |
| Original `driver/libtaos.so.3.3.5.0` | `992180f296b20e09bca0f8228b1f69608d05f602deb151e66d5e11cce8818b0f` |
| Prepared CI copy | `8e6ca756356e7733d7c1f33480da4aba7a6ba810fefef91c300c1a19078cdba0` |

The archive source remains the existing HTTPS vendor URL under
`www.taosdata.com/assets-download/3.0/TDengine-client-3.3.5.0-Linux-x64.tar.gz`.
Hashes pin observed bytes for reproducibility, not independent vendor attestation.

The helper validates bounded ELF64/little-endian/x86-64 shared-object metadata,
the program-table bounds, a single GNU_STACK header and expected permissions.
It removes only that header's execute bit: flags 7 → 6 at byte offset 516. It
verifies that no other byte changed. Code LOAD permissions are left intact. The
original remains untouched, the output is a separate exclusive file and an
unknown source hash/layout refuses preparation. No host protection, container
privilege or loader-policy override is changed.

Only the derived copy is installed into the disposable CI runner. Original and
prepared libraries remain outside `test-results/`; only the small preparation
receipt is uploaded with JUnit/timing reports. No binary is committed, published
or supplied as a product fix. Future client pins need explicit source/layout and
real native-call review, not automatic reuse across arbitrary vendor libraries.

## Failure and coverage policy

The cached archive/version/hash and bounded download behavior remain in place.
If no verified archive is obtained, the existing loud warning and honest optional
skip behavior remain; that invocation is NOT RUN rather than successful native
validation. If preparation or the immediate `import taos` preflight fails, the
installation step fails the job.

After a prepared client loads, CI sets `IAIOPS_REQUIRE_TDENGINE_NATIVE=1`. Both the
binding surface check and the live database fixture then propagate import/load
failures instead of converting them into optional skips. Three native sink/reader
round trips and the binding check must actually execute. Normal developer runs
without a client retain their explicit skip behavior. REST/WebSocket tests and
production transport selection are unchanged.

## Verification record

118 relevant local cases passed: the new ELF/preparation/import-failure cases,
existing CI routing/reporting regressions, TDengine UTC reads and TSDB cleanup.
The actual pinned archive hash was checked; original and derived library hashes,
flags and one-byte change were recorded in the local preparation receipt.
Ruff, format, actionlint and helper Bandit Medium+ checks passed.

[PR #318](https://github.com/industrial-aiops/industrial-aiops/pull/318) merged
as `985c45c` after [full CI run 52114523402](https://github.com/industrial-aiops/industrial-aiops/actions/runs/52114523402)
passed all eight selected jobs. Its integration JUnit reports **25 passed, zero
skipped**, including the native binding, write/read, server-side time-bound and
newest-first cases. The retained preparation artifact matches the hashes above.

An independent isolated Linux x86-64/glibc 2.41 loader control reproduced the
original load error; the prepared copy loaded and `/proc/self/maps` reported a
non-executable `rw-p` stack. That disposable container was removed. This loader
control and the actual CI database calls are separate evidence; the transformed
hash alone was never counted as a working API. The CI preparation does not
establish physical equipment interoperability,
all vendor APIs or customer-platform qualification.

```sh
python -m pytest -q tests/test_tdengine_ci_client.py tests/test_ci_policy.py \
  tests/test_ci_test_report.py tests/test_tdengine_reader_returns_utc.py \
  tests/test_tsdb_live_cleanup.py
```
