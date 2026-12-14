# Third-party software

The wheels contain programs and libraries from the following projects. Each
wheel includes their licence files under `*.dist-info/licenses/`, and every
release has the complete source (`feldversuch-<tag>-source.tar.gz`) attached.

| Component | Used in | Licence | Source |
|---|---|---|---|
| FasterCap | feldversuch-fastercap | LGPL-2.1-or-later | https://github.com/ediloren/FasterCap |
| LinAlgebra | feldversuch-fastercap | LGPL-2.1-or-later | https://github.com/ediloren/LinAlgebra |
| Geometry | feldversuch-fastercap | LGPL-2.1-or-later | https://github.com/ediloren/Geometry |
| wxWidgets (base library, static) | feldversuch-fastercap | wxWindows Library Licence 3.1 | https://github.com/wxWidgets/wxWidgets |
| Elmer FEM | feldversuch-elmer | GPL-2.0 (programs), LGPL-2.1-or-later (solver library) | https://github.com/ElmerCSC/elmerfem |
| OpenBLAS | feldversuch-elmer | BSD-3-Clause | https://github.com/OpenMathLib/OpenBLAS |
| GCC runtime libraries (libgfortran, libgomp, libquadmath, libgcc, libstdc++) | both, depending on platform | GPL-3.0 with GCC Runtime Library Exception | https://gcc.gnu.org |
| LLVM OpenMP runtime (libomp, macOS) | feldversuch-fastercap | Apache-2.0 WITH LLVM-exception | https://github.com/llvm/llvm-project |

## Not distributed

- **FastHenry2**: parts of its source (`src/fasthenry/induct.h`,
  `src/fasthenry/mulGlobal.h`, `src/zbuf/`) carry an M.I.T. notice that
  forbids distribution without written consent. No FastHenry2 binaries are
  published until that is cleared.
