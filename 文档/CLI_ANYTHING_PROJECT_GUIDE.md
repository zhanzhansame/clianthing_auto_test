# 使用 CLI-Anything 驱动大模型阅读源码并生成 Harness 的项目指南

本文档说明如何使用 CLI-Anything 这类项目，让 Codex 或其他大模型阅读目标软件源码，并生成一个可供 agent 调用的命令行 harness。本文基于本次 FreeCAD harness 的实际生成过程总结，重点说明适用场景、目标软件要求、驱动大模型的方式、架构判断重点和使用方式。

## 一、CLI-Anything 要解决的问题

很多成熟软件是 GUI 优先的，例如 CAD、图像编辑、建模、仿真、音视频、IDE、数据分析工具等。人类可以通过界面点击完成复杂任务，但 agent 很难稳定操作 GUI。

CLI-Anything 的目标是：为这类软件生成一个命令行代理层，让大模型可以用结构化命令驱动软件能力。

换句话说，它不是让大模型直接“看着界面点按钮”，而是让大模型先理解源码和软件架构，再生成一层 CLI：

```text
大模型 / agent
    ↓
cli-anything-目标软件
    ↓
目标软件真实后端、脚本 API、命令行入口或库 API
    ↓
目标软件生成的真实文件或结果
```

本次 FreeCAD 示例中，生成的是：

```powershell
cli-anything-freecad
```

它通过 `FreeCADCmd` 和 FreeCAD Python API 创建模型、保存 `.FCStd`、导出 STEP 等文件。

## 二、目标软件是否适合生成 CLI-Anything Harness

并不是所有软件都同样适合。判断时优先看以下几点。

### 1. 是否能拿到源码

最好能拿到完整源码。源码越完整，大模型越容易判断：

- 软件入口在哪里。
- GUI 命令如何映射到后端 API。
- 核心数据结构是什么。
- 文件读写和导入导出逻辑在哪里。
- 是否已有测试可参考。
- 是否已有脚本接口或插件系统。

本次 FreeCAD 符合这个条件，源码路径是：

```text
E:\Project\cli_with_anthing\targets\FreeCAD
```

如果拿不到源码，只能依赖公开文档、命令行帮助、SDK 或二进制行为，生成质量会下降，但仍可能做一个较薄的 wrapper。

### 2. 是否有命令行或 headless 入口

这是非常关键的加分项。

理想情况：

```text
目标软件提供 xxxcmd、xxx-cli、--headless、--batch、--script、--python 等入口
```

FreeCAD 的情况很好，因为它有：

```text
FreeCADCmd.exe
```

这意味着 harness 可以在没有 GUI 的情况下调用 FreeCAD 后端执行 Python 脚本。

如果目标软件完全没有 CLI/headless 能力，仍然可以尝试：

- 使用插件 API。
- 使用动态库或 Python/JS/Rust/C++ API。
- 使用已有测试框架。
- 最后才考虑 GUI 自动化。

但如果只能 GUI 自动化，稳定性通常低于直接后端调用。

### 3. 是否有脚本接口或插件系统

这类项目最适合生成 CLI-Anything harness：

- CAD 软件提供 Python API。
- 图像软件提供插件 API。
- IDE 提供扩展 API。
- 仿真软件提供 batch script。
- 数据工具提供 Python/R/SQL API。

FreeCAD 的优势是 Python API 很成熟：

```python
import FreeCAD as App
import Part
import Import
```

本次 harness 正是通过生成 FreeCAD Python 脚本来调用真实能力。

### 4. 架构是否有清晰的核心模型

适合 CLI-Anything 的软件通常有明确的核心对象：

- 文档。
- 项目。
- 场景。
- 图层。
- 几何体。
- 时间线。
- 节点图。
- 数据表。
- 工程配置。

FreeCAD 的核心模型很清楚：

```text
Document
DocumentObject
Part::Box
Part::Cylinder
Part::Fuse
Part::Cut
Import.export
```

这让 CLI 命令设计可以自然变成：

```powershell
new
add-box
add-cylinder
boolean
save
export
```

如果目标软件的架构非常分散，或者 GUI 与业务逻辑强耦合，生成 harness 的难度会明显增加。

### 5. 是否能独立验证结果

好的 harness 应该能被测试。目标软件最好支持：

- 批处理运行。
- 生成文件。
- 输出日志。
- 打开项目并检查对象。
- 导出标准格式。

FreeCAD 可以生成 `.FCStd` 和 `.step` 文件，因此可以验证：

```powershell
cli-anything-freecad save .\demo.FCStd
cli-anything-freecad export .\demo.step
```

## 三、可以用哪些方式驱动大模型阅读源码

根据目标软件复杂度，可以分几种方式。

### 方式一：一次性生成

适合项目结构清晰、有明显 CLI 或脚本入口的软件。

提示词示例：

