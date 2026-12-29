# XIAO nRF54LM20A V1 MicroPython firmware

Use this package only on **V1** hardware. V2 uses a separate USB DFU package.
Back up your data first. The OpenOCD helper performs a mass erase.

1. Extract the complete ZIP and connect a CMSIS-DAP probe over SWD.
2. Install Python 3.12 or newer before going offline.
3. From the extracted directory, run
   `python flash/xiao_nrf54lm20a_flash.py --install-openocd` (use `python3`
   on Linux or macOS). On Windows you can also run `flash/flash.bat`.
   The helper can install OpenOCD from the local archives in `tools/openocd/`.
4. Check that verification succeeds, then open the board's serial console.

The image is `firmware/xiao_nrf54lm20a.hex`. To check the onboard IMU,
copy `test/test_imu.py` to the board and run `import test_imu` followed by
`test_imu.main()` in the MicroPython REPL.
