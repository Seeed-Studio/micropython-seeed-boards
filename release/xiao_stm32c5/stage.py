"""Keep the STM32C5 release notes and legacy checksum file alongside the ZIP manifest."""

import hashlib
from pathlib import Path
import shutil
import sys


def stage_files(stage, version):
    source = Path(__file__).resolve().parent
    shutil.copyfile(source.parents[1] / "LICENSE", stage / "LICENSE")
    notes = (source / "RELEASE_NOTES.md").read_text(encoding="utf-8")
    (stage / "RELEASE_NOTES.md").write_text(
        notes.replace("{{VERSION}}", version), encoding="utf-8", newline="\n"
    )

    files = [*stage.glob("firmware/*.uf2"), *sorted(stage.glob("tests/*.py"))]
    with (stage / "firmware/SHA256SUMS.txt").open("w", encoding="utf-8", newline="\n") as out:
        for path in files:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            out.write(f"{digest}  {path.relative_to(stage).as_posix()}\n")


if __name__ == "__main__":
    stage_files(Path(sys.argv[1]), sys.argv[2])
