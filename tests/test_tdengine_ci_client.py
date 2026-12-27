"""Pinned CI-only library preparation and strict native-import failure behavior."""

import builtins
import hashlib
import runpy
import struct
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
API = runpy.run_path(str(ROOT / "scripts/prepare_tdengine_ci_client.py"))


def elf(flags=7):
    raw = bytearray(256)
    raw[:7] = b"\x7fELF\x02\x01\x01"
    struct.pack_into("<HHI", raw, 16, 3, 62, 1)
    struct.pack_into("<Q", raw, 32, 64)
    struct.pack_into("<HHH", raw, 52, 64, 56, 2)
    struct.pack_into("<II", raw, 64, 1, 5)  # Existing executable LOAD is left alone.
    struct.pack_into("<II", raw, 120, API["GNU_STACK"], flags)
    raw[200:] = b"x" * 56
    return bytes(raw)


def test_only_stack_execute_bit_changes_and_preparation_is_idempotent():
    raw = elf()
    changed, record = API["non_executable_stack"](raw)
    assert len(raw) == len(changed)
    assert record == {"stack_flags_before": 7, "stack_flags_after": 6, "changed_offsets": [124]}
    assert changed[:124] == raw[:124] and changed[125:] == raw[125:]
    assert struct.unpack_from("<I", changed, 68)[0] == 5
    repeated, record = API["non_executable_stack"](changed)
    assert repeated == changed and record["changed_offsets"] == []


@pytest.mark.parametrize(
    "kind",
    [
        "truncated",
        "class",
        "endian",
        "type",
        "machine",
        "version",
        "header-size",
        "entry-size",
        "table-offset",
        "table-end",
        "count",
        "missing",
        "duplicate",
        "permissions",
    ],
)
def test_unsupported_binary_layouts_refuse(kind):
    raw = bytearray(elf())
    if kind == "truncated":
        raw = raw[:63]
    elif kind == "class":
        raw[4] = 1
    elif kind == "endian":
        raw[5] = 2
    elif kind == "type":
        struct.pack_into("<H", raw, 16, 2)
    elif kind == "machine":
        struct.pack_into("<H", raw, 18, 183)
    elif kind == "version":
        struct.pack_into("<I", raw, 20, 2)
    elif kind == "header-size":
        struct.pack_into("<H", raw, 52, 63)
    elif kind == "entry-size":
        struct.pack_into("<H", raw, 54, 55)
    elif kind == "table-offset":
        struct.pack_into("<Q", raw, 32, 32)
    elif kind == "table-end":
        struct.pack_into("<Q", raw, 32, 240)
    elif kind == "count":
        struct.pack_into("<H", raw, 56, 0)
    elif kind == "missing":
        struct.pack_into("<I", raw, 120, 1)
    elif kind == "duplicate":
        struct.pack_into("<I", raw, 64, API["GNU_STACK"])
    else:
        struct.pack_into("<I", raw, 124, 5)
    with pytest.raises(ValueError):
        API["non_executable_stack"](bytes(raw))


def test_unknown_vendor_bytes_refuse_before_output(tmp_path):
    src, out = tmp_path / "original.so", tmp_path / "prepared.so"
    src.write_bytes(elf())
    with pytest.raises(ValueError, match="Unrecognized vendor library"):
        API["prepare"](src, out)
    assert not out.exists() and src.read_bytes() == elf()


def test_prepared_copy_never_overwrites_input_or_existing_output(tmp_path, monkeypatch):
    src, out = tmp_path / "original.so", tmp_path / "prepared.so"
    raw = elf()
    src.write_bytes(raw)
    monkeypatch.setitem(
        API["prepare"].__globals__, "ORIGINAL_SHA256", hashlib.sha256(raw).hexdigest()
    )
    receipt = API["prepare"](src, out)
    assert src.read_bytes() == raw
    assert receipt["ci_only"] is True and receipt["changed_offsets"] == [124]
    assert receipt["prepared_sha256"] == hashlib.sha256(out.read_bytes()).hexdigest()
    with pytest.raises(FileExistsError):
        API["prepare"](src, out)
    with pytest.raises(FileExistsError):
        API["prepare"](src, src)
    assert src.read_bytes() == raw


@pytest.mark.parametrize("caller", ["binding", "live"])
@pytest.mark.parametrize("required", [False, True])
@pytest.mark.parametrize("problem", [ImportError, OSError])
def test_native_import_failure_is_not_an_optional_skip_when_promised(
    monkeypatch, caller, required, problem
):
    module = runpy.run_path(
        str(
            ROOT
            / (
                "tests/test_binding_contracts.py"
                if caller == "binding"
                else "tests/test_tsdb_live.py"
            )
        )
    )
    call = module["test_tdengine_taos_surface" if caller == "binding" else "_taos_or_skip"]
    original_import = builtins.__import__

    def importer(name, *args, **kwargs):
        if name == "taos":
            raise problem("deliberate native-load fixture")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", importer)
    if required:
        monkeypatch.setenv("IAIOPS_REQUIRE_TDENGINE_NATIVE", "1")
    else:
        monkeypatch.delenv("IAIOPS_REQUIRE_TDENGINE_NATIVE", raising=False)
    with pytest.raises(problem if required else pytest.skip.Exception):
        call()
