#!/usr/bin/env python3
"""Prepare the upstream sources of one or more packages for a build.

For every source that a package is built from (see upstream.toml):

* apply patches/<source>/*.patch in name order with ``git apply``; a patch
  that is already applied is skipped, so the step can run twice;
* copy the source's licence files into packages/<package>/LICENSES/, from
  where the wheel picks them up.

Usage: python tools/prepare.py fastercap [elmer ...]
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parent.parent
LICENCE_NAMES = ("LICENSE", "LICENCE", "COPYING", "LICENSE.md", "LICENCE.txt",
                 "LICENSE.txt", "COPYING.txt")


def git(args: list[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, check=check,
                          capture_output=True, text=True)


def apply_patches(name: str, src: Path) -> None:
    patch_dir = ROOT / "patches" / name
    for patch in sorted(patch_dir.glob("*.patch")) if patch_dir.is_dir() else []:
        if git(["apply", "--reverse", "--check", str(patch)], src, check=False).returncode == 0:
            print(f"  {name}: {patch.name} already applied")
            continue
        result = git(["apply", "--whitespace=nowarn", str(patch)], src, check=False)
        if result.returncode != 0:
            sys.exit(f"  {name}: {patch.name} does not apply:\n{result.stderr}")
        print(f"  {name}: applied {patch.name}")


def copy_licences(name: str, src: Path, package: str) -> None:
    dest = ROOT / "packages" / package / "LICENSES"
    dest.mkdir(exist_ok=True)
    found = [p for p in src.iterdir() if p.name in LICENCE_NAMES]
    if not found:
        sys.exit(f"  {name}: no licence file found in {src}")
    for path in found:
        shutil.copyfile(path, dest / f"{name}-{path.name}")


def main(packages: list[str]) -> None:
    config = tomllib.loads((ROOT / "upstream.toml").read_text(encoding="utf-8"))
    sources = config["sources"]
    unknown = set(packages) - {p for s in sources.values() for p in s["packages"]}
    if unknown:
        sys.exit(f"no upstream source builds {', '.join(sorted(unknown))}")
    for name, source in sources.items():
        targets = [p for p in packages if p in source["packages"]]
        if not targets:
            continue
        src = ROOT / source["path"]
        if not (src / ".git").exists():
            sys.exit(f"{source['path']} is empty: run git submodule update --init")
        apply_patches(name, src)
        for package in targets:
            copy_licences(name, src, package)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
