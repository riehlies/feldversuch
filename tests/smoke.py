#!/usr/bin/env python3
"""Smoke tests for the installed Feldversuch wheels.

Each test runs the packaged program on a small case whose answer is known
from theory and fails if the result is off. They run after every wheel build
(cibuildwheel test-command) in a clean environment, so they also check that
the wheel is self-contained.

Usage: python tests/smoke.py fastercap [elmer ...]
"""

from __future__ import annotations

import math
import re
import shutil
import sys
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
EPS0 = 8.8541878128e-12


def _copy_case(name: str) -> Path:
    work = Path(tempfile.mkdtemp(prefix=f"fv-{name}-"))
    shutil.copytree(DATA / name, work, dirs_exist_ok=True)
    return work


def test_fastercap() -> None:
    """Two 10 mm x 10 mm plates, 1 mm apart in vacuum.

    The parallel-plate formula gives eps0*A/d = 0.885 pF; fringing adds
    roughly 15-25 % at this aspect ratio. The test accepts 0.95 to 1.35
    times the formula, wide enough for any refinement setting and narrow
    enough to catch a broken solver.
    """
    import feldversuch_fastercap as fc

    work = _copy_case("fastercap_plates")
    result = fc.run(["-b", "-a0.005", "plates.lst"], cwd=work,
                    capture_output=True, text=True, timeout=300)
    out = result.stdout + result.stderr
    if result.returncode != 0:
        sys.exit(f"FasterCap failed ({result.returncode}):\n{out}")
    # the last matrix printed is the converged one: rows "g1_1  C11 C12"
    rows = re.findall(r"^g1_1\s+(\S+)\s+(\S+)", out, re.MULTILINE)
    if not rows:
        sys.exit(f"no capacitance matrix in FasterCap output:\n{out}")
    c11, c12 = (float(v) for v in rows[-1])
    ideal = EPS0 * 0.01 * 0.01 / 0.001
    ratio = -c12 / ideal
    print(f"FasterCap: C11 = {c11:.4e} F, C12 = {c12:.4e} F, "
          f"|C12| / (eps0 A/d) = {ratio:.3f}")
    if not 0.95 < ratio < 1.35:
        sys.exit("FasterCap: mutual capacitance outside the expected range")


def test_elmer() -> None:
    """Steady heat conduction in a unit square, T = 0 and 1 on opposite sides.

    The exact solution is linear: mean 0.5, maximum 1, minimum 0.
    """
    import feldversuch_elmer as elmer

    work = _copy_case("elmer_heat")
    grid = elmer.run_grid("1", "2", "square.grd", "-autoclean", cwd=work,
                          capture_output=True, text=True, timeout=300)
    if grid.returncode != 0:
        sys.exit(f"ElmerGrid failed ({grid.returncode}):\n{grid.stdout}\n{grid.stderr}")
    solve = elmer.run_solver("case.sif", cwd=work, capture_output=True,
                             text=True, timeout=600)
    if solve.returncode != 0:
        sys.exit(f"ElmerSolver failed ({solve.returncode}):\n"
                 f"{solve.stdout[-4000:]}\n{solve.stderr[-4000:]}")
    values = [float(v) for v in (work / "scalars.dat").read_text().split()]
    if len(values) < 3:
        sys.exit(f"unexpected SaveScalars output: {values}")
    mean, tmax, tmin = values[-3:]
    print(f"Elmer: mean T = {mean:.6f}, max T = {tmax:.6f}, min T = {tmin:.6f}")
    if not (math.isclose(mean, 0.5, abs_tol=1e-6)
            and math.isclose(tmax, 1.0, abs_tol=1e-9)
            and math.isclose(tmin, 0.0, abs_tol=1e-9)):
        sys.exit("Elmer: result differs from the linear solution")


TESTS = {"fastercap": test_fastercap, "elmer": test_elmer}

if __name__ == "__main__":
    names = sys.argv[1:] or list(TESTS)
    for name in names:
        TESTS[name]()
    print("smoke tests passed:", ", ".join(names))
