"""Build an unsigned, reproducible PR4 evaluation kit and two OCI artifact layouts."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import shutil
import tarfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "deploy/margo/pr4"
APP_TYPE = "application/vnd.margo.app.v1+json"
COMPOSE_TYPE = "application/vnd.org.margo.component.compose+json"
LAYER_TYPE = "application/vnd.org.margo.component.compose.tar+gzip"
MANIFEST_TYPE = "application/vnd.oci.image.manifest.v1+json"


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def tar_gzip(files):
    """Fixed metadata; emit regular archive entries from caller-supplied bytes."""
    raw = io.BytesIO()
    with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for name, payload in sorted(files.items()):
                member = tarfile.TarInfo(name)
                member.mode, member.mtime, member.size = 0o644, 0, len(payload)
                archive.addfile(member, io.BytesIO(payload))
    return raw.getvalue()


def layout(directory, artifact_type, payload, media_type, version, annotations=None):
    blobs = directory / "blobs/sha256"
    blobs.mkdir(parents=True)

    def blob(raw, kind):
        digest = sha(raw)
        (blobs / digest).write_bytes(raw)
        return {"mediaType": kind, "digest": "sha256:" + digest, "size": len(raw)}

    layer = blob(payload, media_type)
    if annotations:
        layer["annotations"] = annotations
    manifest = {
        "schemaVersion": 2,
        "mediaType": MANIFEST_TYPE,
        "artifactType": artifact_type,
        "config": {**blob(b"{}", "application/vnd.oci.empty.v1+json"), "data": "e30="},
        "layers": [layer],
    }
    descriptor = blob(encode(manifest), MANIFEST_TYPE)
    descriptor["annotations"] = {"org.opencontainers.image.ref.name": version}
    (directory / "oci-layout").write_bytes(encode({"imageLayoutVersion": "1.0.0"}))
    (directory / "index.json").write_bytes(encode({"schemaVersion": 2, "manifests": [descriptor]}))
    return descriptor["digest"]


def validate(descriptor, compose, files):
    profile = descriptor["deploymentProfiles"][0]
    if (
        len(descriptor["deploymentProfiles"]) != 1
        or profile.get("key") != "margo.org/deployment/compose"
    ):
        raise ValueError("Expected one PR4 Compose key")
    if "type" in profile or "deviceConstraints" in profile:
        raise ValueError("Legacy profile fields are not PR4")
    component = profile["components"][0]
    if component["properties"]["revision"] != descriptor["metadata"]["version"]:
        raise ValueError("Component revision and evaluation version must agree")
    service = compose["services"]["iaiops-pr4-eval"]
    if not re.fullmatch(r"ghcr.io/industrial-aiops/iaiops@sha256:[0-9a-f]{64}", service["image"]):
        raise ValueError("The official runtime image must be digest-pinned")
    if service.get("network_mode") != "none" or service.get("ports") or compose.get("secrets"):
        raise ValueError("This bounded offline evaluation has no network/ports/secrets")
    for config in compose["configs"].values():
        name = config["file"]
        if not name.startswith("./fixtures/") or ".." in name.split("/") or name[2:] not in files:
            raise ValueError("Config source must be included inside the archive root")
    if service.get("volumes") != ["iaiops-pr4-eval-state:/home/iaiops/.iaiops"]:
        raise ValueError("Only the declared named state volume is allowed")


def build(output, registry="ghcr.io/industrial-aiops"):
    if not re.fullmatch(r"[a-z0-9.-]+(?::[0-9]+)?/[a-z0-9/_-]+", registry):
        raise ValueError("Use a registry/namespace without credentials or a scheme")
    descriptor = yaml.safe_load((SOURCE / "margo.yaml").read_text())
    version = descriptor["metadata"]["version"]
    descriptor["deploymentProfiles"][0]["components"][0]["properties"]["repository"] = (
        f"oci://{registry}/iaiops-pr4-eval-compose"
    )
    compose = yaml.safe_load((SOURCE / "compose.yaml").read_text())
    files = {
        "compose.yaml": (SOURCE / "compose.yaml").read_bytes(),
        "fixtures/entrypoint.py": (SOURCE / "entrypoint.py").read_bytes(),
        "fixtures/run_demo.py": (ROOT / "demo/pdm-feedback/run_demo.py").read_bytes(),
        "fixtures/dataset.json": (ROOT / "demo/pdm-feedback/dataset.json").read_bytes(),
    }
    validate(descriptor, compose, files)
    lock = json.loads((SOURCE / "image-lock.json").read_text())
    if compose["services"]["iaiops-pr4-eval"]["image"] != lock["reference"]:
        raise ValueError("Compose image and registry identity receipt differ")
    output.mkdir(parents=True, exist_ok=False)
    component = output / "component"
    for name, raw in files.items():
        path = component / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    app_bytes = yaml.safe_dump(descriptor, sort_keys=False).encode()
    (output / "margo.yaml").write_bytes(app_bytes)
    archive = tar_gzip({"iaiops-pr4-eval/" + name: raw for name, raw in files.items()})
    (output / "compose.tar.gz").write_bytes(archive)
    annotations = {
        "org.margo.component.type": "compose",
        "org.margo.component.version": version,
        "org.opencontainers.image.version": version,
        "org.opencontainers.image.title": "iaiops-pr4-eval.tar.gz",
    }
    component_digest = layout(
        output / "component-oci", COMPOSE_TYPE, archive, LAYER_TYPE, version, annotations
    )
    app_digest = layout(
        output / "application-oci",
        APP_TYPE,
        app_bytes,
        "application/vnd.margo.app.description.v1+yaml",
        version,
        {"org.opencontainers.image.title": "margo.yaml"},
    )
    shutil.copyfile(SOURCE / "README.md", output / "README.md")
    shutil.copyfile(SOURCE / "acceptance.example.json", output / "acceptance.example.json")
    shutil.copyfile(ROOT / "LICENSE", output / "LICENSE")
    shutil.copyfile(ROOT / "deploy/margo/cosign.pub", output / "runtime-cosign.pub")
    shutil.copyfile(SOURCE / "image-lock.json", output / "image-lock.json")
    shutil.copytree(SOURCE / "schema", output / "schema")
    receipt = {
        "evaluation_version": version,
        "runtime": lock,
        "component_reference": f"{registry}/iaiops-pr4-eval-compose:{version}",
        "application_reference": f"{registry}/iaiops-pr4-eval:{version}",
        "component_manifest_digest": component_digest,
        "application_manifest_digest": app_digest,
        "publication": "not published; registry transfer and signatures pending",
        "scope": "Prepared OCI layouts, not PR4 interoperability or certification",
    }
    (output / "build-receipt.json").write_bytes(encode(receipt))
    inventory = {
        str(p.relative_to(output)): p.read_bytes() for p in output.rglob("*") if p.is_file()
    }
    (output / "SHA256SUMS").write_text(
        "".join(f"{sha(raw)}  {name}\n" for name, raw in sorted(inventory.items()))
    )
    inventory["SHA256SUMS"] = (output / "SHA256SUMS").read_bytes()
    package_name = f"iaiops-pr4-evaluation-{version}.tar.gz"
    bundle = tar_gzip(inventory)
    (output / package_name).write_bytes(bundle)
    (output / "bundle.sha256").write_text(f"{sha(bundle)}  {package_name}\n")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--registry", default="ghcr.io/industrial-aiops")
    args = parser.parse_args()
    print(json.dumps(build(args.out, args.registry), indent=2))


if __name__ == "__main__":
    main()
