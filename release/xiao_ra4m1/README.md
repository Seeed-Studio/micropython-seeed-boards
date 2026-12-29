# XIAO RA4M1 MicroPython firmware

Extract the complete ZIP. Connect a compatible SWD probe to the XIAO RA4M1
and connect the probe to the computer. Disconnect any other probes.

**Back up the board first. The default flashing operation erases the chip.**

Install Python 3 and pyOCD before going offline.
The board-specific device pack is included under `tools/`.
Run these commands from the extracted directory, using `python3` on systems
where `python` is unavailable.

```sh
python -m pip install pyocd
python flash/xiao_ra4m1_flash.py --no-install
```

The helper selects `firmware/xiao_ra4m1.hex` automatically.
Use `--dry-run` to inspect the selected firmware and pack without writing to the board.
Use `--no-erase` to skip the separate chip erase step.
After programming, reset the board and check for the MicroPython prompt
on the board's serial console.
