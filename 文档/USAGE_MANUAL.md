# 使用手册：用 Codex 阅读开源项目源码并生成 CLI-Anything Harness

本文档说明如何使用 Codex 驱动大模型阅读一个开源 GUI/桌面软件源码，并为它生成一个 CLI-Anything agent harness。示例目标项目是 FreeCAD。

## 一、最终目标

目标不是重新实现 FreeCAD，而是让 Codex 通过阅读 FreeCAD 源码，找到可被自动化调用的真实后端能力，然后生成一个 agent 可以稳定调用的命令行工具。

本次目标源码：

```text
E:\Project\cli_with_anthing\targets\FreeCAD
```

本次新生成的 harness：

```text
E:\Project\cli_with_anthing\targets\FreeCAD\agent-harness-fresh-20260520-2100
```

安装后的命令入口：

```powershell
cli-anything-freecad
```

## 二、完整操作步骤

### 1. 准备目标源码

把目标开源项目源码放到固定目录。例如：

```text
E:\Project\cli_with_anthing\targets\FreeCAD
```

建议使用完整源码树，而不是只放一个可执行程序。Codex 需要读取源码里的入口文件、脚本接口、构建文件、测试和文档。

### 2. 打开 Codex 并切到工作目录

建议在 CLI-Anything 项目根目录中工作：

```powershell
cd E:\Project\cli_with_anthing
```

### 3. 给 Codex 明确任务

可以使用类似提示词：

```text
使用 CLI-Anything，把 E:\Project\cli_with_anthing\targets\FreeCAD 当作新软件源码，生成一个 agent-harness。不管之前做的，重新来一遍，最后创建的东西新放在一个文件夹中。
```

这里的关键要求是：

- 使用 CLI-Anything 方法。
- 明确目标源码路径。
- 把目标项目当作新的软件源码分析。
- 不覆盖旧产物。
- 新建独立输出目录。

### 4. 让 Codex 读取 CLI-Anything 规则

Codex 会先读取本机技能说明：

```text
C:\Users\YU\.codex\skills\cli-anything\SKILL.md
```

如果项目中存在更完整的 `HARNESS.md`，也应该让 Codex 优先读取它。这个文件通常是 CLI-Anything harness 的结构、命令设计、测试和打包规则来源。

### 5. 让 Codex 分析目标源码

以 FreeCAD 为例，Codex 重点分析了：

```text
src\Main
src\App\Application.cpp
FreeCADCmd / FreeCADCmd.exe
FreeCAD Python API
Part / Mesh / Import 模块
README.md
version.json
CMakeLists.txt
```

分析重点包括：

- 软件是否有 CLI 或 headless 入口。
- 是否能通过脚本接口驱动。
- GUI 操作如何映射到底层 API。
- 软件的核心对象模型是什么。
- 哪些能力适合暴露成 CLI 子命令。
- 哪些命令可以 dry-run，哪些必须调用真实后端。

### 6. 新建独立 harness 目录

这次新建目录为：

```text
E:\Project\cli_with_anthing\targets\FreeCAD\agent-harness-fresh-20260520-2100
```

以后重新生成时，建议每次都使用新目录，例如：

```text
agent-harness-fresh-20260520-2100
agent-harness-v2
agent-harness-freecad-test-a
```

这样可以保留每次实验结果，避免覆盖旧 harness。

### 7. 生成标准项目结构

本次 harness 结构如下：

```text
agent-harness-fresh-20260520-2100
├── FreeCAD.md
├── TEST.md
├── USAGE_MANUAL.md
├── setup.py
└── cli_anything
    └── freecad
        ├── README.md
        ├── __init__.py
        ├── __main__.py
        ├── freecad_cli.py
        ├── core
        │   ├── __init__.py
        │   ├── state.py
        │   └── scripts.py
        ├── utils
        │   ├── __init__.py
        │   └── freecad_backend.py
        └── tests
            ├── __init__.py
            ├── test_core.py
            └── test_full_e2e.py
```

### 8. 安装 harness

进入新生成目录：

```powershell
cd E:\Project\cli_with_anthing\targets\FreeCAD\agent-harness-fresh-20260520-2100
```

安装：

```powershell
python -m pip install -e .
```

安装完成后会得到：

```powershell
cli-anything-freecad
```

### 9. 运行测试

```powershell
python -m pytest
```

本次验证结果：

```text
5 passed
```

### 10. 查看后端信息

```powershell
cli-anything-freecad --json info
```

本机已经检测到真实后端：

```text
E:\FreeCad\bin\FreeCADCmd.EXE
```

### 11. 创建模型并保存

```powershell
cli-anything-freecad new Demo
cli-anything-freecad add-box Base --length 40 --width 20 --height 8
cli-anything-freecad add-cylinder Pin --radius 3 --height 12 --x 20 --y 10
cli-anything-freecad boolean fuse Body Base Pin
cli-anything-freecad list-objects
cli-anything-freecad save .\demo.FCStd
```

### 12. 使用 dry-run 检查脚本

如果不想真实调用 FreeCAD，只想看 harness 会生成什么脚本：

```powershell
cli-anything-freecad --dry-run --json save .\demo.FCStd
```

