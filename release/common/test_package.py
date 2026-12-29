"""Offline checks for board packaging. Run with unittest discover -s release/common."""

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import package


class PackagingTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.output = self.root / "dist"
        self.cache = self.root / "cache"

    def build(self, board):
        return package.build(board, "v1.2.3", self.root, self.output, self.cache)

    def test_uf2_only_and_no_unrelated_files(self):
        (self.root / "zephyr.uf2").write_bytes(b"UF2")
        (self.root / "other.hex").write_bytes(b"unrelated")
        with ZipFile(self.build("xiao_nrf52840")) as archive:
            self.assertEqual(set(archive.namelist()), {
                "README.md", "firmware/xiao_nrf52840.uf2", "SHA256SUMS",
            })
            for line in archive.read("SHA256SUMS").decode().splitlines():
                digest, name = line.split("  ")
                self.assertEqual(digest, hashlib.sha256(archive.read(name)).hexdigest())

    def test_stm32c5_preserves_examples_and_version(self):
        (self.root / "micropython-xiao-stm32c5.uf2").write_bytes(b"UF2")
        with ZipFile(self.build("xiao_stm32c5")) as archive:
            self.assertIn(b"v1.2.3", archive.read("RELEASE_NOTES.md"))
            self.assertIn("LICENSE", archive.namelist())
            self.assertIn(b"tests/can_interconnect.py", archive.read("firmware/SHA256SUMS.txt"))
            self.assertIn("tests/can_interconnect.py", archive.namelist())
            self.assertIn("tests/xiao_stm32c5_full_test.py", archive.namelist())

    def test_validation_images_cannot_replace_missing_production_files(self):
        for name in ("zephyr.elf", "zephyr.bin", "zephyr.signed.bin"):
            (self.root / name).write_bytes(b"validation")
        for board in ("xiao_nrf54lm20a_v2", "xiao_nrf54lm20b"):
            with self.assertRaisesRegex(ValueError, "zephyr.signed.hex"):
                self.build(board)
        self.assertFalse(list(self.output.glob("*.zip")))

    def test_pack_paths_after_extraction(self):
        for board in ("xiao_mg24", "xiao_ra4m1"):
            manifest = package.read_json(package.RELEASE / board / "package.json")
            (self.root / next(iter(manifest["firmware"]))).write_bytes(b"image")
            pack = self.root / manifest["dependencies"][0]["url"].split("/")[-1]
            pack.write_bytes(b"device pack")
            target = self.root / "unpacked boards" / board
            with patch.object(package, "dependency", return_value=pack):
                with ZipFile(self.build(board)) as archive:
                    archive.extractall(target)
            command = [sys.executable, str(target / "flash" / f"{board}_flash.py"),
                       "--dry-run", "--no-install"]
            result = subprocess.run(command, cwd=self.root, capture_output=True,
                                    text=True, check=True)
            self.assertIn(str(target / "tools" / pack.name), result.stdout)
            self.assertIn(str(target / "firmware" / f"{board}.hex"), result.stdout)

    def test_reject_bad_download_and_corrupt_cache(self):
        spec = {"url": "https://example.invalid/tool.pack",
                "sha256": hashlib.sha256(b"correct").hexdigest()}

        def download(command, check):
            Path(command[command.index("--output") + 1]).write_bytes(b"truncated")

        with patch.object(subprocess, "run", side_effect=download):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                package.dependency(spec, self.cache)
        cached = self.cache / "tool.pack"
        self.assertFalse(cached.exists())
        cached.write_bytes(b"correct")
        self.assertEqual(package.dependency(spec, self.cache), cached)
        cached.write_bytes(b"corrupt")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            package.dependency(spec, self.cache)
