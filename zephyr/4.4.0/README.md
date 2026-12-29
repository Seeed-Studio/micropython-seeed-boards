# STM32C5 drivers for Zephyr v4.4.0

The files in `drivers/` start from the matching paths in Zephyr v4.4.0
and incorporate the four changes recorded in the Seeed repository at
`e6d8f0f:zephyr/patches/zephyr-4.4.0`. See [LICENSE](LICENSE) for Apache 2.0.

| Files | Change and provenance |
| --- | --- |
| `usb/udc/udc_stm32.c` | 0001, USB DRD HAL2 support from zephyrproject-rtos/zephyr PR #105957 |
| `flash/flash_stm32_xspi.c` and `.h` | 0002 and 0003, STM32 XSPI HAL2 support from the Seeed backport |
| `adc/adc_stm32.c` | 0004, ADC PCSEL preselection from cumin777/platform-seeedboards commit f24a031 |

The STM32C5 application includes [stm32c5.cmake](stm32c5.cmake) to replace
one source per enabled driver in its existing Zephyr target. The XSPI driver
includes its local header. Other boards keep their SDK drivers.

On a Zephyr upgrade, compare each driver to the new tag. Remove each local
replacement once the SDK provides the needed behavior. Update the build
script version check, workflow pin and source verification together. Test
USB enumeration, external flash persistence and ADC sampling on hardware.
