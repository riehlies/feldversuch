# Applies what FindwxWidgets.cmake found to the current directory.
include_directories(SYSTEM ${wxWidgets_INCLUDE_DIRS})
foreach(_d IN LISTS wxWidgets_DEFINITIONS)
    add_compile_definitions("${_d}")
endforeach()
add_compile_options(${wxWidgets_CXX_FLAGS})
