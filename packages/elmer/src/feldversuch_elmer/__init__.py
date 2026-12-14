"""Elmer FEM, packaged by Feldversuch.

The wheel holds a serial build of ElmerSolver and ElmerGrid together with
the solver modules. pip puts ``ElmerSolver`` and ``ElmerGrid`` on the PATH;
from Python::

    import feldversuch_elmer as elmer
    elmer.run_solver("case.sif", cwd="mycase", check=True)

ELMER_HOME is set to this package for every call, so that ElmerSolver finds
its modules without an installation of Elmer on the machine.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

__all__ = ["home", "executable", "environment", "run_solver", "run_grid"]

_HOME = Path(__file__).resolve().parent


def home() -> Path:
    """The Elmer installation tree inside this package (ELMER_HOME)."""
    return _HOME


def executable(name: str) -> Path:
    """Path of an Elmer program, e.g. ``executable("ElmerSolver")``."""
    suffix = ".exe" if os.name == "nt" else ""
    return _HOME / "bin" / f"{name}{suffix}"


def environment(base: dict[str, str] | None = None) -> dict[str, str]:
    """Environment in which the Elmer programs find their modules."""
    env = dict(os.environ if base is None else base)
    env["ELMER_HOME"] = str(_HOME)
    if os.name == "nt":
        # the Elmer DLLs sit next to the programs
        env["PATH"] = os.pathsep.join([str(_HOME / "bin"), env.get("PATH", "")])
    return env


def _run(name: str, args: list[str], **kwargs) -> subprocess.CompletedProcess:
    kwargs.setdefault("env", environment())
    return subprocess.run([str(executable(name)), *args], **kwargs)


def run_solver(sif: str | os.PathLike | None = None, *args: str,
               **kwargs) -> subprocess.CompletedProcess:
    """Run ElmerSolver; without ``sif`` it reads ELMERSOLVER_STARTINFO."""
    argv = ([os.fspath(sif)] if sif is not None else []) + list(args)
    return _run("ElmerSolver", argv, **kwargs)


def run_grid(*args: str, **kwargs) -> subprocess.CompletedProcess:
    """Run ElmerGrid with the given arguments."""
    return _run("ElmerGrid", list(args), **kwargs)


def _solver_main() -> None:
    sys.exit(_run("ElmerSolver", sys.argv[1:]).returncode)


def _grid_main() -> None:
    sys.exit(_run("ElmerGrid", sys.argv[1:]).returncode)
