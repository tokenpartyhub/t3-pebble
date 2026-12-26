[English](HARDWARE.en.md) · **简体中文**

# T3 Pebble 装配笔记

先用 [A4 纸样](https://github.com/tokenpartyhub/t3-pebble/raw/refs/heads/main/hardware/fit.pdf) 核对现有模块。选实际大小，量准 50 mm 标尺。纸样均从正面看，后盖相当于透明。无须拆下已接好的屏去试折。

## 外壳怎么选

[下载三套外壳](https://github.com/tokenpartyhub/t3-pebble/raw/refs/heads/main/hardware/downloads/t3-pebble-cases.zip)。下表的目录名称以解压后为准。自己编译时，`return` 版本在 `output/` 根目录。

| 方案 | 外形 / mm | 从有效显示区下沿到机身底部 | 用途 |
| --- | --- | --- | --- |
| 转接版 `return` | 78 × 116 × 27 | 35.6 mm | 首选外形，原排线直出，另做回接转接板 |
| 回弯版 `loop` | 78 × 106 × 27 | 24.4 mm | 先试空壳和握感，触摸排线弯曲区未通过核验 |
| 直排版 `straight` | 78 × 140 × 27 | 57.4 mm | 优先做有线电气、接口定位、发热和功耗试验 |

三套 [CAD 参数](https://github.com/tokenpartyhub/t3-pebble/blob/main/case/pebble.py) 共用 R18 四角、R7.5 前缘、R10 后缘和独立的 15° 桌面底座，屏幕与主板平行固定。前后盖不靠排线相连。背部凹孔收纳螺钉，前面的小橙条仅为装饰。壳体可用米白色细磨砂 PETG，底座选深绿，后处理磨顺合模线。底座没有充电触点。

每个版本的 `pebble.step` 是四件套，`clearances.step` 包含屏、裸 PCB、电池和各模块预留体。后者供检查空间，不能一起切片。已检查实体相交和 STL 封闭性。未建模焊点、插座锁扣、元件、线束、胶厚公差和电芯膨胀，暂不具备量产条件。

**建议先打直排有线样。** 使用 `straight/wired-test/` 内的有线前壳和封闭后盖，共用 `straight/print/` 下的底座与橙条。短版和有线版不要混用盖子。切片以毫米为单位，0.2 mm 层高、三道墙起试。圆弧外侧查看悬空区域并按需加支撑，孔口和电池仓去毛刺。四颗 M2.5 × 16 塑料用自攻螺钉为初选，先试孔径与头部尺寸。

1. 断电后按纸样确认玻璃外形及开窗，侧导向留 0.35 mm。只在黑边用超薄屏幕胶，留出尾端，避免压显示区和触摸层。观察四角是否遮字。
2. 先按排线自然位置安放 PCB。用可拆绝缘支撑和侧面固定片对准未布件的板边，不以元件或排线承力。样机没有通用螺孔定位，焊接排针的版本需单独复量。支撑厚度、压片与接插件仍需依实物定位。USB 插拔力要由壳体承担。
3. 先用外置 5 V 电源跑通。再试装喇叭和等尺寸绝缘假电池，确认闭盖无压力、没有利边。上电时保持喇叭和电源板走线远离触摸与 MIPI 排线。

## 能不能把 FPC 卷到背后

[东山派主板简介](https://dongshanpi.com/YuzukiHD-Lizard/01-BoardIntroduction/)列出双通道 MIPI、480×800 电容屏。[开源板级设备树](https://github.com/zltwork/Yuzukilizard/blob/master/Software/BSP/device/config/chips/v851s/configs/lizard/board.dts)使用 d310t9362v1。按[屏幕规格页](https://www.vanxoak.com/display/d310t9362v1.html)和[规格书第 5 页](https://18821080.s21i.faiusr.com/61/ABUIABA9GAAgj_qV0AYo7O7h-Qc.pdf)建模，不能凭分辨率确认每批实物都是这一屏。

- 玻璃 43.44 × 75.30 × 2.8，有效区 40.32 × 67.20，距顶 2.05，开窗 41.22 × 68.10，中心上移 2.00 mm。
- [2022 年开源工程](https://github.com/zltwork/Yuzukilizard/tree/master/Hardware/Project)内两座的封装原点为 1193 和 464 mil。中心距 18.5166 mm，与屏图上 18.58 mm 相差约 0.063 mm。按 [Gerber 外框](https://github.com/zltwork/Yuzukilizard/tree/master/Hardware/Gerber)取裸板 52.426 × 23.190 mm。USB 朝右，主板中心偏左 8.116 mm。直排时座口向上，翻到背面时向下。24P 和 6P 分在 PCB 两面。中心距吻合并不能证明触点方向、弯曲半径和插入深度正确。
- 直排版预留 16 mm 板屏间距。先在未固定状态下核对排线长度、触点朝向和锁扣，不能用强弯或硬拉来消除公差。
- 106 mm 版用纸条模拟一次 180° U 形回弯。设尾长 L、弧半径 R、插入后尾尖相对玻璃下沿向下 d，直线引出段 a = (L − πR + d) / 2。弯曲段是 a 至 a + πR。示例取 R = 2.5、d = 1.1 mm，24P 约为 6.46 至 14.32 mm，距离 5 mm 末端补强只剩约 0.36 mm，还要避让背光焊点。6P 约为 7.71 至 15.57 mm，与图示元件区重叠。元件范围为读图估算。**2.5 mm 不是厂家许可半径，请勿照此折真排线。** 要核对两条独立的出线高度、厚度、叠层、补强、焊点和可弯段，参考 [Minco 柔性线路指南](https://www.minco.com/wp-content/uploads/Minco-Flex-Circuits-Design-Guide-2019.pdf)。
- 116 mm 版把主板移到屏背，原尾线伸到下方 37 × 9 × 9.3 mm 的转接空间，利用双面小板折返走线，再由两条短跳线接回主板。该尺寸是**空间预算**。尚未选定连接器与布线，没有可投板的转接 PCB。需核对双面接点、引脚映射、线序、锁扣开合、MIPI 差分布线和信号完整性，不能盲买同针数直通板。若转接件超预算，应改壳体尺寸。

## 803440 供电

已知标称 3.7 V。[同号电芯资料](https://koosay.com/pages/lipo-battery-models-57)支持按约 8 × 34 × 40 mm 建模。同号有不同电压和容量，不能据此推断手里的电芯可充电流、持续放电能力或是否带保护。后盖内仓 38 × 47 × 11.5 mm，预留出线口和取出缺口。测量要包含保护板、热缩膜、封边和引线，电池不靠挤压固定。用合适的绝缘缓冲、可移除固定带，不能挤压、刺穿、焊接软包本体或在鼓包、破损时继续用。

推荐电源路径

```text
侧面 USB-C 5 V 输入 → 单节锂电充电和电源路径管理 → SYS → 稳压升压至 5 V → 主板原 USB-C
                              ↕ BAT
                  带过充、过放、过流、短路保护的 1S 电池组
```

1. [开源原理图第 2、3 页](https://github.com/zltwork/Yuzukilizard/blob/master/Hardware/Schematic/SCH_Schematic1_2022-11-23.pdf)中 USB VBUS 为电源网，未见电池充电接口。不要把电池接到 3V3、VBUS 或任何 GPIO。充电线接电源管理端。使用单一受控 5 V 路径，禁止外部 USB 和内部升压同时向 VBUS 送电。调试前先断开内部供电。
2. 确认是可充单节锂聚合物、充满电压、最大充电电流、连续和脉冲放电能力、保护板、插头极性和温度限制。仅在明确额定截止 4.20 V 时，才考虑 4.20 V 恒流恒压方案。保护与充电管理都要有。[锂电池保护说明](https://learn.adafruit.com/li-ion-and-lipoly-batteries/protection-circuitry)
3. 功能选型可参考 [BQ24074](https://www.ti.com/product/BQ24074) 的负载分配及温度管理和 [TPS61023](https://www.ti.com/product/TPS61023) 的升压功能。优先选有文档、可匹配电芯充电电流、带欠压断电及防反灌的成品模块，要求小负载不自行关机。两颗芯片是参考架构，不含成品电源模块。短壳预留 35 × 21 × 8 mm、左侧 13 × 7 mm 开口，USB 供电弯头预留 14 × 13 × 7.2 mm。要按选定实物确定孔位、固定、应力释放、开关或使能键，未接入电量计。边充边用必须验证温升和插拔不断电。
4. 用 USB 表先测启动、最高亮度、Wi-Fi 传输和响铃时的峰值，再看日常均值。电池端电流约为 5 × 输出电流 ÷（电池电压 × 效率）。举例，若板端峰值 0.6 A、低电压取 3.3 V、效率 85%，电池和保护板要能承受约 1.07 A 并留余量。这个算例不代表实际峰值或放电截止电压。
5. 续航小时数粗估为 3.7 × 容量 Ah × 效率 ÷ 平均功耗 W。假设 1200 mAh、效率 85%、平均 2 W，约 1.9 小时，实际还受温度、截止电压和老化影响。首次测试在壳外进行，确认保护、极性、负载及散热之后再装入。

## 声音和收音

[东山派硬件标注图](https://dongshanpi.com/YuzukiHD-Lizard/images/YuzukiHD-Lizard-sketch_map_v851s.png)标出功放和 SP+/SP−。[开源原理图](https://github.com/zltwork/Yuzukilizard/blob/master/Hardware/Schematic/SCH_Schematic1_2022-11-23.pdf)第 3 页画有 AW8010AFCR，H2 的 4、5 脚为 SPK+、SPK−，MICIN1P/N 均标为未接。另有[全志板卡介绍](https://www.aw-ol.com/boards/17)写支持外接功放，量产板须以实际丝印与已贴器件为准。

- 后盖预留直径 20 mm、厚 5 mm 的喇叭空间。确认实板已装功放且负载符合规格，才将匹配的无源喇叭接至 SPK+ 和 SPK− 两端，负端不接地。暂不指定未经核实的阻抗和额定功率。
- 当前提问提醒只需要播放。没有证据说明该板可直接收音。若日后需要语音，先让电脑在明确授权下收音，再考虑独立数字麦克风与引脚复用、驱动适配。极简提醒不录音。掌上助手只有配置可用的录音设备和模型，手动触发后才会录一段语音草稿。
