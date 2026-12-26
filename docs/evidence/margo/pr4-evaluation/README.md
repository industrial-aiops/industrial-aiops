# PR4 evaluation preparation evidence

The exact specification/image/artifact identities are recorded here. This is
application-supplier preparation and local verification, not a cross-vendor or
certification result. The new evaluation artifacts are unsigned and unpublished.

- PR4 core schema controls and the evaluation descriptor pass; the old rc.3
  descriptor fails for legacy profile fields and missing `key`.
- 23 focused/delivery regressions pass, including reproducible OCI layouts,
  layer/blob digest/size, config containment, source provenance, evidence tampering
  and partial-run refusal. Ruff lint/format, Bandit Medium+ and shell checks pass.
- ORAS 1.2.0 independently reads both OCI layouts and pulls their named files:
  margo.yaml and iaiops-pr4-eval.tar.gz match the prepared bytes exactly. Each
  artifact has one layer; file-title annotations and embedded empty config are retained.
- Cosign accepts the official runtime index with the committed public key using
  default verification, including the bundled transparency-log proof. This does
  not sign the new evaluation application/component artifacts.
- Docker 27.5.1, Linux/aarch64 runs the official digest-pinned 0.37.0 image with
  no network, read-only rootfs and isolated named state. The synthetic CLI scenario
  completes, premature confirmation is refused, and no learning update is applied.
  Health passes; restart leaves the exported receipt and three ZIP hashes unchanged.
  The tested Compose archive bytes equal the final delivery archive bytes;
  OCI naming metadata was checked separately with ORAS pull.
- Only the disposable project/container/volume were removed after exporting
  evidence; cleanup exits zero. The runtime log repeats the same receipt on restart.

`local-container.json`, `runtime-receipt.json`, `build-receipt.json`, `oras.json`,
`checks.json` and `delivery.json` contain the compact receipts. Generated ZIPs,
verbose logs and the delivery tarball remain under ignored `dist/`; regenerate
with the [English guide](../../../../deploy/margo/pr4/README.md).

The runtime result is synthetic, including the scripted reviewer. It is not a
plant performance score or real human confirmation. Local Docker does not exercise
Margo NBI/SBI, placement matching, Workload Target identity, MIAF or vendor status
reporting. Registry transfer/signing, two independent vendor pairings, MCP access,
Collector reception and supported state-preserving reconfiguration remain NOT RUN.
The evaluation kit references the external signed image; it does not embed it for
an air-gapped site.
