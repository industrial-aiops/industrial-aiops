"""Reproduce pinned Fledge recursive-make recipes on a tiny CMake install tree."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import tempfile
from pathlib import Path

MAKEFILE_SHA = "a7f3394d3ae6e6901cbeb41cb8a0008fbcf6b1281dec6d4b81af3ccda9d972aa"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--makefile", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    raw = args.makefile.read_bytes()
    if hashlib.sha256(raw).hexdigest() != MAKEFILE_SHA:
        parser.error("Pinned Fledge Makefile differs")
    source = raw.decode()
    build_recipe = "\t$(CD) $(CMAKE_BUILD_DIR) ; $(MAKE)"
    install_recipe = "\t$(CD) $(CMAKE_BUILD_DIR) ; $(MAKE_INSTALL)"
    assert build_recipe in source and install_recipe in source
    assert "MAKE_INSTALL = $(MAKE) install" in source
    receipt = {
        "source_commit": "b6c427bf02dcbfce749c0c2a6a9eb7bdf73fa17a",
        "makefile_sha256": MAKEFILE_SHA,
        "platform": platform.platform(),
        "make": subprocess.check_output(["make", "--version"], text=True).splitlines()[0],
        "scope": "Exact pinned recipes; reduced CMake tree, not a full native Fledge build",
        "controls": [],
    }
    with tempfile.TemporaryDirectory(prefix="iaiops-jobserver-") as directory:
        root = Path(directory)
        (root / "CMakeLists.txt").write_text(
            "cmake_minimum_required(VERSION 3.10)\nproject(jobserver NONE)\n"
            "add_custom_target(a ALL COMMAND ${CMAKE_COMMAND} -E sleep 0.1)\n"
            "add_custom_target(b ALL COMMAND ${CMAKE_COMMAND} -E sleep 0.1)\n"
            "add_custom_target(c ALL COMMAND ${CMAKE_COMMAND} -E sleep 0.1)\n"
            "install(FILES CMakeLists.txt DESTINATION share/jobfixture)\n"
        )
        subprocess.run(
            [
                "cmake",
                "-S",
                str(root),
                "-B",
                str(root / "cmake_build"),
                f"-DCMAKE_INSTALL_PREFIX={root / 'installed'}",
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        scaffold = (
            "CD := cd\nCMAKE_BUILD_DIR := cmake_build\nMAKE_INSTALL = $(MAKE) install\n"
            ".PHONY: c_build c_install\nc_build:\n" + build_recipe + "\n"
            "c_install: c_build\n" + install_recipe + "\n"
        )
        for label, text in [
            ("original", scaffold),
            ("plus_prefix", scaffold.replace(install_recipe, "\t+" + install_recipe[1:])),
        ]:
            (root / "Makefile").write_text(text)
            result = subprocess.run(
                ["make", "-j2", "c_install"], cwd=root, capture_output=True, text=True, timeout=30
            )
            receipt["controls"].append(
                dict(
                    case=label,
                    returncode=result.returncode,
                    stdout=result.stdout,
                    stderr=result.stderr,
                )
            )
        original, fixed = receipt["controls"]
        # Native make can fall back to -j1 instead of aborting. Preserve the
        # distinction: a missing jobserver is reproduced even without exit 2.
        receipt["original_observation"] = (
            "install_failed" if original["returncode"] else "serial_fallback"
        )
        receipt["status"] = (
            "PASS"
            if "jobserver" in original["stderr"]
            and fixed["returncode"] == 0
            and "jobserver" not in fixed["stderr"]
            else "NOT_REPRODUCED"
        )
    receipt["cleanup"] = not root.exists()
    with args.out.open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    if receipt["status"] != "PASS":
        raise SystemExit("Original/fixed reduced control did not establish the regression")


if __name__ == "__main__":
    main()
