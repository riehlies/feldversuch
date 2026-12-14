cmake_minimum_required(VERSION 3.15)
project(feldversuch_fastercap LANGUAGES C CXX)

# The sources come from the submodule; tools/prepare.py has applied
# patches/FasterCap/*.patch before this runs.
set(FV_UPSTREAM "${CMAKE_CURRENT_SOURCE_DIR}/../../upstream/FasterCap"
    CACHE PATH "FasterCap source tree")

# console program only, no wxWidgets GUI
set(FASTFIELDSOLVERS_HEADLESS ON CACHE BOOL "" FORCE)

# wxBase is a static library from tools/build_wxbase.sh, found through
# wx-config by our own FindwxWidgets.cmake on every platform
list(PREPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake")

add_subdirectory("${FV_UPSTREAM}" fastercap)

if(NOT APPLE)
    # keep the C++ and GCC runtimes inside the program
    target_link_options(FasterCap PRIVATE -static-libstdc++ -static-libgcc)
endif()
if(WIN32)
    # MinGW: link everything statically, no DLLs next to the program
    target_link_options(FasterCap PRIVATE -static)
endif()

install(TARGETS FasterCap
        RUNTIME DESTINATION "${SKBUILD_PLATLIB_DIR}/feldversuch_fastercap/bin")
