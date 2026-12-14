#!/usr/bin/env bash
# Build the non-GUI part of wxWidgets ("base") as a static library.
#
# FasterCap's console build needs only wxBase (strings, file names, memory
# queries). Linking it statically keeps a wxWidgets runtime out of the wheel.
# The bundled zlib, expat and regex are used, so that the library depends on
# nothing from the build machine.
#
# Usage: tools/build_wxbase.sh PREFIX
# Works on Linux, macOS and in an MSYS2 shell on Windows.
set -euo pipefail

PREFIX="${1:?usage: build_wxbase.sh PREFIX}"
WX_VERSION="${WX_VERSION:-3.2.12}"

if [ -x "$PREFIX/bin/wx-config" ]; then
  echo "wxBase already installed in $PREFIX"
  exit 0
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
curl -fsSL --retry 3 -o "$work/wx.tar.bz2" \
  "https://github.com/wxWidgets/wxWidgets/releases/download/v${WX_VERSION}/wxWidgets-${WX_VERSION}.tar.bz2"
tar -xjf "$work/wx.tar.bz2" -C "$work"
mkdir "$work/wxWidgets-${WX_VERSION}/build-base"
cd "$work/wxWidgets-${WX_VERSION}/build-base"

../configure --prefix="$PREFIX" \
  --disable-gui --disable-shared --enable-unicode \
  --without-subdirs --disable-tests \
  --with-zlib=builtin --with-expat=builtin --with-regex=builtin \
  --without-libcurl --without-liblzma \
  CFLAGS="${CFLAGS:-} -fPIC" CXXFLAGS="${CXXFLAGS:-} -fPIC" >configure.log

jobs="$(getconf _NPROCESSORS_ONLN 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 2)"
make -j"$jobs" >make.log
make install >install.log
echo "wxBase ${WX_VERSION} installed in $PREFIX"
