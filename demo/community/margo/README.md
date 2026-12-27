# Margo review development pack

[27 December actual rerun and refreshed PRs](../../../docs/community/2026-12-27-margo-rerun.md)
now records the #92 frozen/current controls and #93 current-main local/fork CI.
The frozen runner below intentionally retains its original source pins. Live
WFM/device acceptance remains pending. Use disposable laboratory WFM/device instances.
Do not reset device anti-rollback state, replace signed application content or
apply these workflows to production. Existing Linux/Sandbox results in the PRs
are historical and do not imply these new runners pass.

## Symphony #92: deterministic concurrent poll

The existing upstream fix is PR #92, commit `ea0170ab0509cfca00461f1a46f64da1e0108e10`.
The review runner archives original and fixed source into a new directory, copies
the existing gated regression into the original tree, and prepares temporary module
files pointing to the exact archived Sandbox dependency. Original checkouts and
module files are not edited. Supply Git clones containing all pinned commits.

From the iaiops repository root, on the weekend with Go 1.25.10 installed:

```bash
python3 scripts/community/margo_atomic_review.py \
  --source /path/to/symphony \
  --sandbox-source /path/to/sandbox \
  --out /tmp/margo92-review
```

The default prepares source and commands; it does not run Go tests. Add `--execute`
when ready. Only the specific version-1/poller regression counts as an expected
original failure; a compile/download error is a blocker. The fixed head runs the
case, 25 race repetitions of the manager package, and vet. This is memory-provider
concurrency evidence, not real Redis/device or multi-replica fencing validation.

The scenario is version 5 present, replacement version 6 gated before commit, and
an actual concurrent `ShouldReplaceBundle` call. The original delete/reinsert gap
allows NotFound and version-1 initialization; the fixed path should expose version
5 until 6 commits. Reply draft: `docs/community/contributions/margo-92-reply.md`.

## Symphony #93: deployment readiness and response errors

Current head `f33fae7` incorporates main `383f44d` and Sandbox `d87507fd`.
The remaining fix refuses unavailable/incomplete packages before deployment writes
and preserves Conflict/BadRequest through the NBI. Local original controls,
manager/vendor race/vet and the focused Linux job pass as described in the dated
record above; actual HTTP/WFM/device refusal still needs an authorized lab.
Conversion/name-collision changes were removed because upstream superseded them.

### Optional historical two-version onboarding setup

This is compatibility setup material, not the remaining #93 fix or its current
acceptance criterion. Use it only where the current platform supports the flow.

The reviewed EasyCLI `generate_wfm_package_yaml` hardcodes `tag: latest` and its
selection can use substring matching. Consequently do not assume passing a version
tag imports that version. Mirror the two verified packages to **distinct immutable
laboratory repository aliases**, each with `:latest`, preserving each manifest's
content/digest and original descriptor identity/name. Record the mirror operation
and digest comparisons separately; this tool does not copy/publish packages.

1. Extract both descriptors from the verified artifacts into your review folder.
2. Copy `package-manifest.example.json` there and replace all example references,
   digests and descriptor paths. Aliases may not be substrings of each other.
3. Configure the existing EasyCLI lab environment to discover those exact aliases.
   Keep credentials in its normal protected environment, never in the manifest.
4. Prepare a receipt without WFM requests:

```bash
python3 scripts/community/margo_onboarding_review.py \
  --manifest /path/to/review/package-manifest.json \
  --easy-cli /path/to/sandbox/scripts/wfm-cli.sh \
  --out /tmp/margo93-prepared
```

5. On the weekend, use a **different output directory**, add `--execute --lab-ack`,
   and ensure ORAS is authenticated to the lab registry. The effective EasyCLI host/port/organization is read via its own configuration
   loader and must match both declared references (including the explicit port).
   Only those non-secret routing fields are retained. Both resolved digests are
   checked before either onboarding command. Commands only list/onboard packages;
   they do not deploy workloads. A zero CLI exit is not onboarding acceptance.
6. Capture authoritative package IDs/states, original versus candidate WFM versions,
   sanitized NBI requests and any displayName conflict separately. The tool archives
   only whitelisted arguments, output hashes and known-state/error indicators, not
   raw CLI logs that could expose registry credentials.
7. Wait for each asynchronous operation. Verify both distinct versions are present
   simultaneously and correlate the actual downloaded artifact identities. ORAS
   resolution alone cannot prove what WFM downloaded during a mutable-tag race.
8. Remove only the newly recorded test package IDs via normal operations. Preserve
   existing records and device watermarks. No automatic cleanup/reset is provided.

PENDING/FAILED deployment refusal remains a separate guarded lab test from the
weekend queue. Reply draft: `docs/community/contributions/margo-93-reply.md`.

### Development completion review — 2026-12-03

Command failure now produces a nonzero process exit as well as `command_failed`
in the receipt. Setup errors in the original/fixed source runner are recorded as
`blocked`; they are never counted as the expected version regression. Interruptions
are recorded separately. New regression cases cover these boundaries; they are
written but not executed until the weekend.
