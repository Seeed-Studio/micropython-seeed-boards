# XIAO nRF52840 MicroPython firmware

1. Extract the ZIP and connect the board with a USB data cable.
2. Press Reset twice to enter the UF2 bootloader. Wait for the USB drive to appear.
3. Copy `firmware/xiao_nrf52840.uf2` to that drive. The board should reboot.
4. Open the board's serial port and press Enter to check for the MicroPython prompt.

Flashing works offline with the UF2 bootloader. No host flasher is required.
