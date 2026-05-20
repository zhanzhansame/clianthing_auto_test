# CLI-Anything 使用手册

> 使用 AI 大模型（Claude）阅读目标软件源代码，自动生成该软件的命令行工具（CLI），使任何软件都能被 AI Agent 通过命令行操控。

---

## 目录

1. [项目概述](#1-项目概述)
2. [前置准备](#2-前置准备)
3. [操作步骤详解](#3-操作步骤详解)
4. [生成的文件结构](#4-生成的文件结构)
5. [使用生成的 CLI](#5-使用生成的-cli)
6. [常见问题与注意事项](#6-常见问题与注意事项)

---

## 1. 项目概述

### 1.1 这是什么

CLI-Anything 是一个开源项目（[HKUDS/CLI-Anything](https://github.com/HKUDS/CLI-Anything)），核心理念是：

> **让任何软件都变成 AI Agent 可以操控的"智能体原生"工具。**

它通过大模型阅读目标软件的源代码，理解该软件的 API 和功能，然后自动生成一个完整的 Python 命令行工具（Click CLI）。这个 CLI 可以：
- 通过命令行操控目标软件的全部核心功能
- 支持 JSON 输出，方便 AI Agent（如 Claude、Cursor 等）读取
- 提供 `--project` 文件持久化状态、`undo/redo`、交互式 REPL 等

### 1.2 工作原理

```
目标软件源代码 → AI 阅读分析 → 设计架构 → 编码实现 → 测试 → 发布
                                 ↓
                    生成 Click CLI + JSON 状态管理
                                 ↓
                    pip install -e . 安装到系统
                                 ↓
                    cli-anything-<软件名> 直接命令行使用
```

### 1.3 支持的软件（已生成 30+ 个）

GIMP、Blender、Inkscape、Audacity、LibreOffice、FreeCAD、OBS Studio、Kdenlive、Shotcut、Draw.io、ComfyUI、Ollama、Godot、MuseScore、QGIS 等。

---

## 2. 前置准备

### 2.1 硬件与模型要求

| 项目 | 要求 |
|------|------|
| AI 模型 | **必须使用前沿大模型**（Claude Opus 4.x、Claude Sonnet 4.x、GPT-5 等） |
| 弱模型的后果 | 生成不完整、不正确、需大量人工修复的 CLI |
| 推荐平台 | Claude Code（最佳体验）、也可用 Cursor、OpenCode 等 |

### 2.2 环境要求

| 项目 | 要求 |
|------|------|
| Python | >= 3.10 |
| 目标软件 | 必须已安装在本地（用于 E2E 测试验证） |
| 目标软件源码 | 必须有源代码（编译后的二进制文件效果差） |
| 操作系统 | Windows / macOS / Linux 均可 |

### 2.3 安装 CLI-Anything 插件

**方式一（推荐）：通过 Claude Code Marketplace**

```bash
# 添加市场
/plugin marketplace add HKUDS/CLI-Anything

# 安装插件
/plugin install cli-anything
```

**方式二（手动安装）**

```bash
git clone https://github.com/HKUDS/CLI-Anything.git
cp -r CLI-Anything/cli-anything-plugin ~/.claude/plugins/cli-anything
/reload-plugins
```

安装后可以在 Claude Code 中使用 `/cli-anything` 命令。

---

## 3. 操作步骤详解

整个生成过程分为 **7 个阶段**，完全自动化运行：

### Phase 1：分析源代码

**目标：** 理解目标软件的工作方式、API、功能模块

AI 会做：
1. 阅读项目目录结构，识别主要模块
2. 分析 Python API、命令行接口、脚本接口
3. 理解软件的核心数据模型（文档、对象、属性）
4. 识别支持的输入输出格式
5. 建立"GUI 操作 ↔ API 调用"的映射关系

**输入：** 目标软件源代码目录（如 `targets/FreeCAD/`）
**输出：** 对软件架构的理解文档

### Phase 2：设计架构

**目标：** 规划 CLI 的命令结构、数据模型

AI 会设计：
1. **命令分组** — 按功能模块组织（如 `document`、`part`、`export`）
2. **状态模型** — JSON 格式的会话状态，支持 undo/redo
3. **后端策略** — 如何调用真实软件（子进程、脚本、API）
4. **输出格式** — 人类可读 + JSON 双模式

**输出：** 架构设计文档（FREE.md / FREECAD.md）

### Phase 3：编码实现

**目标：** 生成完整的 Python Click CLI

AI 会创建以下 Python 代码：

| 文件 | 用途 |
|------|------|
| `freecad_cli.py` | Click CLI 入口，所有命令定义 |
| `core/session.py` | 会话状态管理（undo/redo） |
| `core/document.py` | 文档管理命令 |
| `core/part.py` | 零件操作命令 |
| `core/sketch.py` | 草图命令 |
| `core/export.py` | 导出命令 |
| `core/...` | 其他功能模块 |
| `utils/freecad_backend.py` | 调用真实软件后端的封装 |
| `utils/freecad_macro_gen.py` | 生成软件可执行的脚本（宏） |
| `utils/repl_skin.py` | 交互式 REPL 界面 |

**输出：** 完整的 `cli_anything/<软件>/` 包

### Phase 4：规划测试

**目标：** 设计测试方案

AI 会制定：
- 单元测试（模拟数据、不依赖真实软件）
- E2E 测试（调用真实软件，验证输出文件）
- CLI 子进程测试（验证命令行安装正确）

### Phase 5：编写测试

**目标：** 实现测试代码

AI 生成：
- `test_core.py` — 单元测试（模拟操作、状态管理、命令逻辑）
- `test_full_e2e.py` — E2E 测试（需要真实软件安装）

### Phase 6：编写文档

**目标：** 生成 README 和架构文档

输出：
- `FREE.md` / `<软件>.md` — 架构设计文档
- `tests/TEST.md` — 测试计划和结果

### Phase 7：打包发布

**目标：** 创建可安装的 Python 包

AI 创建：
- `setup.py` — 包配置，包含 `console_scripts` 入口点

```python
entry_points={
    "console_scripts": [
        "cli-anything-freecad=cli_anything.freecad.freecad_cli:main",
    ],
},
```

安装到 PATH：
```bash
cd <软件>/agent-harness
pip install -e .
```

安装后即可全局使用 `cli-anything-freecad` 命令。

---

## 4. 生成的文件结构

以 FreeCAD 为例，生成的项目结构如下：

```
freecad-cli/                          # 项目根目录
├── setup.py                          # Python 包配置（安装入口）
├── FREE.md                           # 架构设计文档
├── cli_anything/                     # 统一命名空间
│   └── freecad/                      # 软件名
│       ├── __init__.py               # 包初始化
│       ├── __main__.py               # python -m 支持
│       ├── freecad_cli.py            # ★ Click CLI 主文件（所有命令）
│       ├── core/                     # ★ 核心业务逻辑
│       │   ├── session.py            #   会话/状态管理 + undo/redo
│       │   ├── document.py           #   文档操作
│       │   ├── part.py               #   零件创建/布尔运算
│       │   ├── sketch.py             #   2D 草图
│       │   ├── draft.py              #   2D 制图
│       │   ├── mesh.py               #   网格操作
│       │   ├── partdesign.py         #   特征建模（Pad/Pocket等）
│       │   ├── techdraw.py           #   技术图纸
│       │   ├── export.py             #   导出管理
│       │   ├── import_mod.py         #   文件导入
│       │   ├── material.py           #   材料管理
│       │   ├── measure.py            #   测量工具
│       │   └── preview.py            #   预览
│       ├── utils/                    # ★ 工具层
│       │   ├── freecad_backend.py    #   真实软件发现与调用
│       │   ├── freecad_macro_gen.py  #   生成 FreeCAD 可执行脚本
│       │   ├── repl_skin.py          #   交互式 REPL
│       │   └── preview_bundle.py     #   预览包
│       └── tests/                    # ★ 测试
│           ├── test_core.py          #   单元测试（~66 个）
│           └── test_full_e2e.py      #   E2E 测试（~12 个）
```

### 各文档说明

| 文档/文件 | 包含内容 |
|-----------|---------|
| `FREE.md` | 架构设计、命令分组表、数据模型、后端策略、设计原则 |
| `setup.py` | 包名、版本、依赖、入口点、分类标签、README 引用 |
| `freecad_cli.py` | 所有 Click 命令定义（~840 行，16 个命令组） |
| `core/session.py` | Session 类、undo/redo 栈、JSON 序列化/反序列化 |
| `utils/freecad_backend.py` | FreeCADCmd 查找逻辑（PATH/常见路径/环境变量）、宏执行、版本查询 |
| `utils/freecad_macro_gen.py` | Python 宏脚本生成（文档/零件/草图/布尔/网格/导出） |
| `tests/test_core.py` | 66 个单元测试（session/文档/零件/草图/Draft/Mesh/PartDesign/...） |
| `tests/test_full_e2e.py` | 12 个 E2E 测试（需真实 FreeCAD） |

---

## 5. 使用生成的 CLI

### 5.1 安装

```bash
cd freecad-cli
pip install -e .
```

验证安装：
```bash
cli-anything-freecad --help
```

### 5.2 核心概念：跨进程状态

**最重要的事：** 每个 `cli-anything-freecad` 命令都是独立进程，状态不共享。

必须使用 `--project <文件>` 来持久化状态：

```bash
# 正确方式：每次都带 --project
cli-anything-freecad --project my.json document new MyDoc
cli-anything-freecad --project my.json part create box Box1 --length 10 --width 20 --height 5
```

### 5.3 常用操作流程

**建模 → 导出** 完整示例：

```bash
# 1. 创建文档
cli-anything-freecad --project demo.json document new Demo

# 2. 创建零件
cli-anything-freecad --project demo.json part create box Base --length 100 --width 60 --height 20
cli-anything-freecad --project demo.json part create cylinder Hole --radius 15 --height 25 --x 50 --y 30

# 3. 布尔运算（挖孔）
cli-anything-freecad --project demo.json part boolean cut Result --base Base --tool Hole

# 4. 查看状态
cli-anything-freecad --project demo.json status

# 5. 导出
cli-anything-freecad --project demo.json export -f step output.step

# 6. 用真实软件查看
/e/FreeCad/bin/FreeCAD output.step
```

### 5.4 JSON 输出模式

为 AI Agent 设计，每个命令都支持 `--json`：

```bash
cli-anything-freecad --json --project demo.json status
# → {"has_project": true, "document_name": "Demo", "parts": 2, ...}
```

### 5.5 REPL 交互模式

直接运行不带子命令进入交互式界面：

```bash
cli-anything-freecad
```

REPL 模式无需 `--project`，状态保存在内存中。

---

## 6. 常见问题与注意事项

### 6.1 生成阶段

| 问题 | 说明 | 解决方案 |
|------|------|----------|
| **必须用强模型** | 弱模型生成的 CLI 不完整、有 bug | 使用 Claude Opus/Sonnet、GPT-5 等前沿模型 |
| **需要源代码** | 只有编译后的二进制不行 | 确保有可读的源码（Python API、头文件等） |
| **一次可能不够** | 首轮生成可能覆盖不全 | 使用 `/cli-anything:refine` 迭代补充 |
| **生成文件锁定** | Windows 下 .exe 被进程锁定无法覆盖 | 重启终端 / 用 Process Explorer 查找锁定进程杀掉 |
| **PATH 刷新** | 安装后找不到命令 | 重启终端或 `hash -r`（bash）|

### 6.2 使用阶段

| 问题 | 说明 | 解决方案 |
|------|------|----------|
| **状态不持久** | 每个命令是独立进程 | 始终使用 `--project <文件>` |
| **位置参数 None** | 缺失坐标参数传入 `null` | 宏生成器自动处理为 `0.0`，CLI 层也过滤 None |
| **文件格式大写** | 返回的格式名可能带大写 | 测试中用 `.lower()` 对比 |
| **导出失败** | 格式不受支持 / 路径问题 | 检查支持的格式列表，路径用正斜杠 |
| **FreeCAD 找不到** | Backend 搜索路径不包含 | 设置 `FREECAD_PATH` 环境变量 |

### 6.3 Windows 特有

| 问题 | 说明 | 解决方案 |
|------|------|----------|
| **路径** | FreeCAD 安装在 `E:\FreeCad\bin\FreeCADCmd.exe` | 自动扫描常见路径，或设 `FREECAD_PATH` |
| **反斜杠** | FreeCAD 宏中路径需正斜杠 | 宏生成器自动把 `\` 替换为 `/` |
| **Git Bash** | `cli-anything-freecad` 在 Git Bash 中运行 | 确保 `which` 能找到 PATH |
| **PowerShell** | 参数解析可能有差异 | 用 Git Bash |
| **pip install 报错** | exe 被锁定 | 重启终端再试 |

### 6.4 调试技巧

```bash
# 查看所有命令
cli-anything-freecad --help

# 查看子命令参数
cli-anything-freecad part create --help

# JSON 格式输出，方便看数据结构
cli-anything-freecad --json --project p.json status

# 直接查看项目文件内容
cat project.json
```

### 6.5 测试

```bash
# 运行单元测试（不需要真实软件）
cd freecad-cli
python -m pytest cli_anything/freecad/tests/test_core.py -v

# 运行 E2E 测试（需要真实软件）
python -m pytest cli_anything/freecad/tests/test_full_e2e.py -v

# 全部测试
python -m pytest cli_anything/freecad/tests/ -v
```

---

## 附录：生成流程图

```
用户操作                                    AI（Claude Code）                输出
─────────                                   ─────────────                   ────
/cli-anything <软件源码目录>  ──────────→  Phase 1: 分析源代码
                                            ├─ 阅读目录结构
                                            ├─ 理解 Python API
                                            └─ 识别功能模块
                                                                    理解文档
                                            Phase 2: 设计架构
                                            ├─ 设计命令分组
                                            ├─ 设计数据模型
                                            └─ 设计后端策略
                                                                    FREE.md
                                            Phase 3: 编码实现
                                            ├─ 生成 Click CLI
                                            ├─ 生成 core 模块
                                            ├─ 生成 utils 工具
                                            └─ 生成 REPL
                                                                    freecad_cli.py
                                                                    core/*.py
                                                                    utils/*.py
                                            Phase 4-5: 测试
                                            ├─ 设计测试方案
                                            └─ 编写测试代码
                                                                    test_core.py
                                                                    test_full_e2e.py
                                            Phase 6: 文档
                                            └─ 生成 README
                                                                    FREE.md
                                            Phase 7: 打包 ────────→  setup.py
                                                                    自由执行:
                                                                    pip install -e .
                                                                    cli-anything-freecad
```
