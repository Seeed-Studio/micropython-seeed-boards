#!/usr/bin/env bash
# Build the XIAO STM32C5 MicroPython image and its UF2 package.
set -euo pipefail

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
PYTHON=${PYTHON:-python3}
WEST=${WEST:-west}
ZEPHYR_BASE=${ZEPHYR_BASE:-"$HOME/zephyrproject/zephyr"}
BUILD_DIR=${BUILD_DIR:-"$ROOT/build/xiao_stm32c5"}

if [[ ! -d "$ZEPHYR_BASE" ]]; then
    echo "error: ZEPHYR_BASE does not exist: $ZEPHYR_BASE" >&2
    exit 2
fi

if [[ ! -f "$ZEPHYR_BASE/VERSION" ]]; then
    echo "error: ZEPHYR_BASE does not contain a Zephyr VERSION file: $ZEPHYR_BASE" >&2
    exit 2
fi

if ! command -v "$WEST" >/dev/null 2>&1; then
    echo "error: west was not found; activate the Zephyr Python environment first" >&2
    exit 2
fi

zephyr_version=$(sed -n \
    -e 's/^VERSION_MAJOR[[:space:]]*=[[:space:]]*//p' \
    -e 's/^VERSION_MINOR[[:space:]]*=[[:space:]]*//p' \
    -e 's/^PATCHLEVEL[[:space:]]*=[[:space:]]*//p' \
    "$ZEPHYR_BASE/VERSION" | paste -sd. -)
if [[ "$zephyr_version" != "4.4.0" ]]; then
    echo "error: this board requires Zephyr 4.4.0, found ${zephyr_version:-unknown} at $ZEPHYR_BASE" >&2
    exit 2
fi

export ZEPHYR_BASE

if [[ -z "${ZEPHYR_TOOLCHAIN_VARIANT:-}" ]] && command -v arm-none-eabi-gcc >/dev/null 2>&1; then
    export ZEPHYR_TOOLCHAIN_VARIANT=gnuarmemb
    toolchain_bin=$(command -v arm-none-eabi-gcc)
    export GNUARMEMB_TOOLCHAIN_PATH="${GNUARMEMB_TOOLCHAIN_PATH:-$(dirname "$(dirname "$toolchain_bin")")}"
fi

"$WEST" build \
    --build-dir "$BUILD_DIR" \
    "$ROOT/ports/zephyr" \
    --pristine \
    --board xiao_stm32c5 \
    -- \
    -DBOARD_ROOT="$ROOT" \
    -DEXTRA_CONF_FILE="$ROOT/config/xiao_stm32c5/xiao_stm32c5.conf" \
    -DEXTRA_DTC_OVERLAY_FILE="$ROOT/config/xiao_stm32c5/xiao_stm32c5.overlay" \
    -DUSER_C_MODULES="$ROOT/src/cmodules/modadc;$ROOT/src/cmodules/modrtc;$ROOT/src/cmodules/modcan"

BIN="$BUILD_DIR/zephyr/zephyr.bin"
UF2="$BUILD_DIR/zephyr/micropython-xiao-stm32c5.uf2"
if [[ ! -f "$BIN" ]]; then
    echo "error: expected build output is missing: $BIN" >&2
    exit 1
fi

"$PYTHON" "$ROOT/tools/uf2conv.py" \
    --input "$BIN" \
    --output "$UF2" \
    --base 0x08008000 \
    --family-id 0x00C5C5C5

echo "Build complete:"
echo "  ELF: $BUILD_DIR/zephyr/zephyr.elf"
echo "  BIN: $BIN"
echo "  HEX: $BUILD_DIR/zephyr/zephyr.hex"
echo "  UF2: $UF2"
