"""FasterCap, packaged by Feldversuch.

The wheel holds the FasterCap console program (headless build). Use the
``fastercap`` command that pip puts on the PATH, or call it from Python::

    import feldversuch_fastercap as fc
    fc.run(["-b", "-a0.01", "model.lst"], check=True)
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

__all__ = ["executable", "run"]

_HERE = Path(__file__).resolve().parent


def executable() -> Path:
    """Path of the FasterCap program inside this package."""
    name = "FasterCap.exe" if os.name == "nt" else "FasterCap"
    return _HERE / "bin" / name


def run(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    """Run FasterCap with ``args``; keyword arguments go to subprocess.run."""
    return subprocess.run([str(executable()), *args], **kwargs)


def _main() -> None:
    sys.exit(subprocess.call([str(executable()), *sys.argv[1:]]))
