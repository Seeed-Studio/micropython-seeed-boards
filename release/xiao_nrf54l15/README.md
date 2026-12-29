# XIAO nRF54L15 MicroPython firmware

Extract the complete ZIP. Connect a compatible SWD probe to the XIAO nRF54L15
and connect the probe to the computer. Disconnect any other probes.

**Back up the board first. The default flashing operation erases the chip.**

Install Python 3 and pyOCD with IntelHex before going offline.
Run these commands from the extracted directory, using `python3` on systems
where `python` is unavailable.

```sh
python -m pip install pyocd intelhex
python flash/xiao_nrf54l15_flash.py
```

The helper selects `firmware/xiao_nrf54l15.hex` automatically.
Use `--probe <id>` to select a specific probe.
After programming, reset the board and check for the MicroPython prompt
on the board's serial console.
