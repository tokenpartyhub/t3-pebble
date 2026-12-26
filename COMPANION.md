[English](COMPANION.en.md) · **简体中文**

# T3 Pebble 掌上助手

[在线试玩](https://tokenpartyhub.github.io/t3-pebble/?lang=zh#demo) · [项目首页与硬件清单](README.zh-CN.md) · [装配说明](HARDWARE.md)

这块屏可以放在桌角，也可以拿到手上。它把最需要你做判断的事放到前面。电脑必须继续运行 T3 和独立助手。出门断开连接后不能继续收发。

| 场景 | 在小屏上做什么 |
| --- | --- |
| 正在做饭，想知道进度 | 看列表，点一个会话，读目标和最新回复摘录。没有新文字时会明确提示。 |
| Agent 在等你决定 | 有新的单个提问时响一次。点问题，点右侧序号切换选项，点左侧答案进入可编辑草稿，也可以「自己回答」。核对原问题，翻到最后一页再点发送。 |
| 想知道任务是否达标 | 打开已完成会话，对照原始目标、结果和未验证项。只摘录模型写过的内容，不自动判定达标。任务结束不响铃。 |
| 想到了一个新任务 | 点「新想法」，用快捷短语、键盘或可选语音写草稿。检查目录和全文，点「创建并开始」。返回首页查看进展。 |

## 在 Mac 先试

使用带 Tk 的 Python 3.10+、Pillow 和本机 T3 CLI。先打开 T3 Code，选一个已经存在的项目。在 T3 Pebble 仓库根目录执行，改掉示例路径。使用 `python3 -m tkinter` 可检查 Tk 是否可用。

```sh
t3 --version
t3 thread --help
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python bridge/panel.py --project "/你的项目目录"
```

默认只读。Mac 上会打开独立窗口。想开放写入时关闭窗口，在最后一条命令末尾加 `--allow-send`。输入时可使用 Mac 实体键盘。中文显示默认用 macOS 的 Hiragino Sans GB 字体，也可以通过 `PEBBLE_FONT` 指向本机含中文的 TTF 或 TTC 字体。

界面默认跟随 Mac 的首选语言。点首页上方的语言按钮可以临时切换。也可在启动命令前加 `PEBBLE_LANG=zh` 或 `PEBBLE_LANG=en`。语音草稿按当前界面语言转写。真实会话、选项和回复保持原文。

## 接到开发板

1. 用原配固件和 5 V USB 供电，按[板端运行](README.zh-CN.md#板端运行)核对显示与触控。停止占用屏幕的示例程序和极简服务。掌上助手不要求板子运行 Python 或浏览器。
2. 板端要有已配置的 SSH 服务。把命令中的 `pebble` 换成自己的 SSH 主机别名，或已验证的 `用户@板端IP`。在可信网络中先从板端串口等独立渠道核对主机密钥指纹，确保密钥登录可用。该账户需有屏幕、触摸和音频设备访问权限。不要把 SSH 或 UDP 转发到公网。
3. 把[增量包](hardware/downloads/t3-pebble-rootfs.tar.gz)解压到电脑的空目录。使用板子已有的文件传输方式，把 `usr/bin/t3-pebble`、`usr/share/t3-pebble/notify.wav` 放进板端 `/tmp/`。在板端执行 `chmod +x /tmp/t3-pebble`。重启可能会清空临时目录。先验证触摸，必要时在板端启动环境设置 `PEBBLE_INPUT`、`PEBBLE_SWAP`、`PEBBLE_FLIP_X`、`PEBBLE_FLIP_Y`。
4. 在 Mac 的仓库目录运行，先去掉 `--allow-send` 试读。停用时按 Ctrl+C。

```sh
.venv/bin/python bridge/panel.py --project "/你的项目目录" --ssh pebble --allow-send
```

电脑按约 4 秒间隔刷新列表或打开的详情。主机用 Pillow 生成 480 × 800 的 RGB 图，经 SSH 压缩传输。板端程序以 `--panel` 运行，只回传画面序号和触摸坐标，不开放控制端口。断开会清屏，长时间收不到心跳时也会退出。每帧最多处理一次点按，过期帧会被丢弃。仅把可信且在自己控制下的板子用作输入设备。不要在共享场所展示敏感项目。

## 语音草稿可选

原理图没有确认可用的板载麦克风。若外接麦克风已由 Tina 驱动识别、默认 ALSA 设备能以 16 kHz 单声道录音，可在板端安装 [arecord](https://manpages.debian.org/bookworm/alsa-utils/arecord.1.en.html)。Mac 端需有 [whisper.cpp 的 whisper-cli](https://github.com/ggml-org/whisper.cpp) 和本地多语言模型。追加 `--voice-model "/本地模型路径/ggml-base.bin"`，才会出现「说 8 秒」。

点按时才开始录音。通过另一条 SSH 连接把 WAV 传到电脑临时目录，在本机转写后清理。草稿可修改，确认前不会发送。未接入云端语音服务。当前没有常开监听或唤醒词。录音设备、识别速度与准确率待实测。

## 接口和边界

- 不修改 T3 代码、数据库、设置和启动项。通过本机 `t3 thread list --project` 和 `t3 thread show` 读取状态。详情只显示当前轮最近 24 条消息中可找到的目标和最后一条助手文字，最多分别截取 240 和 720 字符。目标缺失时退回会话标题，长文、代码和链接可能省略。完整验收以电脑上的结果和测试为准。
- 本机使用 SQLite 只读投影补充当前待答问题和选项。依赖 `~/.t3/userdata/statev2.sqlite` 或 `T3CODE_HOME` 下的对应结构。仅一个有效的 `user_input` 请求且只有一个问题时可在小屏回答。权限审批、多题表单、请求不明确或表结构不兼容时，回电脑处理。
- 回答前重新核对会话、运行、问题 ID、问题文本及选项。通过 `t3 thread send` 向指定会话提交。CLI 按会话寻址，复查和提交之间依然有短暂竞态。若同时在别处作答，文本可能成为后续消息。请只在一处操作。问题状态更新后才显示已解决，否则提示核对，超时不自动重试。
- 新会话经 `t3 thread start` 发起。正文走标准输入。继承项目默认的模型和权限，可能改动项目文件、调用工具和产生费用。先选择测试项目。不要用问题回答来批准敏感操作或传递密码。不要把小屏交给不受信任的人。
- 公开网页是独立模拟器，问题、任务和输入均为本页内存数据。它不会连接你的电脑、读取本机消息或向 Agent 发命令。不要在示例里填写敏感信息。
- 已用本机 T3 CLI v0.1.18 验证读取，使用模拟数据测试问题过期、只读、选项、发送和新建路径。没有为测试向真实会话发消息或启动真实工作。ARM 程序已交叉编译，SSH 实板、音频与电池还需硬件验证。
