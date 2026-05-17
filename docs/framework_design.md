# MVP UI 自动化框架设计

## 目标

框架目标是先用 Qt 5.6 官方示例验证 Windows 桌面 UI 自动化能力，再迁移到真实 MVP 客户端。整体路线分两步：

1. 先把 UI 自动化基础能力做稳：启动、定位、点击、输入、截图、断言、恢复。
2. 再把测试入口抽象成命令和 YAML，让 cli-anything 可以通过稳定命令驱动测试。

核心原则是：业务用例不直接依赖 pywinauto 细节，底层驱动可以替换，测试表达保持稳定。

## 分层架构

```text
pytest / CLI / cli-anything
  -> YAML cases
    -> mvpctl 编排层
      -> drivers 驱动层
        -> Windows 桌面应用
```

### cases

`cases/` 存放 YAML 用例。这里描述“做什么”，不描述“怎么点”。

示例：

```yaml
steps:
  - action: app.launch
  - action: ui.click_text
    text: John Doe, Harmony Enterprises, 12 Lakeside, Ambleton
  - action: assert.letter_text
    contains:
      - John Doe
```

### mvpctl

`mvpctl/` 是动作编排层，也是后续 cli-anything 的主要入口。

- `cli.py`：命令行入口
- `case_runner.py`：解释并执行 YAML 用例
- `app.py`：应用启动、连接、关闭
- `ui.py`：点击、输入、热键等 UI 动作
- `assertor.py`：窗口、文本、正文、OCR 等断言
- `page.py`：页面状态抽象
- `project.py`：项目级业务动作
- `coverage.py`：记录页面和动作覆盖
- `report.py`：记录步骤、截图和报告数据

### drivers

`drivers/` 是底层能力适配层。

- `pywinauto_driver.py`：当前主力驱动
- `ocr_driver.py`：OCR 兜底
- `image_driver.py`：图像匹配兜底
- `flaui_driver/`：预留给 FlaUI/.NET UIA 桥接

当前阶段优先把 pywinauto 做稳。FlaUI 不急着重投入，等真实 MVP 客户端暴露出 pywinauto 难以解决的问题后再补。

### locators

`locators/` 存放菜单、页面和弹窗定位信息。

定位信息和用例分离后，UI 变化时优先改 locator，不改业务用例。

### artifacts

`artifacts/` 存放运行产物。

- `screenshots/`：截图
- `logs/`：日志
- `controls/`：控件树 dump
- `reports/`：测试报告
- `evidence/`：兼容旧 PoC 的证据目录

## 当前验证对象

### Qt Application

基础示例，覆盖：

- 主窗口启动
- 文本输入
- 快捷键
- 新建文件确认弹窗

### Qt Dock Widgets

复杂示例，覆盖：

- 菜单栏
- 工具栏
- Dock 面板
- QListWidget 列表项
- QTextEdit 富文本正文
- 模板重置
- 截图留证

这个示例比基础文本编辑器更接近真实客户端页面结构，因此适合作为后续 MVP 迁移前的复杂 UI 样板。

## cli-anything 驱动策略

不要让 cli-anything 直接生成 pywinauto 脚本。推荐让它调用稳定 CLI：

```powershell
python -m mvpctl.cli run cases\smoke
```

如果需要更细的控制，再扩展明确动作，例如：

```powershell
python -m mvpctl.cli run cases\smoke\MVP_SMOKE_001_launch.yaml
```

动态探索场景使用以下闭环：

```powershell
python -m mvpctl.cli launch qt_dockwidgets
python -m mvpctl.cli observe qt_dockwidgets
python -m mvpctl.cli act qt_dockwidgets click-text "John Doe, Harmony Enterprises, 12 Lakeside, Ambleton"
python -m mvpctl.cli read qt_dockwidgets letter-text
python -m mvpctl.cli close qt_dockwidgets
```

