#!/usr/bin/env python3
"""Make a Windows program wheel self-contained (cibuildwheel repair step).

delvewheel handles DLLs of Python extension modules; the Feldversuch wheels
hold programs (.exe) and the DLLs those programs load. Windows looks for a
program's DLLs first in the program's own directory, so this script copies
every DLL that the wheel's binaries need, and that is not part of Windows,
next to the programs (the directory of the first .exe found).

Dependencies are read with ``objdump -p`` (MinGW binutils) and resolved
recursively in the directories given with --search (by default the
directory of objdump, i.e. the MSYS2 UCRT64 bin directory).

Usage: python tools/bundle_dlls.py WHEEL DEST_DIR [--search DIR ...]
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def dll_imports(path: Path, objdump: str) -> list[str]:
    out = subprocess.run([objdump, "-p", str(path)], capture_output=True,
                         text=True, check=True).stdout
    return re.findall(r"DLL Name:\s*(\S+)", out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("dest_dir", type=Path)
    parser.add_argument("--search", action="append", type=Path, default=[])
    parser.add_argument("--objdump", default="objdump")
    args = parser.parse_args()

    objdump = shutil.which(args.objdump)
    if objdump is None:
        sys.exit("objdump not found: put the MSYS2 UCRT64 bin directory on the PATH")
    search = args.search or [Path(objdump).parent]
    available = {}
    for directory in search:
        for dll in directory.glob("*.dll"):
            available.setdefault(dll.name.lower(), dll)

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        subprocess.run([sys.executable, "-m", "wheel", "unpack", "-d", str(tmp),
                        str(args.wheel)], check=True)
        root = next(tmp.iterdir())
        binaries = [p for p in root.rglob("*") if p.suffix.lower() in (".exe", ".dll", ".pyd")]
        programs = [p for p in binaries if p.suffix.lower() == ".exe"]
        if not programs:
            sys.exit("no .exe in the wheel")
        target = programs[0].parent
        present = {p.name.lower() for p in target.glob("*.dll")}

        todo = list(binaries)
        copied = []
        while todo:
            for name in dll_imports(todo.pop(), objdump):
                key = name.lower()
                if key in present or key not in available:
                    continue  # already there, or a Windows system DLL
                src = available[key]
                shutil.copy2(src, target / src.name)
                present.add(key)
                copied.append(src.name)
                todo.append(target / src.name)

        print(f"bundled into {target.relative_to(root)}: "
              f"{', '.join(sorted(copied)) or 'nothing'}")
        args.dest_dir.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-m", "wheel", "pack", "-d",
                        str(args.dest_dir), str(root)], check=True)


if __name__ == "__main__":
    main()