```text
使用 CLI-Anything，把 E:\Project\cli_with_anthing\targets\FreeCAD 当作新软件源码，生成一个 agent-harness。不要覆盖旧目录，新建一个输出目录。分析源码入口、脚本 API、后端能力，生成可安装、可测试、支持 JSON 和 dry-run 的 CLI。
```

优点：

- 快。
- 适合第一次打样。
- 能快速得到可运行版本。

缺点：

- 大模型可能只覆盖最明显功能。
- 对复杂软件可能需要后续 refine。

### 方式二：先分析，再生成

适合大型项目，例如 FreeCAD、Blender、GIMP、Godot、KiCad、QGIS 等。

第一步让 Codex 只分析：

```text
请阅读目标源码，找出可用于 CLI-Anything harness 的后端入口、脚本 API、核心对象模型、可测试工作流和风险。先不要写代码。
```

第二步再生成：

```text
根据刚才的分析，生成一个新的 agent-harness，要求支持 JSON、dry-run、状态文件、测试和安装入口。
```

优点：

- 设计更稳。
- 适合复杂目标。
- 能提前发现后端限制。

缺点：

- 轮次更多。
- 需要人工审阅分析结果。

### 方式三：分阶段 refine

适合已有初版 harness 后继续增强。

流程：

```text
第一轮：生成基础 harness。
第二轮：补充更多命令。
第三轮：补测试。
第四轮：连接真实后端。
第五轮：补文档和示例。
```

示例提示：

```text
继续 refine 这个 FreeCAD harness。先盘点已有命令和测试，再找 FreeCAD 源码中高价值但缺失的能力，优先补容易通过 FreeCADCmd 和 Python API 实现的命令。
```

适合逐步做成生产可用工具。

### 方式四：多模型或多 agent 并行分析

适合特别大的项目。

可以让不同 agent 分别分析：

- 构建和可执行入口。
- 脚本 API。
- 文件格式和导入导出。
- 核心数据模型。
- GUI 命令到后端 API 的映射。
- 测试和示例。

最后由主 agent 汇总并生成 harness。

这种方式对 FreeCAD 这类大项目很有价值，因为源码庞大，单次搜索容易被噪声淹没。

### 方式五：从用户工作流反推命令

适合你已经知道目标软件的典型使用方式。

例如你希望 FreeCAD 做：

```text
创建零件 → 添加盒子 → 添加圆柱 → 布尔合并 → 保存 FCStd → 导出 STEP
```

可以把这个工作流直接告诉 Codex：

```text
请围绕这个目标工作流生成 CLI-Anything harness：创建 FreeCAD 文档、添加 Part 基础体、执行布尔操作、保存 FCStd、导出 STEP。优先使用 FreeCADCmd 和 Python API。
```

这种方式生成的 CLI 更贴近实际使用。

## 四、对大模型的要求

生成 CLI-Anything harness 不是简单写几个命令。模型需要具备以下能力。

### 1. 能读大型源码

模型需要能在大源码树中定位关键线索，而不是盲目全量阅读。它应该会优先找：

```text
README
CMakeLists / package config
src/Main
命令行参数解析
脚本 API
插件目录
测试目录
示例脚本
导入导出模块
```

本次 FreeCAD 中，关键线索包括：

```text
src\Main\MainCmd.cpp
src\App\Application.cpp
src\Mod\Part
src\Mod\Mesh
src\Ext\freecad
version.json
```

### 2. 能做架构判断

模型需要判断哪些能力应该走真实后端，哪些只是本地状态。

本次 FreeCAD 的设计是：

- 本地 JSON session 负责 agent 可控的状态、对象列表、undo/redo。
- `scripts.py` 负责生成 FreeCAD Python 脚本。
- `freecad_backend.py` 负责检测和调用 `FreeCADCmd`。
- 真实保存和导出交给 FreeCAD 执行。

这种分层比把所有东西混在一个 CLI 文件里更容易测试和维护。

### 3. 能设计 agent 友好的 CLI

Agent 友好的 CLI 应该具备：

- 子命令清晰。
- 参数稳定。
- 支持 `--json`。
- 支持 `--state-file`。
- 支持 `--dry-run`。
- 错误信息清楚。
- 命令可以组合成工作流。

例如：

```powershell
cli-anything-freecad --json --state-file .\task.json add-box Base --length 40
```

比自然语言式命令更适合 agent 调用。

### 4. 能写测试

模型不能只生成代码，还要生成验证方式。最低要求：

- 单元测试验证状态和脚本生成。
- e2e 测试验证 CLI 入口。
- dry-run 测试不依赖真实目标软件。
- 如果本机有真实后端，再跑真实保存或导出。

本次验证结果：

```text
python -m pytest
5 passed
```

并且真实调用了：

```text
E:\FreeCad\bin\FreeCADCmd.EXE
```

### 5. 能处理版本差异和风险

大模型需要注意源码版本和本机后端版本可能不同。

本次情况：

- FreeCAD 源码 `version.json` 显示 1.2.0 dev。
- 本机 `FreeCADCmd` 输出 FreeCAD 1.1.1。

