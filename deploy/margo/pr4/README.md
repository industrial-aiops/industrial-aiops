# Industrial-AIOps PR4 evaluation kit

This is an **unsigned evaluation candidate**, not a published release or a Margo
compliance claim. It targets the pinned PR4 core and Compose specifications in
`schema/sources.json`. The application is `0.37.0-pr4.1`; its unchanged published
runtime is iaiops **0.37.0**, pinned by OCI image digest (amd64/arm64).

The first demonstration installs the same offline OT evidence workload on different
platforms. It runs synthetic data through the existing governed CLI, proves a
premature confirmation is refused, and exports audit-linked evaluation/feedback
bundles. The reviewer is scripted. No PLC, LLM, credentials, network listener or
OT device access is required. The container has no network and exports no telemetry.
MCP socket access, Collector reception, MIAF/platform identity and lifecycle
reconfiguration remain separate acceptance tasks.

## Build from the iaiops source checkout

Requirements: Python 3.11+, uv; Docker Compose v2 and cosign for the local container demo.
From the repository root:

```sh
uv sync --locked
bash scripts/margo_pr4_validate.sh
.venv/bin/python scripts/margo_pr4_package.py --out /tmp/iaiops-pr4-kit
```

Choose a new output directory for every build. The builder refuses an existing
one. `--registry registry.example.com/team` selects the eventual registry namespace
before building. No upload, signing or workload deployment happens during build.
The normal rc.3 release descriptor/publishing flow is independent of this candidate.

The output contains `runtime-cosign.pub`, `margo.yaml`, `compose.tar.gz`, expanded `component/`, two OCI
layouts (`application-oci/`, `component-oci/`), image identity, pinned schema/control
sources, checksums and a standalone `iaiops-pr4-evaluation-0.37.0-pr4.1.tar.gz`.
The outer tarball is a delivery kit, not itself the OCI Compose layer.

## Run the local demonstration

From `/tmp/iaiops-pr4-kit` (or the root of the extracted delivery kit):

```sh
shasum -a 256 -c SHA256SUMS
cosign verify --key runtime-cosign.pub ghcr.io/industrial-aiops/iaiops@sha256:37543749590665e3897be8235a3e4b05dae3559eb66fa4c89203635bd5f81be4
PR4_PROJECT="iaiops-pr4-$(date +%s)"
printf '%s\n' "$PR4_PROJECT" > project-name.txt
docker compose -p "$PR4_PROJECT" -f component/compose.yaml up -d --wait --wait-timeout 240
docker compose -p "$PR4_PROJECT" -f component/compose.yaml logs --no-color
mkdir evidence
PR4_CONTAINER=$(docker compose -p "$PR4_PROJECT" -f component/compose.yaml ps -q iaiops-pr4-eval)
docker cp "$PR4_CONTAINER:/home/iaiops/.iaiops/complete.json" evidence/complete.json
docker cp "$PR4_CONTAINER:/home/iaiops/.iaiops/evidence" evidence/exports
```

Expected: container healthy; `complete.json` says `pending_then_confirmed: true`
and `premature_confirmation_refused: true` inside `result`; `updates_applied` is
empty. The three ZIP hashes and fixture fingerprints are in the receipt.
Health means the local fixture completed and its evidence hashes still match;
it does not establish equipment health or platform conformance.

Restart once if desired; the entrypoint verifies existing bundles and preserves
them rather than repeating the scripted confirmation. Partial or changed evidence
fails startup. This is a local restart check, not Margo upgrade/rollback acceptance.

After exporting evidence, explicitly remove only this disposable project/state:

```sh
docker compose -p "$PR4_PROJECT" -f component/compose.yaml down --volumes
```

Use `project-name.txt` to recover the project name in another shell. Do not reuse
this deletion command for a production deployment or another participant's state.

## Import on a Margo platform

Agree the registry namespace with the WFM supplier first. With ORAS 1.2+ installed
and authenticated, transfer both local OCI layouts to that namespace, using the
references recorded in `build-receipt.json`:

```sh
oras copy --from-oci-layout component-oci:0.37.0-pr4.1 ghcr.io/industrial-aiops/iaiops-pr4-eval-compose:0.37.0-pr4.1
oras copy --from-oci-layout application-oci:0.37.0-pr4.1 ghcr.io/industrial-aiops/iaiops-pr4-eval:0.37.0-pr4.1
```

These commands are a later operator publication step, not evidence that those
references currently exist. For another namespace, rebuild with `--registry`;
editing a descriptor after checksumming invalidates its recorded identity.
Resolve both destination digests and compare with `build-receipt.json`. Sign the
evaluation artifacts with the agreed supplier identity and verify them under the
receiving platform's policy before acceptance. The evaluation kit is unsigned;
a runtime-image signature does not sign the new application/component artifacts.

Onboard the Application Package through the vendor's documented interface. Select
profile key `margo.org/deployment/compose`, an agreed Workload Target, and no
parameter overrides. There are no secret-bearing parameters. Platform identity,
trust provisioning, placement and access are configured by the WFM/Target supplier.
`wait: true` requests running containers; healthy-state reporting is a separate
observation. There is no generic cross-vendor WFM CLI command promised by this kit.

Capture application/component/image digests, WFM/Target/runtime versions and
architecture, onboarding/deployment IDs, authoritative status, container health,
exported receipt/ZIPs and cleanup outcome. Start from `acceptance.example.json`;
leave unobserved values null/NOT RUN. Repeat on a second independent vendor
pair with the **same immutable artifacts**. Preserve failures and unknown states.
The kit contains OCI metadata and a remote image reference; air-gapped participants
must separately mirror the runtime image and signatures under an agreed policy.

## Suggested three-minute demo script

1. Show fixed artifact identities and the two vendor platform/version labels.
2. Install the same package and wait for authoritative deployment/health results.
3. Open the receipt: synthetic diagnosis, refused premature confirmation, explicit
   scripted reviewer, no learning updates, and audit-linked ZIP exports.
4. Compare both platform receipts, including missing evidence or failures.
5. Export evidence before explicitly deleting test state.

Do not announce a cross-vendor success until both runs have real receipts. Add
Collector reception and state-preserving reconfiguration only as separate,
explicitly supported follow-up scenarios.
