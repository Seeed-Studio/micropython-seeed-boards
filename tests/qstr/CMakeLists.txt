# Exercise the firmware generators with a host C compiler and no Zephyr SDK.
cmake_minimum_required(VERSION 3.20)
project(seeed_qstr_test C)
get_filename_component(ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../.." ABSOLUTE)
set(MICROPY_DIR "${ROOT}/lib/micropython")
set(MICROPY_PY_DIR "${MICROPY_DIR}/py")
set(MICROPY_TARGET probe)
set(MICROPY_SOURCE_QSTR "${CMAKE_CURRENT_SOURCE_DIR}/probe.c")
set(MICROPY_QSTRDEFS_PORT "${CMAKE_CURRENT_SOURCE_DIR}/qstrdefsport.h")
set(MICROPY_ROM_TEXT_COMPRESSION ON)
# Model Zephyr options that expand into multiple arguments at generate time.
set(MICROPY_CPP_FLAGS_EXTRA "$<1:-DPROBE_LIST=1$<SEMICOLON>-DPROBE_SECOND=1>")
add_library(probe OBJECT ${MICROPY_SOURCE_QSTR})
target_include_directories(probe PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${MICROPY_DIR}")
target_compile_definitions(probe PRIVATE MP_CONFIGFILE=<mpconfigport.h> PROBE=1)
include("${ROOT}/cmake/micropython/qstr.cmake")
add_custom_target(check ALL
    COMMAND ${CMAKE_COMMAND} -DGEN=${MICROPY_GENHDR_DIR} -P "${CMAKE_CURRENT_SOURCE_DIR}/check.cmake"
    DEPENDS probe
    VERBATIM
)
