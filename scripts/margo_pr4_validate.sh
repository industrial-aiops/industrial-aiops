#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
schema="$root/deploy/margo/pr4/schema/application-description.linkml.yaml"
validate() { uvx --from 'linkml==1.11.1' linkml-validate -s "$schema" -C ApplicationDescription "$1"; }
validate "$root/deploy/margo/pr4/schema/controls/valid-001.yaml" >/dev/null
if output="$(validate "$root/deploy/margo/pr4/schema/controls/invalid-001.yaml" 2>&1)"; then
  echo 'FAIL: upstream invalid control was accepted' >&2; exit 1
fi
printf '%s' "$output" | grep -qF "does not match '^[a-z0-9-]{1,200}" || { echo "$output" >&2; exit 1; }
validate "${1:-$root/deploy/margo/pr4/margo.yaml}"
echo 'PASS: PR4 core structural validation and upstream controls (not full compliance).'
