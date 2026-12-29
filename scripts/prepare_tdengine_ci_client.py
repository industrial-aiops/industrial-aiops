"""Prepare only the pinned CI libtaos copy with a non-executable stack requirement.

The original vendor artifact is preserved. This is not a production installer or
an arbitrary ELF editor. The upstream compatibility harness documents the same
legacy metadata issue; no upstream implementation is copied here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path

VERSION = "3.3.5.0"
ORIGINAL_SHA256 = "992180f296b20e09bca0f8228b1f69608d05f602deb151e66d5e11cce8818b0f"
LIMIT = 100_000_000
GNU_STACK = 0x6474E551


def non_executable_stack(raw: bytes) -> tuple[bytes, dict]:
    """Validate ELF64/x86-64 metadata, then only remove PF_X from GNU_STACK."""
    if len(raw) < 64 or len(raw) > LIMIT or raw[:7] != b"\x7fELF\x02\x01\x01":
        raise ValueError("Expected bounded little-endian ELF64")
    kind, machine = struct.unpack_from("<HH", raw, 16)
    version = struct.unpack_from("<I", raw, 20)[0]
    offset = struct.unpack_from("<Q", raw, 32)[0]
    header_size, entry_size, count = struct.unpack_from("<HHH", raw, 52)
    if (
        (kind, machine, version, header_size, entry_size) != (3, 62, 1, 64, 56)
        or not 1 <= count <= 128
        or offset < 64
        or offset + entry_size * count > len(raw)
    ):
        raise ValueError("Unsupported or truncated ELF program table")
    stacks = []
    for index in range(count):
        location = offset + index * entry_size
        if struct.unpack_from("<I", raw, location)[0] == GNU_STACK:
            stacks.append(location + 4)
    if len(stacks) != 1:
        raise ValueError("Require exactly one GNU_STACK header")
    location = stacks[0]
    flags = struct.unpack_from("<I", raw, location)[0]
    if flags not in {6, 7}:
        raise ValueError("Unexpected GNU_STACK permissions")
    result = bytearray(raw)
    struct.pack_into("<I", result, location, 6)  # PF_R | PF_W; never add execute permission.
    result = bytes(result)
    changes = [i for i, (old, new) in enumerate(zip(raw, result, strict=True)) if old != new]
    if changes != ([location] if flags == 7 else []):
        raise ValueError("Unexpected change outside the executable-stack flag")
    return result, {"stack_flags_before": flags, "stack_flags_after": 6, "changed_offsets": changes}


def prepare(source: Path, target: Path) -> dict:
    if source.stat().st_size > LIMIT:
        raise ValueError("Vendor library exceeds CI limit")
    original = source.read_bytes()
    before = hashlib.sha256(original).hexdigest()
    if before != ORIGINAL_SHA256:
        raise ValueError("Unrecognized vendor library; review source pin before preparing")
    output, change = non_executable_stack(original)
    receipt = {
        "schema": "iaiops.ci-libtaos-preparation/v1",
        "ci_only": True,
        "vendor_version": VERSION,
        "original_sha256": before,
        "prepared_sha256": hashlib.sha256(output).hexdigest(),
        "bytes": len(output),
        **change,
        "scope": "derived CI copy only; original and production packages are unchanged",
    }
    # No overwrite or in-place vendor patch, including when source == target.
    with target.open("xb") as stream:
        stream.write(output)
    target.chmod(0o755)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.source, args.target), indent=2))


if __name__ == "__main__":
    main()
