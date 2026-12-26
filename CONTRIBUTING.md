[English](CONTRIBUTING.en.md) · **简体中文**

# 参与 T3 Pebble

欢迎用你自己的设备复现，也欢迎只反馈一次真实的使用体验。[提交问题或实测记录](https://github.com/tokenpartyhub/t3-pebble/issues/new)

## 现在最需要的三种反馈

- **用过 T3 Code**　哪次任务停下等你，而你过了一会才发现？当时怎样收到提示、怎样回到原任务？只需描述过程，不要粘贴会话。
- **有 Mac**　按[面板说明](COMPANION.md)在测试项目中试读。记录 macOS、Python、T3 CLI 版本，检查待答问题与原会话是否对应，回答后提醒是否消失。默认只读，无须开启发送。
- **有开发板或打印机**　先看[直排首样](hardware/first-print/README.md)。请注明是纸样、切片、实打、装配或上电的结果。记录板卡和屏幕版本、实测尺寸、打印材料、机型和偏差。未经核对不要弯折排线或改动供电。

公开发帖前移除令牌、私钥、真实对话、客户资料、设备序列号、局域网地址和本机路径。不要上传 T3 状态库、整份日志或个人切片器配置。

## 提交改动

1. 从 `main` 建分支。每个 Pull Request 解决一个问题，注明复现步骤、改动和实际验证范围。
2. 在仓库根目录运行 `python3 -m unittest discover -s tests`。完整界面测试、网页演示和板端构建见[复现说明](README.zh-CN.md#复现与验证)。网页测试可安装 Playwright 和 Chromium 后运行 `node tests/demo.cjs`，已有浏览器可用 `CHROMIUM_PATH` 指定可执行文件。请额外检查键盘操作。
3. 修改外壳时保留参数源文件，标注日期、变化和适用版本，检查导出实体及干涉。提交新的实测数据时，请区分实测与假设。

软件使用 [MIT](LICENSE)，原创外壳设计使用 [CERN-OHL-P-2.0](case/LICENSE)。范围见[设计声明](case/NOTICE)。请确保有权按相应许可提交所贡献的内容，并保留第三方声明。
