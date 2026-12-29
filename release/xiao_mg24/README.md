# XIAO MG24 MicroPython firmware

Extract the complete ZIP. Connect a compatible SWD probe to the XIAO MG24
and connect the probe to the computer. Disconnect any other probes.

Install Python 3 and pyOCD before going offline.
The board-specific device pack is included under `tools/`.
Run these commands from the extracted directory, using `python3` on systems
where `python` is unavailable.

```sh
python -m pip install pyocd
python flash/xiao_mg24_flash.py --no-install
```

The helper selects `firmware/xiao_mg24.hex` automatically.
Use `--dry-run` to inspect the selected firmware and pack without writing to the board.
After programming, reset the board and check for the MicroPython prompt
on the board's serial console.