这个命令会输出生成的 FreeCAD Python 脚本。

### 13. 使用独立状态文件

建议每个 agent 任务都指定自己的 session 文件：

```powershell
cli-anything-freecad --state-file .\task-a-session.json new TaskA
cli-anything-freecad --state-file .\task-a-session.json add-box Box
cli-anything-freecad --state-file .\task-a-session.json save .\task-a.FCStd
```

这样多个任务不会互相污染。

### 14. 使用 REPL 模式

直接运行：

```powershell
cli-anything-freecad
```

进入后可以交互输入：

```text
freecad> new ReplDemo
freecad> add-box Box --length 10 --width 10 --height 10
freecad> add-cylinder Pin --radius 2 --height 20 --x 5 --y 5
freecad> list-objects
freecad> save .\repl-demo.FCStd
freecad> exit
```

## 三、本次生成的命令能力

常用命令：

```powershell
cli-anything-freecad info
cli-anything-freecad new Demo
cli-anything-freecad open .\old.FCStd
cli-anything-freecad add-box Box --length 10 --width 20 --height 30
cli-anything-freecad add-cylinder Pin --radius 2 --height 12
cli-anything-freecad add-sphere Ball --radius 5
cli-anything-freecad boolean fuse Body Box Ball
cli-anything-freecad list-objects
cli-anything-freecad undo
cli-anything-freecad redo
cli-anything-freecad save .\demo.FCStd
cli-anything-freecad export .\demo.step
cli-anything-freecad script .\run_freecad.py
cli-anything-freecad run-python .\custom.py
```

机器可读输出：

```powershell
cli-anything-freecad --json list-objects
```

不执行真实后端：

```powershell
cli-anything-freecad --dry-run --json save .\demo.FCStd
```

## 四、需要注意的问题

### 1. 不要覆盖旧产物

每次重新生成时都应该要求 Codex 新建目录。这样可以保留不同版本，方便比较。

### 2. 优先包装真实后端

CLI-Anything 的价值在于把 GUI 软件已有能力变成 CLI，而不是重新写一个模拟软件。本次 FreeCAD harness 使用的是 `FreeCADCmd` 和 FreeCAD Python API。

### 3. 必须保留 dry-run

很多开源 GUI 软件很难立刻编译运行。`--dry-run` 可以让 agent 在没有真实后端时也能检查命令、状态和生成脚本。

### 4. JSON 输出对 agent 很重要

Agent 不适合解析随意的人类文本。每个核心命令都应该支持：

```powershell
--json
```

### 5. 状态文件要隔离

默认状态文件会复用。多任务时建议总是使用：

```powershell
--state-file
```

### 6. 测试要分层

建议至少保留两类测试：

- 单元测试：验证状态、undo/redo、脚本生成。
- 端到端测试：验证安装入口、subprocess 调用、JSON 输出、dry-run workflow。

### 7. 注意同名命令覆盖

这次安装时发现本机已有同名包：

```text
cli-anything-freecad 1.0.0
```

新的 editable install 已替换为：

```text
cli-anything-freecad 0.1.0
```

如果同时做多个版本，要注意 console script 名称会互相覆盖。

### 8. 真实 FreeCAD 版本和源码版本可能不同

本次源码 `version.json` 显示的是 FreeCAD 1.2.0 dev 信息，但本机真实执行的 `FreeCADCmd` 输出为 FreeCAD 1.1.1。真实后端版本和源码版本不同可能导致部分 API 差异。

## 五、生成的文档包含什么

### `FreeCAD.md`

目标软件分析文档，包含：

- 目标软件和源码路径。
- FreeCAD 后端映射。
- `FreeCADCmd` 和 Python API 使用方式。
- 命令设计。
- JSON 输出契约。
- 当前限制。

### `TEST.md`

测试文档，包含：

- 单元测试计划。
- 端到端测试计划。
- 手动验证命令。
- 安装验证方式。
- 如何显式指定 `FreeCADCmd`。

### `cli_anything/freecad/README.md`

harness 使用说明，包含：

- 安装方式。
- 快速上手命令。
- REPL 用法。
- `--json` 用法。
- `--dry-run` 用法。
- 状态文件用法。

### `USAGE_MANUAL.md`

也就是本文档，包含：

- 如何用 Codex 阅读开源项目源码。
- 如何生成 CLI-Anything harness。
- 每一步操作命令。
- 实操示例。
- 注意事项。
- 本次生成文档的说明。

## 六、最小实操流程

```powershell
cd E:\Project\cli_with_anthing\targets\FreeCAD\agent-harness-fresh-20260520-2100

python -m pip install -e .
python -m pytest

cli-anything-freecad --json info
cli-anything-freecad new Demo
cli-anything-freecad add-box Base --length 40 --width 20 --height 8
cli-anything-freecad add-cylinder Pin --radius 3 --height 12 --x 20 --y 10
cli-anything-freecad boolean fuse Body Base Pin
cli-anything-freecad list-objects
cli-anything-freecad save .\demo.FCStd
```

这套流程可以迁移到其他开源 GUI 项目。只需要更换目标源码路径，让 Codex 重新分析软件入口、脚本接口、对象模型和真实后端，再生成对应的 `cli-anything-软件名` harness。
