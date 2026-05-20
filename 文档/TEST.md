# 测试计划

这个 harness 的设计目标是：即使没有编译 FreeCAD，也可以验证大部分命令行为。

## 单元测试

`cli_anything/freecad/tests/test_core.py`

覆盖内容：

- session 创建和基础几何体插入。
- undo / redo 栈行为。
- Part 基础对象和保存目标的脚本生成。
- 从源码 `version.json` 读取后端信息的 fallback 逻辑。

## 端到端测试

`cli_anything/freecad/tests/test_full_e2e.py`

覆盖内容：

- 通过 subprocess 调用模块入口。
- 使用 `--dry-run`，因此不依赖 FreeCAD 编译产物。
- 验证 JSON 输出和生成的 FreeCAD Python 脚本内容。

## 手动验证

在当前目录执行：

```powershell
python -m pip install -e .
python -m pytest
cli-anything-freecad --json info
cli-anything-freecad --dry-run --json new Demo
cli-anything-freecad --dry-run --json add-box Box --length 10 --width 20 --height 30
cli-anything-freecad --dry-run --json save .\demo.FCStd
```

如果本机已经安装或编译了 `FreeCADCmd`，可以显式指定路径：

```powershell
cli-anything-freecad --freecadcmd C:\Path\To\FreeCADCmd.exe save .\demo.FCStd
```
