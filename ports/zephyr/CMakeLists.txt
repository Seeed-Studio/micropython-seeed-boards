# This file is part of the MicroPython project, http://micropython.org/
#
# The MIT License (MIT)
#
# Copyright 2020 NXP
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

cmake_minimum_required(VERSION 3.20.0)

get_filename_component(SEEED_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../.." ABSOLUTE)
set(MICROPY_DIR "${SEEED_ROOT}/lib/micropython")
set(UPSTREAM_PORT "${MICROPY_DIR}/ports/zephyr")
# Retain upstream prj.conf, per-board defaults, overlays and DTS bindings.
set(APPLICATION_CONFIG_DIR "${UPSTREAM_PORT}")
set(KCONFIG_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/Kconfig")
list(APPEND DTS_ROOT "${UPSTREAM_PORT}")

set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(micropython)

set(MICROPY_PORT_DIR    ${CMAKE_CURRENT_SOURCE_DIR})
set(MICROPY_TARGET      micropython)
string(TOUPPER          ZEPHYR_${BOARD} MICROPY_BOARD)

include(${MICROPY_DIR}/py/py.cmake)
include(${MICROPY_DIR}/extmod/extmod.cmake)

if(CONFIG_BOARD_XIAO_STM32C5)
    include(${SEEED_ROOT}/zephyr/4.4.0/stm32c5.cmake)
endif()

if (CONFIG_MICROPY_FROZEN_MODULES)
    # Upstream board manifests are relative to the upstream configuration.
    # Seeed manifests and explicit absolute paths use this application as base.
    if(CONFIG_MICROPY_FROZEN_MANIFEST MATCHES "^boards/")
        set(CONFIG_MICROPY_FROZEN_MANIFEST "${UPSTREAM_PORT}/${CONFIG_MICROPY_FROZEN_MANIFEST}")
    endif()
    cmake_path(ABSOLUTE_PATH CONFIG_MICROPY_FROZEN_MANIFEST NORMALIZE)
    set(MICROPY_FROZEN_MANIFEST ${CONFIG_MICROPY_FROZEN_MANIFEST})
endif()

set(MICROPY_SOURCE_PORT
    help.c
    machine_i2c.c
    machine_spi.c
    machine_pin.c
    machine_timer.c
    modsocket.c
    modzephyr.c
    mphalport.c
    uart_core.c
    zephyr_device.c
    zephyr_filesystem.c
    mpthreadport.c
)
list(TRANSFORM MICROPY_SOURCE_PORT PREPEND ${UPSTREAM_PORT}/)
list(APPEND MICROPY_SOURCE_PORT
    ${MICROPY_PORT_DIR}/main.c
    ${MICROPY_PORT_DIR}/modbluetooth_zephyr.c
    ${MICROPY_PORT_DIR}/modzsensor.c
    ${MICROPY_PORT_DIR}/zephyr_storage.c
)
# extmod includes these fragments. Track changes without compiling them twice.
set(MICROPY_QSTR_DEPENDENCIES
    ${MICROPY_PORT_DIR}/mpconfigport.h
    ${MICROPY_PORT_DIR}/modmachine.c
    ${MICROPY_PORT_DIR}/modtime.c
    ${MICROPY_PORT_DIR}/machine_pwm.c
    ${CMAKE_BINARY_DIR}/zephyr/.config
)
include(${MICROPY_DIR}/py/usermod.cmake)

set(MICROPY_SOURCE_SHARED
    libc/printf.c
    readline/readline.c
    runtime/gchelper_generic.c
    runtime/interrupt_char.c
    runtime/mpirq.c
    runtime/pyexec.c
    runtime/stdout_helpers.c
    runtime/sys_stdio_mphal.c
    timeutils/timeutils.c
)
list(TRANSFORM MICROPY_SOURCE_SHARED PREPEND ${MICROPY_DIR}/shared/)

set(MICROPY_SOURCE_DRIVERS
    bus/softspi.c
)
list(TRANSFORM MICROPY_SOURCE_DRIVERS PREPEND ${MICROPY_DIR}/drivers/)

set(MICROPY_QSTRDEFS_PORT
    ${UPSTREAM_PORT}/qstrdefsport.h
)

if (CONFIG_MICROPY_VFS_FAT)

list(APPEND MICROPY_SOURCE_LIB
    oofatfs/ff.c
    oofatfs/ffunicode.c
)

endif()

if (CONFIG_MICROPY_VFS_LFS1)

list(APPEND MICROPY_SOURCE_LIB
    littlefs/lfs1.c
    littlefs/lfs1_util.c
)

endif()

if (CONFIG_MICROPY_VFS_LFS2)

list(APPEND MICROPY_SOURCE_LIB
    littlefs/lfs2.c
    littlefs/lfs2_util.c
)

endif()

list(TRANSFORM MICROPY_SOURCE_LIB PREPEND ${MICROPY_DIR}/lib/)

set(MICROPY_SOURCE_QSTR
    ${MICROPY_SOURCE_PY}
    ${MICROPY_SOURCE_EXTMOD}
    ${MICROPY_SOURCE_SHARED}
    ${MICROPY_SOURCE_DRIVERS}
    ${MICROPY_SOURCE_LIB}
    ${MICROPY_SOURCE_PORT}
    ${MICROPY_SOURCE_USERMOD}
)

zephyr_get_include_directories_for_lang(C includes)
zephyr_get_system_include_directories_for_lang(C system_includes)
zephyr_get_compile_definitions_for_lang(C definitions)
zephyr_get_compile_options_for_lang(C options)

set(MICROPY_CPP_FLAGS_EXTRA ${includes} ${system_includes} ${definitions} ${options})

zephyr_library_named(${MICROPY_TARGET})

zephyr_library_include_directories(
    ${MICROPY_PORT_DIR}
    ${UPSTREAM_PORT}
    ${MICROPY_INC_CORE}
    ${CMAKE_CURRENT_BINARY_DIR}
    ${MICROPY_INC_USERMOD}
)

zephyr_library_compile_options(
    -std=gnu99 -fomit-frame-pointer
)

zephyr_library_compile_definitions(
    NDEBUG
    MP_CONFIGFILE=<${CONFIG_MICROPY_CONFIGFILE}>
    MICROPY_HEAP_SIZE=${CONFIG_MICROPY_HEAP_SIZE}
    FFCONF_H=\"${MICROPY_OOFATFS_DIR}/ffconf.h\"
    MICROPY_VFS_FAT=$<BOOL:${CONFIG_MICROPY_VFS_FAT}>
    MICROPY_VFS_LFS1=$<BOOL:${CONFIG_MICROPY_VFS_LFS1}>
    MICROPY_VFS_LFS2=$<BOOL:${CONFIG_MICROPY_VFS_LFS2}>
)

zephyr_library_sources(${MICROPY_SOURCE_QSTR})
zephyr_library_link_libraries(kernel)

include(${SEEED_ROOT}/cmake/micropython/qstr.cmake)

set(SEEED_BUILD_PROFILE "${BOARD}" CACHE STRING "Firmware build profile")
add_custom_target(seeed_build_info ALL
    COMMAND ${Python3_EXECUTABLE} ${SEEED_ROOT}/tools/micropython/build_info.py
        ${CMAKE_BINARY_DIR}/zephyr/build-info.json "${SEEED_BUILD_PROFILE}"
    BYPRODUCTS ${CMAKE_BINARY_DIR}/zephyr/build-info.json
    VERBATIM
)

add_dependencies(BUILD_VERSION_HEADER zephyr_generated_headers)
add_dependencies(${MICROPY_TARGET} zephyr_generated_headers)

target_sources(app PRIVATE
    ${UPSTREAM_PORT}/src/zephyr_start.c
    ${UPSTREAM_PORT}/src/zephyr_getchar.c
)
if(CONFIG_USB_DEVICE_STACK_NEXT AND NOT CONFIG_CDC_ACM_SERIAL_INITIALIZE_AT_BOOT)
    target_sources(app PRIVATE ${UPSTREAM_PORT}/src/usbd.c)
endif()

target_link_libraries(app PRIVATE ${MICROPY_TARGET})
