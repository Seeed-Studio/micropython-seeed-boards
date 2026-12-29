"""Write firmware provenance next to the build outputs."""

import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]


def revision(directory):
    return subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=directory, text=True
    ).strip()


if __name__ == "__main__":
    output, profile = sys.argv[1:]
    info = {
        "profile": profile,
        "repository_commit": revision(ROOT),
        "micropython_commit": revision(ROOT / "lib/micropython"),
    }
    Path(output).write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
