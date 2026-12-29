"""Build one board's delivery ZIP from a directory of compiled firmware."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

COMMON = Path(__file__).resolve().parent
RELEASE = COMMON.parent
ROOT = RELEASE.parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def copy(source, target):
    if not source.is_file() or not source.stat().st_size:
        raise ValueError(f"Missing or empty input: {source}")
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.suffix == ".sh":
        # Windows checkouts may have CRLF even when the archive targets Linux.
        target.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))
        target.chmod(0o755)
    else:
        shutil.copyfile(source, target)


def dependency(spec, cache):
    """Only use pinned downloads. Verify cached files on every build too."""
    url = spec["url"]
    path = cache / url.rsplit("/", 1)[-1]
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache) as temp:
            download = Path(temp) / path.name
            subprocess.run(
                ["curl", "--fail", "--location", "--silent", "--show-error",
                 "--retry", "3", "--retry-all-errors", "--connect-timeout", "30",
                 "--speed-limit", "1024", "--speed-time", "60", "--max-time", "900",
                 "--output", str(download), url],
                check=True,
            )
            if sha256(download) != spec["sha256"]:
                raise ValueError(f"SHA-256 mismatch for {url}")
            download.replace(path)
    elif sha256(path) != spec["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {path}. Remove it and retry.")
    return path


def bundle_nrfutil(tools, cache):
    """Reproduce the Windows installation layout expected by the DFU launchers."""
    root = tools / "nrfutil"
    home = root / "home"
    for name, spec in read_json(COMMON / "nrfutil.json").items():
        archive = dependency(spec, cache)
        package = f"{name}-x86_64-pc-windows-msvc"
        with tempfile.TemporaryDirectory() as tmp, tarfile.open(archive) as tar:
            tar.extractall(tmp, filter="data")
            source = Path(tmp) / f"{package}-{spec['version']}"
            shutil.copytree(source / "data", home, dirs_exist_ok=True)
            for filename in ("files", "manifest.json"):
                copy(source / filename, home / "installed" / package / filename)
        if not (home / "bin" / f"{name}.exe").stat().st_size:
            raise ValueError(f"Empty {name} executable")
    copy(home / "bin/nrfutil.exe", root / "nrfutil.exe")


def assemble(board, version, firmware, stage, cache):
    source = RELEASE / board
    config = read_json(source / "package.json")
    copy(source / "README.md", stage / "README.md")
    if not config["firmware"]:
        raise ValueError(f"No firmware declared for {board}")
    for src, dest in config["firmware"].items():
        copy(firmware / src, stage / "firmware" / dest)

    flash = source / "flash"
    for name in config.get("flash", []):
        copy(flash / name, stage / "flash" / name)

    tests = stage / config.get("test_dir", "test")
    for name in config.get("tests", []):
        copy(ROOT / "example" / board / name, tests / name)
    if (source / "test/README.md").exists():
        copy(source / "test/README.md", tests / "README.md")

    for spec in config.get("dependencies", []):
        tool = dependency(spec, cache)
        copy(tool, stage / "tools" / tool.name)
    for group in config.get("tool_groups", []):
        for spec in read_json(flash / f"{group}.json").values():
            archive = dependency(spec, cache)
            copy(archive, stage / "tools" / group / archive.name)
    if config.get("nrfutil"):
        bundle_nrfutil(stage / "tools", cache)

    # Board-specific additions run before the shared checksums and ZIP verification.
    hook = source / "stage.py"
    if hook.is_file():
        subprocess.run([sys.executable, str(hook), str(stage.resolve()), version], check=True)


def checksums(stage):
    return {p.relative_to(stage).as_posix(): sha256(p)
            for p in sorted(stage.rglob("*")) if p.is_file()}


def build(board, version, firmware, output, cache):
    if not re.fullmatch(r"xiao_[a-z0-9_]+", board):
        raise ValueError("Invalid board identifier")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", version):
        raise ValueError("Invalid version")
    output.mkdir(parents=True, exist_ok=True)
    name = f"{board.replace('_', '-')}-micropython-{version}.zip"
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        stage = Path(tmp) / "package"
        assemble(board, version, firmware, stage, cache)
        hashes = checksums(stage)
        manifest = "".join(f"{digest}  {path}\n" for path, digest in hashes.items())
        (stage / "SHA256SUMS").write_text(manifest, encoding="utf-8", newline="\n")
        archive = Path(tmp) / name
        with ZipFile(archive, "w", ZIP_DEFLATED) as z:
            for path in [*hashes, "SHA256SUMS"]:
                z.write(stage / path, path)
        with ZipFile(archive) as z:
            extracted = Path(tmp) / "verify"
            z.extractall(extracted)
            if checksums(extracted) != {**hashes, "SHA256SUMS": sha256(stage / "SHA256SUMS")}:
                raise ValueError("Archive verification failed")
        return archive.replace(output / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", choices=sorted(p.parent.name for p in RELEASE.glob("xiao_*/package.json")))
    parser.add_argument("version")
    parser.add_argument("firmware", type=Path, help="Directory containing the board's build outputs")
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--cache", type=Path, default=ROOT / "dist/dependencies")
    args = parser.parse_args()
    print(build(args.board, args.version, args.firmware, args.output, args.cache))