`observe` 会通过 pywinauto/UIA 读取窗口标题、可见文本、按钮、菜单、列表项和控件矩形，并以 JSON 输出。AI 根据这些结构化信息选择下一步 `act`。`read` 用来读取关键业务区域，例如富文本正文。

这样可以把 LLM 的职责限制在“观察结构化状态、选择目标、编排用例、阅读报告”，而不是直接操作脆弱 UI。

## AI 驱动原理

cli-anything 或 AI 本身并不直接观察桌面页面。它的工作方式是调用命令、读取输出、选择下一条命令。

实际观察页面的是框架内部：

```text
AI / cli-anything
  -> python -m mvpctl.cli observe qt_dockwidgets
    -> mvpctl.cli
      -> AppSession
        -> PywinautoDriver.observe()
          -> pywinauto
            -> Windows UI Automation
              -> 桌面程序控件树
```

`PywinautoDriver.observe()` 会读取：

- 当前窗口标题
- 可见文本
- 按钮
- 菜单项
- 列表项
- Dock 子窗口
- 控件类型和矩形
- 截图路径
- 当前允许的动作集合

因此 AI 做决策时看到的是结构化 JSON，而不是像人一样直接看屏幕。

## AI 从哪里开始接入

AI 最合适的接入点是 `mvpctl/cli.py`，也就是命令层。

不建议 AI 直接调用这些底层方法：

```python
control.click_input()
window.descendants()
```

推荐 AI 调用这些稳定命令：

```powershell
python -m mvpctl.cli observe qt_dockwidgets
python -m mvpctl.cli act qt_dockwidgets click-text "..."
python -m mvpctl.cli read qt_dockwidgets letter-text
```

这样底层 UIA、截图、OCR、图像匹配都仍然由框架控制，AI 只负责根据结构化输出选择下一步。

## 固定剧本和动态驱动

框架支持两种模式。

### 固定剧本

固定剧本使用 YAML：

```text
AI 或人编写 YAML -> mvpctl run -> 一次性执行完整用例
```

适合回归测试、烟雾测试和稳定业务流程。

### 动态驱动

动态驱动使用 CLI 闭环：

```text
observe -> act -> read/observe -> act -> close
```

适合探索页面、调试失败、让 AI 生成新用例。

一条动态轨迹跑通后，可以沉淀成 YAML，变成可重复执行的回归用例。

## action 的来源

action 不应该无限开放。框架先定义一组稳定动作，AI 或人只能从这些动作中选择。

当前 YAML 支持：

- `app.launch`
- `ui.click_text`
- `ui.click_button`
- `ui.hotkey`
- `ui.type_text`
- `assert.window_title`
- `assert.visible_text`
- `assert.letter_text`
- `evidence.screenshot`

当前动态 CLI 支持：

- `launch`
- `observe`
- `act click-text`
- `act click-button`
- `act hotkey`
- `act type-text`
- `read title`
- `read visible-texts`
- `read letter-text`
- `close`

如果真实 MVP 客户端需要更高层业务动作，例如“新建项目”“保存项目”“导入文件”，优先在 `mvpctl/project.py` 或 `mvpctl/cli.py` 中封装成明确命令，再暴露给 AI。

## 后续路线

1. 把更多 Qt 示例迁移成 YAML 用例。
2. 为真实 MVP 客户端建立 `configs/app.yaml` 配置。
3. 用 `tools/inspect_uia.py` 采集 MVP 控件树。
4. 把稳定控件沉淀到 `locators/*.yaml`。
5. 增加项目新建、保存、打开、导入、导出等业务动作。
6. 增加截图报告和失败现场恢复。
7. 对 UIA 不可见区域启用 OCR 或图像匹配。
8. pywinauto 不足时再接入 FlaUI bridge。

## 设计取舍

- 先 deterministic，后 LLM planner。
- 先 pywinauto，后 FlaUI。
- 先 YAML smoke，后大规模 regression。
- 先稳定业务动作，后开放低层自由操作。
- 早期 PoC 能力已迁移到新结构，后续不再维护旧包。