这意味着 harness 应该先覆盖稳定 API，避免使用太新的源码接口。

## 五、生成 harness 时建议的标准要求

一个合格的 CLI-Anything harness 至少应该包含：

```text
setup.py
cli_anything/<software>/__main__.py
cli_anything/<software>/<software>_cli.py
cli_anything/<software>/core/
cli_anything/<software>/utils/
cli_anything/<software>/tests/
README.md
TEST.md
目标软件分析文档
```

命令能力建议包含：

- `info`：显示后端和环境信息。
- `new` / `open`：创建或打开项目。
- 若干核心编辑命令。
- `list` 或 `status`：查看当前状态。
- `save`：保存目标软件原生文件。
- `export`：导出标准格式。
- `script` 或 `dry-run`：查看将执行的脚本。
- `undo` / `redo`：如果目标软件或本地状态支持。
- REPL：无子命令时进入交互模式。

全局参数建议包含：

```text
--json
--state-file
--dry-run
--timeout
--backend / --executable / --freecadcmd
```

## 六、使用这个项目的推荐方式

### 快速打样

适合先验证目标软件是否能被包装：

```text
让 Codex 读取源码 → 生成最小 harness → dry-run 测试 → 安装 → 跑真实后端
```

示例：

```powershell
cd E:\Project\cli_with_anthing\targets\FreeCAD\agent-harness-fresh-20260520-2100
python -m pip install -e .
python -m pytest
cli-anything-freecad --json info
cli-anything-freecad --dry-run --json save .\demo.FCStd
```

### 真实任务执行

适合让 agent 真的驱动目标软件：

```powershell
cli-anything-freecad --state-file .\task.json new Demo
cli-anything-freecad --state-file .\task.json add-box Base --length 40 --width 20 --height 8
cli-anything-freecad --state-file .\task.json add-cylinder Pin --radius 3 --height 12 --x 20 --y 10
cli-anything-freecad --state-file .\task.json boolean fuse Body Base Pin
cli-anything-freecad --state-file .\task.json save .\demo.FCStd
```

### 继续扩展

如果要增强 FreeCAD harness，优先扩展这些方向：

- 更多 Part 基础体。
- Sketcher 草图命令。
- PartDesign Body / Pad / Pocket。
- STEP、STL、OBJ 等导入导出。
- 打开现有 `.FCStd` 后读取真实对象信息。
- 用 FreeCAD Python API 做更完整的对象检查。

扩展时建议先写测试，再补命令。

## 七、重要风险和限制

### 1. 没有源码时质量会下降

没有源码也可以做 wrapper，但很难知道真实架构和稳定 API。

### 2. 没有 CLI/headless 后端时稳定性会下降

只能通过 GUI 自动化时，容易受窗口、焦点、分辨率、语言和主题影响。

### 3. GUI 功能不一定都有后端 API

有些按钮只是 GUI 层组合动作，需要模型从源码里追踪到底层调用。

### 4. 版本不一致会导致命令失效

源码版本、安装版、插件版本不一致时，脚本 API 可能不同。

### 5. 不要让 harness 重新实现目标软件

如果 harness 开始大量模拟目标软件内部逻辑，就偏离了 CLI-Anything 的目标。正确做法是尽量调用真实后端。

### 6. 大模型需要验证闭环

只生成代码不够，必须安装、测试、dry-run、真实后端验证。否则生成结果可能看起来完整，但不可用。

## 八、判断一个目标软件是否值得做 CLI-Anything 的优先级

优先级高：

- 有源码。
- 有 CLI/headless 模式。
- 有脚本 API。
- 有清晰文档对象模型。
- 有标准导入导出格式。
- 有测试或示例脚本。

优先级中：

- 没有源码，但有完整 SDK。
- 没有 CLI，但有可调用库。
- GUI 和后端有一定分离。

优先级低：

- 只有 GUI。
- 没有源码或 SDK。
- 文件格式封闭。
- 业务逻辑完全写在界面事件里。
- 很难自动验证结果。

FreeCAD 属于优先级高的目标，因为它同时具备源码、`FreeCADCmd`、Python API、清晰文档对象模型和标准 CAD 导出能力。

## 九、本次 FreeCAD Harness 的判断总结

本次生成 FreeCAD harness 的核心判断是：

- 目标源码完整，可以阅读架构。
- `FreeCADCmd` 是最合适的真实后端入口。
- Python API 是最合适的功能调用层。
- 本地 JSON session 适合承载 agent 的步骤状态和 undo/redo。
- `--dry-run` 能保证没有 FreeCAD 后端时也可测试。
- `--json` 是 agent 调用的必要输出格式。
- 第一版应优先覆盖 Part 基础体、布尔操作、保存和导出，而不是一开始就包装整个 FreeCAD。

因此，本次 harness 的设计重点不是“大而全”，而是先打通：

```text
agent 命令 → 本地状态 → FreeCAD Python 脚本 → FreeCADCmd → 真实 FreeCAD 文件
```

这条链路已经验证成功。
