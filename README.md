# MVP UI 自动化测试框架

这是一个面向 Windows 桌面客户端的 UI 自动化测试框架 PoC。当前阶段使用 Qt 5.6 官方 Widgets 示例作为被测应用，先把旧 Qt 客户端常见的窗口、菜单、工具栏、Dock 面板、文本编辑区、弹窗处理等能力跑通，再迁移到真实 MVP 客户端。

框架目标不是让脚本直接散落调用 `pywinauto`，而是逐步形成一套可以被 pytest、命令行和 cli-anything 共同驱动的稳定动作层：

```text
YAML 用例 -> mvpctl 编排层 -> drivers 底层驱动 -> Windows 桌面应用
```

## 当前能力

- 启动、连接、关闭 Windows 桌面程序
- 使用 pywinauto/UIA 操作 Qt 5.6 Widgets 应用
- 观测窗口标题、可见文本和控件树
- 截图留证
- 处理旧 Qt 控件中 UIA 坐标不稳定的问题
- 使用 YAML 描述 smoke 用例
- 使用 pytest 或 `mvpctl` 命令运行用例
- 为 OCR、图像匹配、FlaUI 扩展预留驱动层

## 目录结构

```text
configs/       环境、应用、定位策略配置
cases/         YAML 测试用例
mvpctl/        CLI 和测试动作编排层
drivers/       pywinauto、OCR、图像、FlaUI 等底层驱动
locators/      菜单、页面、弹窗定位定义
tests/         pytest 入口和回归测试
artifacts/     截图、日志、控件树、报告
tools/         UIA 检查、基线录制、UI map 生成工具
docs/          设计文档
```

早期 PoC 代码已经迁移到 `mvpctl/` 和 `drivers/`，后续以新结构为主线继续演进。

## 安装依赖

```powershell
cd E:\Project\clianthing_test_demo

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

如果要启用 OCR，需要单独安装 Tesseract，并设置：

```powershell
$env:TESSERACT_CMD="C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## 构建 Qt 示例

当前验证了两个 Qt 5.6 示例：

- `application.exe`：基础主窗口和文本编辑
- `dockwidgets.exe`：复杂主窗口、工具栏、Dock 面板、列表和富文本编辑

如果你的 Qt 安装路径是 `E:\QT5.6`，可以这样构建 `dockwidgets`：

```powershell
cd E:\Project\clianthing_test_demo

$env:PATH="E:\QT5.6\5.6\mingw49_32\bin;E:\QT5.6\Tools\mingw492_32\bin;$env:PATH"

New-Item -ItemType Directory -Force -Path .\build_qt_dockwidgets
cd .\build_qt_dockwidgets

E:\QT5.6\5.6\mingw49_32\bin\qmake.exe E:\QT5.6\Examples\Qt-5.6\qtbase\widgets\mainwindows\dockwidgets\dockwidgets.pro -spec win32-g++ CONFIG+=release
E:\QT5.6\Tools\mingw492_32\bin\mingw32-make.exe
```

构建产物路径：

```text
E:\Project\clianthing_test_demo\build_qt_dockwidgets\release\dockwidgets.exe
```

## 运行测试

运行全部 pytest 用例：

```powershell
cd E:\Project\clianthing_test_demo

$env:PATH="E:\QT5.6\5.6\mingw49_32\bin;E:\QT5.6\Tools\mingw492_32\bin;$env:PATH"
$env:MVP_AUT_EXE="E:\Project\clianthing_test_demo\build_qt_application\release\application.exe"

.\.venv\Scripts\python.exe -m pytest -q
```

运行 YAML smoke 用例：

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests\test_yaml_cases.py
```

也可以通过 CLI 运行：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli run cases\smoke
```

## 动态 CLI 驱动

除了运行固定 YAML 用例，框架也提供了给 AI/cli-anything 使用的动态命令。它们按“观察 -> 执行 -> 读取 -> 关闭”的闭环工作。

这里的 AI 并不是直接“看见屏幕”，也不是直接调用 `pywinauto` 的 Python 方法。AI/cli-anything 的接入点是命令行：它运行 `mvpctl.cli`，读取 JSON 输出，再决定下一条命令。真正观察窗口和点击控件的是框架内部的 `drivers/pywinauto_driver.py`。

启动应用并保持运行：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli launch qt_dockwidgets
```

观察当前页面，输出 JSON：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli observe qt_dockwidgets
```

