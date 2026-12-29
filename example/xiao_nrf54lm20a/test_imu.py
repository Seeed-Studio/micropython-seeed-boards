"""Dynamic onboard-IMU test for the XIAO nRF54LM20A (works on mixed stock).

The last 20a V1 production batches ship the LSM6DSV16X instead of the
LSM6DS3TR-C. The two parts share the I2C address (0x6A) and the 14-byte
read layout from 0x20 (temperature, gyro, accelerometer); only the
WHO_AM_I value and the CTRL1/CTRL2 bit encoding differ, so the part is
identified at runtime and only the init writes branch.

Run from the MicroPython REPL:

    import test_imu
    test_imu.main()
"""

import time

from boards.xiao import XiaoI2C

IMU_BUS = "i2c1"           # I2C30, P0.08/P0.07
IMU_ADDRESS = 0x6A
IMU_WHO_AM_I = 0x0F


def _read_i16(data, offset):
    raw = data[offset] | (data[offset + 1] << 8)
    return raw - 65536 if raw >= 32768 else raw


def detect(bus):
    """Return (name, ctrl1_2_value) for the part actually on the board."""
    who = bus.readfrom_mem(IMU_ADDRESS, IMU_WHO_AM_I, 1)[0]
    if who == 0x70:
        # LSM6DSV16X CTRL1/CTRL2: [6:4] OP_MODE (000 = high-performance),
        # [3:0] ODR (0110 = 120 Hz); full-scale bits live in CTRL6/CTRL8.
        return "LSM6DSV16X", 0x06
    if who == 0x6A:
        # LSM6DS3TR-C CTRL1/CTRL2: [7:4] ODR (0110 = 208 Hz), [3:2] FS.
        return "LSM6DS3TR-C", 0x60
    return None, who


def main():
    bus = XiaoI2C(IMU_BUS)
    if IMU_ADDRESS not in bus.scan():
        print("[IMU] FAIL: no device at 0x6A (power or bus issue)")
        return
    name, ctrl = detect(bus)
    if name is None:
        print("[IMU] FAIL: unknown WHO_AM_I=0x{0:02x}".format(ctrl))
        return
    bus.writeto_mem(IMU_ADDRESS, 0x10, bytes([ctrl]))
    bus.writeto_mem(IMU_ADDRESS, 0x11, bytes([ctrl]))
    time.sleep_ms(20)
    # 14-byte burst from 0x20: temperature, gyro, accelerometer; identical
    # register layout on both parts. Temperature: 256 LSB/degC, 0 LSB at
    # 25 degC (both datasheets agree on the coefficients).
    data = bus.readfrom_mem(IMU_ADDRESS, 0x20, 14)
    temp = _read_i16(data, 0) / 256.0 + 25.0
    gyro = [_read_i16(data, 2 + 2 * i) for i in range(3)]
    accel = [_read_i16(data, 8 + 2 * i) for i in range(3)]
    print("[IMU] PASS {0}: temp={1:.2f}C gyro_raw={2} accel_raw={3}".format(
        name, temp, gyro, accel))
