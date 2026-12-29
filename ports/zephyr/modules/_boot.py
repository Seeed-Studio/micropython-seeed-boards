# Frozen STM32C5 startup. The port calls this once before boot.py/main.py.
import os
import sys
import vfs
from zephyr import FlashArea

# -- Firmware version --
# Bump this when frozen modules change so devices detect the upgrade.
_FW_VERSION = "0.2.0"

# Paths on the LittleFS filesystem that mirror frozen modules.
_FROZEN_FILES = (
    "_boot.py",
    "xiao_stm32c5_full_test.py",
    "boards/xiao.py",
    "boards/xiao_stm32c5.py",
)

_MARKER = "/flash/.fw_version"


def _read_marker():
    try:
        with open(_MARKER) as f:
            return f.read().strip()
    except OSError:
        return None


def _write_marker():
    try:
        with open(_MARKER, "w") as f:
            f.write(_FW_VERSION)
    except OSError:
        pass


def _cleanup():
    """Delete filesystem copies of frozen modules so imports resolve
    to the (updated) frozen versions compiled into the firmware."""
    removed = 0
    for name in _FROZEN_FILES:
        path = "/flash/" + name
        try:
            os.remove(path)
            removed += 1
        except OSError:
            pass
    # Prune empty directories left behind.
    for d in ("boards",):
        try:
            os.rmdir("/flash/" + d)
        except OSError:
            pass
    if removed:
        print("boot: cleaned {0} stale frozen-module copy(ies)".format(removed))


def _mount():
    area, size = FlashArea.areas["storage"]
    bdev = FlashArea(area, getattr(FlashArea, "storage_block_size", size))
    try:
        vfs.mount(bdev, "/flash")
    except OSError:
        # The port exposes is_erased only when first-boot format is enabled.
        if not hasattr(bdev, "is_erased") or not bdev.is_erased():
            print("MicroPython: storage mount failed, partition left unchanged")
            return
        vfs.VfsLfs2.mkfs(bdev)
        vfs.mount(bdev, "/flash")
    os.chdir("/flash")
    sys.path.append("/flash/lib")
    previous = _read_marker()
    if previous != _FW_VERSION:
        if previous is not None:
            _cleanup()
        _write_marker()


_mount()
del _mount, _read_marker, _write_marker, _cleanup, _FW_VERSION, _FROZEN_FILES, _MARKER
del os, sys, vfs, FlashArea
