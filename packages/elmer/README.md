# feldversuch-elmer

[Elmer FEM](https://github.com/ElmerCSC/elmerfem) by CSC – IT Center for
Science, built as a self-contained wheel for Windows, macOS and Linux by
[Feldversuch](https://github.com/riehlies/feldversuch).

```
pip install feldversuch-elmer --extra-index-url https://riehlies.github.io/feldversuch/simple/
ElmerGrid 1 2 mesh.grd
ElmerSolver case.sif
```

This build is serial (no MPI) and has no GUI; it contains ElmerSolver,
ElmerGrid and the solver modules, with OpenBLAS and the Fortran runtime
bundled. Elmer is licensed under the GPL-2.0 (programs) and LGPL-2.1-or-later
(solver library). The exact upstream release and any patches are listed in the
release notes, and the corresponding source archive is attached to every
release.
