# Feldversuch

Self-contained wheels of open-source field solvers for PCB work, for
Windows, macOS and Linux, built and tested automatically from the upstream
sources.

| Package | Upstream | What it does | Licence |
|---|---|---|---|
| `feldversuch-fastercap` | [FasterCap](https://github.com/ediloren/FasterCap) (FastFieldSolvers) | 2D/3D capacitance extraction | LGPL-2.1-or-later |
| `feldversuch-elmer` | [Elmer FEM](https://github.com/ElmerCSC/elmerfem) (CSC) | multiphysics FEM: electrostatics, magnetodynamics, heat, … (serial build) | GPL-2.0 / LGPL-2.1-or-later |

openEMS and CSXCAD are not built here: their upstream publishes its own
wheels on PyPI (`pip install CSXCAD`; openEMS follows).

## Install

The wheels are published as GitHub release assets, with a package index on
GitHub Pages:

```
pip install feldversuch-elmer feldversuch-fastercap \
    --extra-index-url https://riehlies.github.io/feldversuch/simple/
```

Each wheel brings the program and every library it needs (OpenBLAS, the
Fortran and OpenMP runtimes, …); nothing else has to be installed. The
commands `ElmerSolver`, `ElmerGrid` and `fastercap` land on the PATH, and the
Python modules `feldversuch_elmer` and `feldversuch_fastercap` run them from
scripts.

| Platform | Wheel tag |
|---|---|
| Linux x86_64, aarch64 | `manylinux_2_28` |
| macOS Apple Silicon, Intel | the macOS version of the build runner and newer |
| Windows x64 | `win_amd64` |

## How it is built

- `upstream/` holds the upstream repositories as git submodules, each pinned
  to a release tag or commit listed in [`upstream.toml`](upstream.toml).
- `patches/<source>/` holds the few changes needed for portable builds,
  applied at build time by `tools/prepare.py`. Upstream stays untouched.
- `packages/<name>/` describes one wheel (scikit-build-core + cibuildwheel).
- [`wheels.yml`](.github/workflows/wheels.yml) builds every package on every
  platform and runs `tests/smoke.py`: each program solves a small case with a
  known answer in a clean environment.
- [`sync-upstream.yml`](.github/workflows/sync-upstream.yml) checks the
  upstream repositories weekly and opens a pull request when there is a new
  release; the wheels are built and tested on that pull request.
- A tag `vYYYY.MM.N` runs [`release.yml`](.github/workflows/release.yml): wheels,
  the complete corresponding source as an archive, and the package index.

Build locally (Linux/macOS, from the repository root):

```
git submodule update --init
python tools/prepare.py fastercap
pip install cibuildwheel
cibuildwheel packages/fastercap
```

## Licences

The build scripts of this repository are licensed under the GPL-3.0-or-later
(see [LICENSE](LICENSE)). Every wheel carries the licence of the program it
contains, and its licence files. See [THIRD-PARTY.md](THIRD-PARTY.md).