执行一步动作：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli act qt_dockwidgets click-text "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
.\.venv\Scripts\python.exe -m mvpctl.cli act qt_dockwidgets click-button "New Letter"
.\.venv\Scripts\python.exe -m mvpctl.cli act qt_dockwidgets hotkey "^a"
.\.venv\Scripts\python.exe -m mvpctl.cli act qt_dockwidgets type-text "hello"
```

读取关键区域：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli read qt_dockwidgets title
.\.venv\Scripts\python.exe -m mvpctl.cli read qt_dockwidgets visible-texts
.\.venv\Scripts\python.exe -m mvpctl.cli read qt_dockwidgets letter-text
```

关闭应用：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli close qt_dockwidgets
```

这些命令是 AI 驱动的推荐接入点。AI 不直接调用 pywinauto，而是读取 `observe/read` 的 JSON 输出，再选择下一条 `act` 命令。

## 如何让 AI 跑起来

如果要让 AI 或 cli-anything 动态操作页面，可以给它这样的任务说明：

```text
工作目录是 E:\Project\clianthing_test_demo。
使用 python -m mvpctl.cli 操作 qt_dockwidgets。
先运行 observe 观察页面，读取 JSON 输出。
根据 visible_texts、buttons、list_items 选择下一步 act。
目标是选择 John Doe 客户，然后 read letter-text，确认正文里包含 John Doe 和 Harmony Enterprises。
最后 close 应用。
```

AI 应该执行的命令形态如下：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli launch qt_dockwidgets
.\.venv\Scripts\python.exe -m mvpctl.cli observe qt_dockwidgets
.\.venv\Scripts\python.exe -m mvpctl.cli act qt_dockwidgets click-text "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
.\.venv\Scripts\python.exe -m mvpctl.cli read qt_dockwidgets letter-text
.\.venv\Scripts\python.exe -m mvpctl.cli close qt_dockwidgets
```

`observe` 输出的 JSON 是 AI 的“眼睛”。典型字段包括：

```json
{
  "title": "Dock Widgets",
  "buttons": ["New Letter", "Save", "Print", "Undo"],
  "list_items": ["John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"],
  "allowed_actions": ["click-text", "click-button", "hotkey", "type-text"]
}
```

AI 根据这些字段选择动作。例如看到 `list_items` 里有 John Doe，就可以调用：

```powershell
.\.venv\Scripts\python.exe -m mvpctl.cli act qt_dockwidgets click-text "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
```

## action 是谁写的

当前有两类 action：

1. YAML 用例里的 action：人来写，AI 也可以根据自然语言帮忙生成。
2. CLI 动态动作：框架预先支持，AI 从 `allowed_actions` 里选择。

YAML 示例：

```yaml
steps:
  - action: app.launch
  - action: ui.click_text
    text: John Doe, Harmony Enterprises, 12 Lakeside, Ambleton
  - action: assert.letter_text
    contains:
      - John Doe
```

动态 CLI 示例：

```powershell
python -m mvpctl.cli act qt_dockwidgets click-text "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
```

如果某个动作还不支持，需要在 `mvpctl/cli.py`、`mvpctl/case_runner.py` 或 `drivers/pywinauto_driver.py` 中扩展。推荐先把动作做成稳定 CLI，再让 AI 调用。

## YAML 用例示例

```yaml
id: MVP_SMOKE_001_launch
name: 启动 Dock Widgets 示例并观测主界面
app: qt_dockwidgets
steps:
  - action: app.launch
  - action: assert.window_title
    equals: Dock Widgets
  - action: assert.visible_text
    contains:
      - Customers
      - Paragraphs
  - action: evidence.screenshot
    name: MVP_SMOKE_001_launch
```

YAML 只描述业务意图，不直接写 pywinauto 细节。底层怎么点击、截图、读控件树，由 `mvpctl` 和 `drivers` 负责。

## cli-anything 接入方式

后续让 cli-anything 驱动测试时，建议只暴露稳定命令，而不是让它直接操作 Python 对象：

```powershell
python -m mvpctl.cli run cases\smoke
```

更细粒度的命令可以继续扩展，例如：

```powershell
python -m mvpctl.cli run cases\smoke\MVP_SMOKE_001_launch.yaml
```

也可以使用动态闭环：

```powershell
python -m mvpctl.cli observe qt_dockwidgets
python -m mvpctl.cli act qt_dockwidgets click-text "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
python -m mvpctl.cli read qt_dockwidgets letter-text
```

这样 LLM 或外部 Agent 只需要选择用例和命令，实际 UI 操作仍然走框架内封装好的确定性动作。
