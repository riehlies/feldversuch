#!/usr/bin/env python3
"""Move the upstream submodules to their newest state.

For every source in upstream.toml the newest upstream state is looked up
with ``git ls-remote`` (highest matching tag, or tip of the branch). When it
differs from the pinned ``ref``:

* the submodule is fetched and checked out at the new state,
* ``ref`` in upstream.toml is updated,
* the package versions that follow upstream are updated,
* the patches under patches/<source>/ are checked against the new sources.

Nothing is committed: the workflow turns the changes into a pull request,
on which the wheels are built and tested.

Usage: python tools/sync_upstream.py [--check] [--summary FILE]
  --check    only report, change nothing (exit 1 if something is newer)
  --summary  write a Markdown summary (pull request body) to FILE
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    import tomli as tomllib  # type: ignore[no-redef]

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "upstream.toml"


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout.strip()


def latest(source: dict) -> tuple[str, str]:
    """Return (ref, commit) of the newest upstream state."""
    if source["track"] == "tags":
        pattern = re.compile(source["tag_pattern"])
        tags = []
        for line in git("ls-remote", "--tags", "--refs", source["url"]).splitlines():
            commit, ref = line.split()
            name = ref.removeprefix("refs/tags/")
            m = pattern.match(name)
            if m:
                key = tuple(int(g or 0) for g in m.groups())
                tags.append((key, name, commit))
        if not tags:
            raise RuntimeError(f"no tag matches {source['tag_pattern']}")
        _, name, commit = max(tags)
        return name, commit
    if source["track"] == "branch":
        out = git("ls-remote", source["url"], f"refs/heads/{source['branch']}")
        commit = out.split()[0]
        return commit, commit
    raise RuntimeError(f"unknown track {source['track']!r}")


def set_ref(name: str, new_ref: str) -> None:
    text = CONFIG.read_text(encoding="utf-8")
    section = re.compile(rf"(\[sources\.{re.escape(name)}\][^\[]*?\nref = )\"[^\"]*\"",
                         re.DOTALL)
    text, n = section.subn(rf'\g<1>"{new_ref}"', text, count=1)
    if n != 1:
        raise RuntimeError(f"could not update ref of {name} in upstream.toml")
    CONFIG.write_text(text, encoding="utf-8")


def set_version(package: str, version: str) -> None:
    path = ROOT / "packages" / package / "pyproject.toml"
    text = path.read_text(encoding="utf-8")
    text, n = re.subn(r'(?m)^version = "[^"]*"', f'version = "{version}"', text, count=1)
    if n != 1:
        raise RuntimeError(f"no version line in {path}")
    path.write_text(text, encoding="utf-8")


def upstream_version(name: str, src: Path, ref: str) -> str | None:
    """Version of the packaged program at the checked-out upstream state."""
    if name == "elmerfem":
        m = re.match(r"release-(\d+)\.(\d+)(?:\.(\d+))?$", ref)
        return ".".join(g for g in m.groups() if g) if m else None
    if name == "FasterCap":
        m = re.search(r"Version (\d+\.\d+\.\d+)", (src / "History.txt").read_text(errors="replace"))
        return m.group(1) if m else None
    return None


def check_patches(name: str, src: Path) -> list[str]:
    failed = []
    for patch in sorted((ROOT / "patches" / name).glob("*.patch")):
        r = subprocess.run(["git", "apply", "--check", str(patch)], cwd=src,
                           capture_output=True, text=True)
        if r.returncode != 0:
            failed.append(patch.name)
    return failed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args()

    config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
    lines = []
    changed = False
    for name, source in config["sources"].items():
        new_ref, commit = latest(source)
        if new_ref == source["ref"]:
            print(f"{name}: up to date ({source['ref']})")
            continue
        changed = True
        print(f"{name}: {source['ref']} -> {new_ref}")
        if args.check:
            continue
        src = ROOT / source["path"]
        git("fetch", "--depth", "1", "origin", commit, cwd=src)
        git("checkout", "--quiet", commit, cwd=src)
        set_ref(name, new_ref)
        version = upstream_version(name, src, new_ref)
        for package in source["packages"]:
            if version:
                set_version(package, version)
        failed = check_patches(name, src)
        note = f" – **patches no longer apply: {', '.join(failed)}**" if failed else ""
        lines.append(f"- **{name}**: `{source['ref']}` → `{new_ref}` "
                     f"(packages: {', '.join(source['packages'])}){note}")

    if args.summary and lines:
        args.summary.write_text(
            "Upstream changes found by the weekly sync:\n\n" + "\n".join(lines) +
            "\n\nThe wheels for the affected packages are built and tested on "
            "this pull request. Merge only when all checks pass.\n",
            encoding="utf-8")
    return 1 if (args.check and changed) else 0


if __name__ == "__main__":
    sys.exit(main())
