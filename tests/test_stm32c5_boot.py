"""Exercise the frozen startup code against simulated flash and VFS calls."""

from pathlib import Path
import unittest
from unittest.mock import Mock, mock_open, patch


BOOT = Path(__file__).resolve().parents[1] / "ports/zephyr/modules/_boot.py"


class StorageBoot(unittest.TestCase):
    def boot(self, *, erased=None, mounted=False, version=None):
        self.vfs = Mock()
        self.os = Mock()
        self.sys = Mock(path=[])
        flash = Mock(areas={"storage": (7, 8192)}, storage_block_size=4096)
        self.device = flash.return_value
        if erased is None:
            del self.device.is_erased
        else:
            self.device.is_erased.return_value = erased
        self.vfs.mount.side_effect = [None] if mounted else [OSError(), None]
        modules = dict(os=self.os, sys=self.sys, vfs=self.vfs, zephyr=Mock(FlashArea=flash))
        marker = mock_open(read_data=version or "")
        if version is None:
            marker.side_effect = [OSError(), marker.return_value]
        with patch.dict("sys.modules", modules):
            exec(compile(BOOT.read_bytes(), str(BOOT), "exec"), {"open": marker})
        flash.assert_called_once_with(7, 4096)

    def test_blank_partition(self):
        self.boot(erased=True)
        self.vfs.VfsLfs2.mkfs.assert_called_once_with(self.device)
        self.assertEqual(self.vfs.mount.call_count, 2)
        self.os.chdir.assert_called_once_with("/flash")
        self.assertEqual(self.sys.path, ["/flash/lib"])

    def test_failed_mount_preserves_nonempty_or_unreadable_media(self):
        for erased in (False, None):
            with self.subTest(erased=erased):
                self.boot(erased=erased)
                self.vfs.VfsLfs2.mkfs.assert_not_called()
                self.os.chdir.assert_not_called()
                self.os.remove.assert_not_called()

    def test_missing_marker_does_not_erase_mounted_filesystem(self):
        self.boot(mounted=True)
        self.vfs.VfsLfs2.mkfs.assert_not_called()
        self.os.remove.assert_not_called()

    def test_upgrade_cleans_stale_copies_without_formatting(self):
        self.boot(mounted=True, version="0.1.0")
        self.vfs.VfsLfs2.mkfs.assert_not_called()
        self.os.remove.assert_any_call("/flash/boards/xiao_stm32c5.py")
