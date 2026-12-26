<img src="docs/pebble.svg" width="48" alt="">

# T3 Pebble · T3 小鹅卵石

把柚木派蜥蜴和触摸屏变成一块 T3 Code 掌上助手。忙着做别的事时，不用掏手机。抬手看任务进展，碰到提问就点选答案。任务结束后，把原来的目标和最后的回复放在一起看。突然有了新想法，也能在小屏上发起一个新会话。

[官网与交互试玩](https://tokenpartyhub.github.io/t3-pebble/) · [硬件清单](#硬件清单) · [装配与电池](HARDWARE.md) · [板端接入](#板端运行) · [下载与校验](#下载与校验)

<img src="hardware/images/handheld.jpg" alt="116 mm 转接版正背面概念渲染，屏幕使用模拟数据" width="660">

**独立硬件原型**。与 T3 Code 项目和板卡厂商无隶属关系。Mac 软件、离线演示和 ARM 交叉构建可用，实板显示、触控、音频、电池与外壳配合仍待测试。图为渲染，演示中使用模拟数据。

## 选择使用方式

| 想做什么 | 使用方式 |
| --- | --- |
| 先体验，再决定买什么 | [打开官网试玩](https://tokenpartyhub.github.io/t3-pebble/#demo)。回答示例问题、检查结果，或者写一个新任务。示例只留在网页内存中。 |
| 随手看进展、答题、发起任务 | [掌上助手](COMPANION.md) · 独立的 Python 程序，用 T3 CLI 读取一个项目。默认只读，显式启用发送后逐项确认。可在 Mac 上使用或通过 SSH 驱动小屏。 |
| 只需要听提问提醒 | [极简模式](#极简模式) · 只看匿名数量和编号，用 Mac 窗口或可信局域网单向 UDP，不展示内容。回答仍在电脑上完成。 |

## 掌上助手快速开始

在安装了 T3 CLI 的 Mac 上运行。需要带 Tk 的 Python 3.10 或更新版本。把最后一行改成 T3 已有项目的真实目录。

```sh
git clone https://github.com/tokenpartyhub/t3-pebble.git
cd t3-pebble
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python bridge/panel.py --project "/你的项目目录"
```

在末尾加 `--allow-send` 可在二次确认后回答单个问题或创建新会话。用板子再加 `--ssh pebble`。会话权限沿用 T3 项目默认值，可能执行文件操作并产生费用。详见[接入说明、语音选配和验证边界](COMPANION.md)。

## 极简模式

1. [打开交互试玩](https://tokenpartyhub.github.io/t3-pebble/#demo)，选择「极简提醒」，点小屏里的「知道了」收起提醒。网页只用模拟数据。网页不访问本机 T3，也不需要账号。
2. 在运行 T3 Code 的 Mac 上安装 Xcode 命令行工具和 Python 3。执行以下命令或双击仓库内的 [T3 Pebble.command](T3%20Pebble.command)。首次启动会从源码编译 Mac 窗口。关闭窗口即可停止。

```sh
git clone https://github.com/tokenpartyhub/t3-pebble.git
cd t3-pebble
python3 bridge/t3_pebble.py --once
./"T3 Pebble.command"
```

3. 想只听提示音，运行 `make output/bin/notify.wav && python3 bridge/t3_pebble.py --sound`。终端按 Ctrl+C 停止。Mac 窗口的「状态」页不采集 Mac 资源占用，显示横线。

## 硬件清单

| 先后 | 需要什么 | 下单前确认 |
| --- | --- | --- |
| 已有触屏套件 | 先用原装板屏、USB-C 供电线、可靠的 5 V 电源和可信局域网 | 原固件能显示、能触摸，板端已联网。能传文件就不必另买 TF 卡。 |
| 从零开始 | 柚木派蜥蜴 YuzukiHD-Lizard（全志 V851S）和配套 480 × 800 电容触摸屏 | 先看[百问网硬件与购买页](https://vision.100ask.net/docs/V851S/Describe/)，再查[淘宝](https://item.taobao.com/item.htm?id=692970888824)或 [AliExpress](https://www.aliexpress.com/item/1005005034517794.html)。链接指向板卡渠道。官方资料标记触屏暂未上架，价格、库存和套装内容须问商家。 |
| 桌面试装 | 先印纸样，再按实测尺寸打印有线版、底座和压片 | 确认板型、玻璃尺寸、两根 FPC 方向和插座位置。机壳参数见[装配说明](HARDWARE.md)。 |
| 后续选配 | 匹配功放的喇叭、带保护的 1S 电池组、电源路径管理及 5 V 升压 | 可以先由 Mac 响铃，先用 USB 供电。未确定功放、负载、电芯规格前暂缓购买。 |

给商家发这句话即可核对套件。

> 请确认是柚木派蜥蜴 V851S，是否含适配的 3.1 英寸电容触摸屏和已验证显示、触摸、Wi-Fi 的 Tina 固件？请提供屏背型号、24P 显示和 6P 触摸排线与板子连接的正反面照片、板卡版本及功放是否贴装。设计参考 D310T9362V1。

## 下载与校验

- [三页 A4 纸样](hardware/fit.pdf) 用实际大小打印，核对 50 mm 标尺。
- [三套外壳 ZIP](hardware/downloads/t3-pebble-cases.zip) 包含 STEP、STL、尺寸 JSON 和纸样。先用 `straight/wired-test`。短版转接 PCB 未完成，回弯版限空壳试握。
- [Tina Linux 增量包](hardware/downloads/t3-pebble-rootfs.tar.gz) 内有 ARMv7 静态程序、提示音和可选启动脚本。不要当作整盘镜像刷写。
- [SHA-256](hardware/SHA256SUMS) 可从仓库根目录执行 `(cd hardware && shasum -a 256 -c SHA256SUMS)` 校验。

## 极简模式的独立监控

`T3 本地状态库 → 只读 Python 进程 → 本机管道或单向局域网 UDP → C 界面`

没有改动 T3 Code 的代码、设置、MCP 或启动项。无需安装插件、配置密钥、注册回调或读取聊天消息。[监控程序](bridge/t3_pebble.py) 只依赖 Python 3 标准库。每 2 秒用 SQLite `mode=ro`、`query_only` 和同一只读事务读一次本地投影。默认路径为 `~/.t3/userdata/statev2.sqlite`，也可传 `--db`。这条路径和表结构依赖本机 T3 v0.1.17。升级后若结构改变，程序报告不可用并停止发包，不尝试修库。运行中的 Mac 和板子都要维持连接。

- “工作中”按未删除、未归档的活跃线程去重，包括排队、启动、运行、等待阶段。只覆盖本机环境。工作中的子会话也可能计入。
- “等你回答”只认 `kind=user_input`、`status=pending` 而且没有解决时间的请求。同一会话出现多道问题只算一个待答会话，从工作数中扣除。普通完成、权限请求不会触发提问音。
- 新请求切回会话页并退出软件暗色模式。重复心跳不会重复响，板端相隔不足 2.5 秒的声音合并。重启监控时已存在的待答请求会再提醒。点击“状态”可静音。没有处理硬件休眠唤醒。
- 只发送合计和进程内的匿名编号，编号在监控重启后可能变化。列表每页四项，优先显示待答，最多 32 条，每项计数上限 255。没有会话标题、真实 ID、题目、选项或回复通道。Mac 终端可用 `python3 bridge/t3_pebble.py --once` 查看合计，去掉 `--once` 可以持续监控，加 `--sound` 由 Mac 响铃。
- 线协议为固定 42 字节，依次为 ASCII `T3P1`、两个单字节计数、4 字节大端提醒序号、32 个 1 到 99 的匿名编号。最高位为待答，空位填零。连续 8.5 秒无心跳显示未连接。UDP 只按来源 IP 过滤，不验证加密身份，限可信内网，不能暴露到公网。未填 `PEBBLE_PC` 时不会开启监听端口。

## 板端运行

两种模式共用同一个 ARM 程序。掌上助手完成文件复制后，按 [SSH 接入](COMPANION.md#接到开发板) 启动。下面的前台命令与开机服务供极简模式使用。

基于原有 Tina Linux 的用户空间系统，包含 fbdev 显示、evdev 输入、定时器、设备状态、T3 接收器、提示音和可选开机服务。[根文件系统增量包](hardware/downloads/t3-pebble-rootfs.tar.gz) 包含 ARMv7 静态程序。不含内核、触摸驱动、Wi-Fi 固件或可整盘刷写的 IMG。保留现有可点亮屏和触摸的固件，先用 USB 有线供电。

1. 按[东山派测试屏幕指引](https://vision.100ask.net/docs/V851S/part3/03-8_TinaSDK_SupportDisplayTouchScreen/)确认原屏可用。在板端执行 [probe.sh](system/probe.sh) 查看屏、输入、声卡与播放器。要求 `/dev/fb0` 为 480×800、16/32 位真彩，触摸为 evdev。退出占用画面的演示程序。自动旋转不在本版范围内。
2. 通过现有串口配合 TF 卡或已有文件传输方式，把增量包解压到电脑上的空目录，将其中的 `usr/bin/t3-pebble` 和 `usr/share/t3-pebble/notify.wav` 复制到板子的 `/tmp`。自行编译的文件在 `output/bin/` 下。把下面示例中的 IP 换成对端在同一 Wi-Fi 的地址。先前台运行，Ctrl+C 退出。电脑与板端二选一响铃可避免双响。

板端命令

```sh
chmod +x /tmp/t3-pebble
PEBBLE_PC=192.168.1.20 PEBBLE_TONE=/tmp/notify.wav PEBBLE_DEBUG=1 /tmp/t3-pebble
```

Mac 命令

```sh
python3 bridge/t3_pebble.py --board 192.168.1.51 --demo
# 验证模拟提问和恢复后，Ctrl+C 停止演示，换成真实状态
python3 bridge/t3_pebble.py --board 192.168.1.51
```

3. 触摸自动查找 `/dev/input/touchscreen` 和 `event0…15`。选错时指定 `PEBBLE_INPUT=/dev/input/event0`。可设置 `PEBBLE_SWAP=1` 后再按需使用 `PEBBLE_FLIP_X=1`、`PEBBLE_FLIP_Y=1`，参考[不同驱动的触摸适配记录](https://forums.100ask.net/t/topic/3028)。存储默认统计根分区，可用 `PEBBLE_DISK` 指向实际数据挂载点。时钟使用板端当地时间，需已校时，计时使用单调时钟。
4. 部署前先手动低音量验证 `tinyplay /tmp/notify.wav` 或 `aplay /tmp/notify.wav`。没有扬声器时可在电脑端加 `--sound`，省略板端 `PEBBLE_TONE`。不开启收音，也不假设有板载蜂鸣器。
5. 确认板端兼容后，在电脑的独立暂存目录展开增量包，把 [配置](system/t3-pebble.conf) 中的地址改成 Mac IP，再把相应文件并入自己的 Tina SDK rootfs。采用 OpenWrt procd 且具备 `/etc/rc.common` 的固件可用 `/etc/init.d/t3-pebble enable`、`/etc/init.d/t3-pebble start`，停用使用 `stop` 后 `disable`。其他 init 系统直接启动 `/usr/bin/t3-pebble-run`。不要将增量包交给刷机软件。

## 极简模式的日常使用

- 工作时把底座放在显示器旁，提问才响。带去厨房或沙发时，仍使用同一局域网，回答回到电脑完成。
- 点时钟页的大按钮开始专注。计时页可选 5 分钟休息、25 或 45 分钟专注，可暂停、继续、重置。切换页面继续计时，完成次数在跨日或重启时归零。
- 离线时保留时钟、专注和板端状态。右上角月亮只压暗画面，不调节实际背光。没有电量计，界面不估算剩余电量。

## 复现与验证

```sh
make all mac test                  # Zig 0.13.0，Python 3，Clang，Node.js
# 指定 Noto Sans SC SemiBold 的 TrueType 字体
export PEBBLE_FONT=/path/to/NotoSansSC-SemiBold.ttf
python3 tools/make_font.py "$PEBBLE_FONT"   # 只在更改文字时更新
make case                          # Python 3.12，cadquery 2.6.1，trimesh，networkx，reportlab
make pages                         # 刷新 hardware/ 中的资料包和 docs/ 中的模拟器
```

数字与中文字形为 Noto Sans SC 子集，见 [OFL](system/OFL.txt)。字形生成另需 Pillow。项目附带渲染成品，修改 CAD 尺寸后需重新渲染效果图。已验证本机只读计数、Mac 管道入口、模拟提问、UDP 回环、去重静音、计时和断线恢复，已交叉编译。仍要实测触摸方向、显示、无线连接、扬声器、转接板、充放电和握感。

GitHub Pages 从 `main` 分支的 `/docs` 目录发布。官网的掌上助手是独立的交互样例，极简提醒和离线版使用同一套 C 界面。执行 `make demo` 会生成可直接打开的 `output/demo.html`。网页只加载本站资源，所有交互均在浏览器本地完成。
