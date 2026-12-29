"""Prepare or explicitly execute a two-version EasyCLI lab review (no device deployment)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml


def load_plan(manifest):
    plan = json.loads(manifest.read_text())
    rows = plan["packages"]
    if len(rows) != 2:
        raise ValueError("Exactly two package versions are required")
    identities, versions, digests, aliases = [], [], [], []
    for row in rows:
        if set(row) != {"reference", "digest", "cli_package", "descriptor"}:
            raise ValueError(
                "Only fixture reference/digest/alias/descriptor fields are accepted; no credentials"
            )
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", row["digest"]):
            raise ValueError("A resolved OCI manifest digest is required")
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", row["cli_package"]):
            raise ValueError("Use a simple, unique EasyCLI repository alias")
        reference = row["reference"]
        if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]*:latest", reference):
            raise ValueError("Use a laboratory registry/repository:latest reference")
        if reference.rsplit("/", 1)[-1] != row["cli_package"] + ":latest":
            raise ValueError("The OCI reference and EasyCLI alias must match")
        description = Path(row["descriptor"])
        if not description.is_absolute():
            description = manifest.parent / description
        raw = description.read_bytes()
        document = yaml.safe_load(raw)
        declared = [document["id"], document["metadata"]["name"], document["metadata"]["version"]]
        if any(not isinstance(value, str) or not value.strip() for value in declared):
            raise ValueError("Declare non-empty string application ID, name and version")
        identities.append((document["id"], document["metadata"]["name"]))
        versions.append(str(document["metadata"]["version"]))
        digests.append(row["digest"])
        aliases.append(row["cli_package"])
        row["descriptor_sha256"] = hashlib.sha256(raw).hexdigest()
    if identities[0] != identities[1]:
        raise ValueError("Application ID and human-readable name must match")
    if any(len(set(values)) != 2 for values in [versions, digests, aliases]):
        raise ValueError("Versions, digests and repository aliases must each differ")
    if any(a in b for a, b in [(aliases[0], aliases[1]), (aliases[1], aliases[0])]):
        raise ValueError(
            "Aliases must not be substrings of each other: EasyCLI selects by substring"
        )
    return dict(
        application_id=identities[0][0],
        application_name=identities[0][1],
        versions=versions,
        packages=rows,
    )


def receipt(command, timeout=120):
    result = subprocess.run(command, capture_output=True, timeout=timeout)
    # EasyCLI can print registry information: never archive unfiltered output.
    output = result.stdout + result.stderr
    return result.returncode, {
        "returncode": result.returncode,
        "output_sha256": hashlib.sha256(output).hexdigest(),
        "display_name_conflict": b"solution displayName must be unique" in output,
        "onboarded_mentions": output.count(b"ONBOARDED"),
        "failed_mentions": output.count(b"FAILED"),
    }


def cli_registry(easy_cli):
    """Read only non-secret effective routing fields through the CLI's own loader."""
    config = easy_cli.resolve().parent / "easy-cli/cli-config.sh"
    script = (
        'set -e; source "$1"; load_wfm_env >/dev/null || true; '
        'printf "%s\\n%s\\n%s\\n" "$EXPOSED_HARBOR_HOST" '
        '"$EXPOSED_HARBOR_PORT" "$OCI_ORGANIZATION"'
    )
    fields = subprocess.check_output(
        ["bash", "-c", script, "review-config", str(config)],
        text=True,
        stderr=subprocess.DEVNULL,
        timeout=15,
    ).splitlines()
    if len(fields) != 3:
        raise ValueError("Could not isolate effective EasyCLI registry routing")
    host, port, organization = fields
    if (
        not re.fullmatch(r"[a-zA-Z0-9.-]+|\[[0-9a-fA-F:]+\]", host)
        or not port.isdecimal()
        or not 1 <= int(port) <= 65535
        or not re.fullmatch(r"[a-z0-9][a-z0-9_./-]*", organization)
    ):
        raise ValueError("Invalid or credential-bearing EasyCLI registry routing")
    return f"{host}:{port}/{organization}"


def verify_routing(plan, registry):
    for row in plan["packages"]:
        if row["reference"] != f"{registry}/{row['cli_package']}:latest":
            raise ValueError("ORAS fixture reference differs from the effective EasyCLI target")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--easy-cli", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--lab-ack", action="store_true")
    args = parser.parse_args()
    if args.out.exists():
        parser.error("Choose a new output directory")
    if args.execute and not args.lab_ack:
        parser.error("Execution on a disposable lab requires --lab-ack")
    plan = load_plan(args.manifest.resolve())
    report = dict(
        scope="EasyCLI package onboarding only; no deployment or device writes",
        status="prepared",
        plan=plan,
        commands=[],
        checks=[],
    )
    args.out.mkdir(parents=True)
    target = args.out / "review.json"
    try:
        if args.execute:
            registry = cli_registry(args.easy_cli)
            verify_routing(plan, registry)
            report["effective_registry"] = registry
            # Resolve BOTH references before the first WFM write. The lab must
            # enforce tag immutability; a tag lookup cannot attest what WFM pulls.
            for row in plan["packages"]:
                descriptor = subprocess.check_output(
                    ["oras", "manifest", "fetch", "--descriptor", row["reference"]],
                    stderr=subprocess.DEVNULL,
                    timeout=60,
                )
                if json.loads(descriptor)["digest"] != row["digest"]:
                    raise ValueError("Registry digest differs from the declared fixture")
            for arguments in [
                ["list-packages"],
                *[["upload-app-non-interactive", row["cli_package"]] for row in plan["packages"]],
                ["list-packages"],
            ]:
                code, record = receipt(["bash", str(args.easy_cli.resolve()), *arguments])
                report["commands"].append(dict(arguments=arguments, **record))
                if code:
                    report["status"] = "command_failed"
                    break
            else:
                report["status"] = "commands_completed_acceptance_pending"
        report["checks"] = [
            "Inspect and redact exact NBI requests separately; never archive registry passwords",
            "Wait for package IDs and authoritative states; CLI exit alone is insufficient",
            "Capture WFM/device versions and separate original/candidate runs",
            "Check actual downloaded artifacts; resolving a tag alone is not WFM pull attestation",
            "Remove only test package IDs through normal operations after review",
        ]
    except KeyboardInterrupt:
        report["status"] = "interrupted"
        raise
    except Exception as exc:
        report["status"] = "blocked"
        report["error_type"] = type(exc).__name__
        raise
    finally:
        target.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{report['status']}; results require explicit onboarding-state review")
    if report["status"] == "command_failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
