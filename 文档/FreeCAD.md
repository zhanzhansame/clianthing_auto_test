# FreeCAD CLI-Anything Harness

目标软件：FreeCAD

源码路径：`E:\Project\cli_with_anthing\targets\FreeCAD`

这个 harness 把 FreeCAD 的常见文档自动化能力包装成一个有状态命令行接口。Agent 可以用小步骤创建模型、查看对象、撤销/重做操作，然后调用真实的 FreeCAD 后端保存或导出结果。

## 后端映射

FreeCAD 在 `src/Main` 中提供控制台程序 `FreeCADCmd`，运行模式逻辑位于 `src/App/Application.cpp`。本 harness 会在可用时调用 `FreeCADCmd`，并把生成的 Python 脚本交给 FreeCAD 执行。

脚本主要使用这些 FreeCAD 原生模块：

- `FreeCAD` / `App`：文档创建、打开、事务、重计算、保存。
- `Part`：基础实体、布尔特征。
- `Import`：STEP 等中性 CAD 格式导出。

如果当前环境找不到 `FreeCADCmd`，命令仍然会更新本地状态，并且可以通过 `--dry-run` 返回生成的 FreeCAD Python 脚本。这样即使没有编译 FreeCAD，也能测试 harness 的命令行为和脚本生成逻辑。

## 命令设计

- `new`：创建新的 session 文档。
- `open`：把 session 指向已有 `.FCStd` 文件。
- `add-box`、`add-cylinder`、`add-sphere`：添加 FreeCAD Part 原生对象。
- `boolean`：用 `fuse`、`cut`、`common` 做布尔组合。
- `list-objects`：查看当前本地对象模型。
- `save`：生成并可选执行 FreeCAD 保存脚本。
- `export`：生成并可选执行 FreeCAD 导出脚本。
- `run-python`：通过 `FreeCADCmd` 执行已有 Python 脚本。
- `script`：把当前 session 对应的 FreeCAD Python 脚本写入文件。
- `undo`、`redo`：在本地 session 快照之间撤销和重做。
- 不带子命令运行时进入 REPL 交互模式。

## JSON 契约

所有命令都支持全局参数 `--json`，用于返回机器可读结果。结果至少包含：

- `ok`：命令是否成功。
- `action`：执行的动作名称。
- `state`：当前 session 状态，视命令而定。

调用后端时还会包含：

- `backend.available`：是否找到了真实的 `FreeCADCmd`。
- `backend.dry_run`：是否没有启动外部 FreeCAD 进程。
- `backend.script`：dry-run 或失败时生成的 FreeCAD Python 脚本。

## 当前限制

当前版本重点覆盖 headless 文档自动化和 Part 工作台实体建模。纯 GUI 工作台动作暂未包装。真实保存和导出需要本机已安装或已编译可用的 FreeCAD 运行时。
