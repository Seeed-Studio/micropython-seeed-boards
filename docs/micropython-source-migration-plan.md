# MicroPython 定制源码迁移与验收

主仓库基线为 `dev` 的 `e6d8f0f5ba6a6f2ac2485d60c37611148ab284da`。所有板卡使用该基线记录的 MicroPython v1.27.0 子模块 `78ff170de9e32c79db6e64d3e33d2bd60002bdcd`。STM32C5 也使用这个版本，原脚本临时检出的 `9939565d50acfcd68429e86b6276a590197db951` 仅用于历史比对。

## 源码归属

从仓库根目录执行以下命令即可查阅原始改动。旧文件保存在 Git 历史中，构建无需恢复它们。

```sh
git ls-tree -r --name-only e6d8f0f -- micropython/patches zephyr/patches
git show e6d8f0f:micropython/patches/0001-stm32c5-storage-recovery.patch
```

| 基线中的改动 | 当前维护位置 |
| --- | --- |
| v1.27.0 / 0001 Zephyr 运行时 | `ports/zephyr/` 的 CMakeLists.txt、mpconfigport.h、modmachine.c、modtime.c、modzsensor.c 和 modbluetooth_zephyr.c |
| v1.27.0 / 0002 RA USB LDO | `ports/renesas-ra/main.c` 和 `mphalport.h` |
| v1.27.0 / 0003 Windows qstr | `cmake/micropython/qstr.cmake`、`qstr.mk` 和 `tools/micropython/makeqstrpp.py` |
| STM32C5 / 0001 存储与构建兼容 | `ports/zephyr/` 的 Kconfig、main.c、zephyr_storage.c、modules/_boot.py、machine_pwm.c 和蓝牙适配。复用上面的构建规则和 `boards/micropython/boards` 下的板卡模块 |
| STM32C5 / 0002 时间与 RTC | `ports/zephyr/modmachine.c`、`modtime.c` 和 `mpconfigport.h` |
| Zephyr 4.4.0 / 0001 至 0004 | [STM32C5 驱动来源与升级检查](../zephyr/4.4.0/README.md) |

[Zephyr 入口](../ports/zephyr/CMakeLists.txt) 复用上游 core、extmod、通用库、默认配置、DTS 绑定和未改动的 port 源码。主仓库直接编译 main.c、modbluetooth_zephyr.c、modzsensor.c 和 zephyr_storage.c。extmod 通过主仓库的 mpconfigport.h 包含 modmachine.c、modtime.c 和 machine_pwm.c。这三个文件只随对应的 extmod 编译。板级配置和 `USER_C_MODULES` 继续选择 `src/cmodules` 下的模块。

nRF54LM20A/B 的 manifest 复用上游启动模块。STM32C5 单独冻结本仓库的 `_boot.py`，从 `FlashArea.areas["storage"]` 取得分区。挂载失败时，只有启用了 `CONFIG_MICROPY_FORMAT_EMPTY_STORAGE` 且整个分区均读为 0xff 才创建 LittleFS2。读取失败或分区有数据时保留原状。已挂载的存储缺少版本标记时只补写标记。版本发生变化时清理清单内旧的冻结模块副本，保留用户脚本。

[RA 入口](../ports/renesas-ra/Makefile) 默认构建 XIAO RA4M1。Make 在本地查找 main.c 和 mphalport.h，再从上游查找其余 port 文件。主仓库 qstr 规则接管上游 py.mk 的预处理目标，GNU Make 会提示该配方被覆盖。两个入口都默认将 mpy-cross 放在各自构建目录内，也支持指定环境变量 `MICROPY_MPYCROSS`。

## 构建与验证

在干净的 checkout 中执行 `git submodule update --init --recursive`。按 [README](../README.md) 和对应的 [工作流](../.github/workflows) 准备工具链。Zephyr 应用路径为 `ports/zephyr`。nRF54LM20A V2 使用 `-DSEEED_BUILD_PROFILE=xiao_nrf54lm20a_v2` 区分硬件版本。签名验证用的临时密钥仅用于构建测试。

```sh
make -C ports/renesas-ra -j4
python tools/micropython/verify_build.py ports/renesas-ra/build-xiao_ra4m1

# 在已激活的 Zephyr 4.4.0 环境中执行
bash tools/xiao_stm32c5/build.sh
python tools/micropython/verify_build.py build/xiao_stm32c5
git -C lib/micropython status --short
```

对其他板卡，将验证命令最后一个参数换成应用构建目录。sysbuild 需进入应用子目录，例如 `build_nrf54l15/zephyr`。建议在全新构建后运行验证，RA 增量构建的 `qstr.i.last` 只含变动的源文件。脚本检查源码选择、qstr、模块注册、链接 map 和子模块状态。固件旁的 `build-info.json` 记录 `repository_commit`、`micropython_commit` 和 `profile`，CI 将其随固件归档。发布包布局保持不变。

Windows 和 Linux 可使用 Python、GCC、CMake 和 Ninja 独立检查 qstr 生成和启动逻辑。

```sh
cmake -S tests/qstr -B "build/qstr test" -G Ninja -DCMAKE_C_COMPILER=gcc
cmake --build "build/qstr test"
python -m unittest discover -s tests -v
python -m unittest discover -s release/common -v
```

## 实机验收

- 各板卡确认 USB 枚举、REPL、软重启和用户脚本启动。RA4M1 需断电重连验证 USB LDO 初始化。
- STM32C5 用测试设备分别检查全空分区首次挂载、已有文件重启保存、无版本标记和升级清理。检查挂载失败时非空分区保持原状。
- 根据各板卡支持的功能运行 [example](../example) 中的测试，核对 RTC、time.localtime、PWM、蓝牙、ADC、PDM 和双节点 CAN 收发。主机端检查仅能确认编译、注册和模拟启动行为。
