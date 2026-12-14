# Minimal FindwxWidgets for the static wxBase from tools/build_wxbase.sh.
#
# CMake's own module looks for a Windows (nmake/MSVC) layout on Windows; our
# wxBase is built with configure in MSYS2 on every platform and comes with
# wx-config. This module asks wx-config, on all platforms, and provides the
# variables the FasterCap CMakeLists uses.
#
# Input:  wxWidgets_CONFIG_EXECUTABLE (default: wx-config on the PATH)
# Output: wxWidgets_FOUND, wxWidgets_LIBRARIES, wxWidgets_INCLUDE_DIRS,
#         wxWidgets_DEFINITIONS, wxWidgets_CXX_FLAGS, wxWidgets_USE_FILE

find_program(wxWidgets_CONFIG_EXECUTABLE NAMES wx-config)
if(NOT wxWidgets_CONFIG_EXECUTABLE)
    message(FATAL_ERROR "wx-config not found: build wxBase with tools/build_wxbase.sh "
                        "and put its bin directory on the PATH")
endif()

# wx-config is a shell script; on Windows it runs through MSYS2's sh
set(_wx_cmd "${wxWidgets_CONFIG_EXECUTABLE}")
if(WIN32)
    find_program(_wx_sh NAMES sh bash REQUIRED)
    set(_wx_cmd "${_wx_sh}" "${wxWidgets_CONFIG_EXECUTABLE}")
endif()

set(_wx_components ${wxWidgets_FIND_COMPONENTS})
if(NOT _wx_components)
    set(_wx_components base)
endif()

execute_process(COMMAND ${_wx_cmd} --static=yes --cxxflags
                OUTPUT_VARIABLE _wx_cxxflags OUTPUT_STRIP_TRAILING_WHITESPACE
                RESULT_VARIABLE _wx_rc1)
execute_process(COMMAND ${_wx_cmd} --static=yes --libs ${_wx_components}
                OUTPUT_VARIABLE _wx_libs OUTPUT_STRIP_TRAILING_WHITESPACE
                RESULT_VARIABLE _wx_rc2)
if(NOT _wx_rc1 EQUAL 0 OR NOT _wx_rc2 EQUAL 0)
    message(FATAL_ERROR "wx-config failed: ${_wx_cmd}")
endif()

separate_arguments(_wx_cxxflags NATIVE_COMMAND "${_wx_cxxflags}")
separate_arguments(_wx_libs NATIVE_COMMAND "${_wx_libs}")

set(wxWidgets_INCLUDE_DIRS "")
set(wxWidgets_DEFINITIONS "")
set(wxWidgets_CXX_FLAGS "")
foreach(_f IN LISTS _wx_cxxflags)
    if(_f MATCHES "^-I(.+)$")
        list(APPEND wxWidgets_INCLUDE_DIRS "${CMAKE_MATCH_1}")
    elseif(_f MATCHES "^-D(.+)$")
        list(APPEND wxWidgets_DEFINITIONS "${CMAKE_MATCH_1}")
    else()
        list(APPEND wxWidgets_CXX_FLAGS "${_f}")
    endif()
endforeach()
set(wxWidgets_LIBRARIES ${_wx_libs})
set(wxWidgets_FOUND TRUE)
set(wxWidgets_USE_FILE "${CMAKE_CURRENT_LIST_DIR}/UsewxWidgets.cmake")
message(STATUS "wxWidgets (wx-config): ${wxWidgets_LIBRARIES}")
