"""Check the actual firmware inputs, generated registrations and link map."""

import json
import mmap
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
MP = ROOT / "lib/micropython"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def verify_zephyr(build, profile, scan):
    sources = [Path(entry["file"]) for entry in json.loads(
        (build / "compile_commands.json").read_text(encoding="utf-8")
    )]
    qstr_inputs = (build / "qstr.sources").read_text(encoding="utf-8").splitlines()
    link_map = (build / "zephyr/zephyr.map").read_text(encoding="utf-8")
    port = Path("ports/zephyr")
    for name in ("main.c", "modbluetooth_zephyr.c", "modzsensor.c", "zephyr_storage.c"):
        local = ROOT / port / name
        require(sources.count(local) == 1 and MP / port / name not in sources,
                f"Expected only {local} in the compiler inputs")
        require(qstr_inputs.count(local.as_posix()) == 1, f"Missing or duplicate qstr input: {local}")

    for name in ("mpconfigport.h", "modmachine.c", "modtime.c", "machine_pwm.c"):
        local = ROOT / port / name
        require(local not in sources, f"Must only be included by the core: {local}")
        require(scan.find(local.as_posix().encode()) >= 0, f"Missing from qstr scan: {local}")
        require(scan.find((MP / port / name).as_posix().encode()) < 0, f"Upstream {name} selected")

    modules = []
    if profile.startswith("xiao_nrf54"):
        modules = ["ADC", "LowPWR", "PDM", "RTC"]
    elif profile == "xiao_mg24":
        modules = ["ADC", "RTC"]
    elif profile == "xiao_stm32c5":
        modules = ["ADC", "CAN", "RTC"]
        for name in ("udc_stm32.c", "flash_stm32_xspi.c", "adc_stm32.c"):
            matches = [src for src in sources if src.name == name]
            require(len(matches) == 1 and ROOT / "zephyr/4.4.0" in matches[0].parents,
                    f"Incorrect STM32C5 driver selection: {name}")

    qstr = (build / "genhdr/qstrdefs.generated.h").read_text()
    registrations = (build / "genhdr/moduledefs.h").read_text()
    for token in ["GAUGE_VOLTAGE", "localtime", *modules]:
        require(f"MP_QSTR_{token}," in qstr, f"Missing qstr: {token}")
    for mod in modules:
        stem = "mod" + mod.lower()
        src = ROOT / "src/cmodules" / stem / (stem + ".c")
        require(sources.count(src) == 1 and qstr_inputs.count(src.as_posix()) == 1,
                f"Expected one user module input: {src}")
        require(f"MP_QSTR_{mod})" in registrations and f"({stem}.c.obj)" in link_map,
                f"Missing registered or linked module: {mod}")


def verify_ra(build, scan):
    deps = (build / "main.P").read_text()
    require("main.o: main.c" in deps and " mphalport.h" in deps, "RA must use the Seeed port")
    require(scan.find(b"mp_hal_usb_set_vdcen();") >= 0, "USB LDO initialization missing")
    require("/main.o" in (build / "firmware.map").read_text(), "RA main.o missing")
    require((build / "firmware.hex").stat().st_size > 0, "Empty RA firmware")


def main(build):
    info_path = build / "build-info.json"
    if not info_path.exists():
        info_path = build / "zephyr/build-info.json"
    info = json.loads(info_path.read_text())
    for key, repo in (("repository_commit", ROOT), ("micropython_commit", MP)):
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
        require(info[key] == head, f"Stale {key} in {info_path}")
    subprocess.run(["git", "diff", "--exit-code", "--ignore-submodules=none",
                    "HEAD", "--", "lib/micropython"], cwd=ROOT, check=True)
    with (build / "genhdr/qstr.i.last").open("rb") as file:
        with mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ) as scan:
            if info["profile"] == "xiao_ra4m1":
                verify_ra(build, scan)
            else:
                verify_zephyr(build, info["profile"], scan)
    print("Verified", info["profile"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
