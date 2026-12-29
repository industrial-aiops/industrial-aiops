"""PR4 delivery interoperability boundaries and persistent evidence refusal."""

import copy
import hashlib
import importlib.util
import json
import subprocess
import tarfile
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


package = load("pr4_package", ROOT / "scripts/margo_pr4_package.py")
entry = load("pr4_entry", ROOT / "deploy/margo/pr4/entrypoint.py")


def test_delivery_is_reproducible_and_oci_content_addressed(tmp_path):
    first, second = tmp_path / "first", tmp_path / "second"
    receipt = package.build(first)
    package.build(second)
    name = "iaiops-pr4-evaluation-0.37.0-pr4.1.tar.gz"
    assert (first / name).read_bytes() == (second / name).read_bytes()
    for name in ("application-oci", "component-oci"):
        layout = first / name
        index = json.loads((layout / "index.json").read_text())
        manifest_ref = index["manifests"][0]
        raw = (layout / "blobs/sha256" / manifest_ref["digest"].split(":")[1]).read_bytes()
        assert "sha256:" + hashlib.sha256(raw).hexdigest() == manifest_ref["digest"]
        manifest = json.loads(raw)
        assert len(manifest["layers"]) == 1
        assert manifest["config"]["data"] == "e30="
        title = manifest["layers"][0]["annotations"]["org.opencontainers.image.title"]
        assert title == ("margo.yaml" if name == "application-oci" else "iaiops-pr4-eval.tar.gz")
        for descriptor in [manifest["config"], *manifest["layers"]]:
            blob = (layout / "blobs/sha256" / descriptor["digest"].split(":")[1]).read_bytes()
            assert len(blob) == descriptor["size"]
            assert "sha256:" + hashlib.sha256(blob).hexdigest() == descriptor["digest"]
        if name == "component-oci":
            layer = manifest["layers"][0]
            assert manifest["artifactType"] == package.COMPOSE_TYPE
            assert layer["mediaType"] == package.LAYER_TYPE
            assert (
                layer["annotations"]["org.margo.component.version"] == receipt["evaluation_version"]
            )
    with tarfile.open(first / "compose.tar.gz") as archive:
        names = archive.getnames()
        assert "iaiops-pr4-eval/compose.yaml" in names
        assert len(names) == 4
        assert all(n.startswith("iaiops-pr4-eval/") and ".." not in n.split("/") for n in names)
        assert all(member.isfile() for member in archive)
    with pytest.raises(FileExistsError):
        package.build(first)


def test_registry_changes_preserve_descriptor_reference_and_reject_credentials(tmp_path):
    package.build(tmp_path / "custom", "registry.example:5000/team")
    descriptor = yaml.safe_load((tmp_path / "custom/margo.yaml").read_text())
    assert descriptor["deploymentProfiles"][0]["components"][0]["properties"]["repository"] == (
        "oci://registry.example:5000/team/iaiops-pr4-eval-compose"
    )
    with pytest.raises(ValueError):
        package.build(tmp_path / "bad", "user:password@registry.example/team")
    assert not (tmp_path / "bad").exists()


@pytest.mark.parametrize("mutation", ["legacy", "tag", "network", "outside-config"])
def test_unsafe_or_inconsistent_source_is_rejected(mutation):
    descriptor = yaml.safe_load((package.SOURCE / "margo.yaml").read_text())
    compose = yaml.safe_load((package.SOURCE / "compose.yaml").read_text())
    files = {"fixtures/" + name: b"" for name in ("entrypoint.py", "run_demo.py", "dataset.json")}
    if mutation == "legacy":
        descriptor["deploymentProfiles"][0]["type"] = "compose"
    elif mutation == "tag":
        compose["services"]["iaiops-pr4-eval"]["image"] = "ghcr.io/industrial-aiops/iaiops:latest"
    elif mutation == "network":
        compose["services"]["iaiops-pr4-eval"]["network_mode"] = "host"
    else:
        compose["configs"]["eval-runner"]["file"] = "../host-file"
    with pytest.raises(ValueError):
        package.validate(descriptor, compose, files)


def test_persisted_evidence_is_checked_and_tampering_or_missing_inventory_refused(tmp_path):
    assets, state = tmp_path / "assets", tmp_path / "state"
    assets.mkdir()
    (state / "evidence").mkdir(parents=True)
    for name in ("run_demo.py", "dataset.json"):
        (assets / name).write_text("fixture")
    for name in entry.BUNDLES:
        (state / "evidence" / name).write_bytes(b"bundle")
    receipt = {
        "runtime_version": "0.37.0",
        "sha256": {
            **{
                f"evidence/{name}": entry.fingerprint(state / "evidence" / name)
                for name in entry.BUNDLES
            },
            **{name: entry.fingerprint(assets / name) for name in ("run_demo.py", "dataset.json")},
        },
    }
    (state / "complete.json").write_text(json.dumps(receipt))
    assert entry.check(state, assets) == receipt
    incomplete = copy.deepcopy(receipt)
    del incomplete["sha256"]["evidence/pending.zip"]
    (state / "complete.json").write_text(json.dumps(incomplete))
    with pytest.raises(ValueError, match="inventory"):
        entry.check(state, assets)
    (state / "complete.json").write_text(json.dumps(receipt))
    (state / "evidence/confirmed.zip").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Evidence changed"):
        entry.check(state, assets)


def test_vendored_sources_match_upstream_receipts():
    root = package.SOURCE / "schema"
    sources = json.loads((root / "sources.json").read_text())
    for source in sources["files"]:
        assert hashlib.sha256((root / source["local"]).read_bytes()).hexdigest() == source["sha256"]


def test_partial_run_is_preserved_and_refused(tmp_path, monkeypatch):
    state = tmp_path / "state"
    (state / "evidence").mkdir(parents=True)
    marker = state / "evidence" / "partial.txt"
    marker.write_text("keep for diagnosis")
    monkeypatch.setattr(entry.importlib.metadata, "version", lambda _: "0.37.0")
    with pytest.raises(subprocess.CalledProcessError):
        entry.run(state, ROOT / "demo/pdm-feedback")
    assert marker.read_text() == "keep for diagnosis"
    assert not (state / "complete.json").exists()
