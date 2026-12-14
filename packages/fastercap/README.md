# feldversuch-fastercap

[FasterCap](https://github.com/ediloren/FasterCap) by FastFieldSolvers S.R.L.,
a 2D/3D capacitance extraction program, built as a self-contained wheel for
Windows, macOS and Linux by [Feldversuch](https://github.com/riehlies/feldversuch).

```
pip install feldversuch-fastercap --extra-index-url https://riehlies.github.io/feldversuch/simple/
fastercap -b -a0.01 model.lst
```

This is the headless (console) build. FasterCap is licensed under the
LGPL-2.1-or-later; its libraries LinAlgebra and Geometry likewise. The exact
upstream commits and the patches applied are listed in the release notes, and
the corresponding source archives are attached to every release.
