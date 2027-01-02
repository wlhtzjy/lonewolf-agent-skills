# 端到端示例：STANDARD 道缺陷修复

> 示例任务：某脚本 `parse.py` 对空输入抛未处理异常。目标：空输入返回结构化错误而非崩溃。
> 本示例演示 STANDARD 道五步与三个脚本的配合；命令可在本机复跑（Python ≥ 3.10）。

## 1. 摸现状

```text
python parse.py < empty.txt        # 复现：Traceback，退出码 1（未处理异常）
```

记录真实盘面：异常类型、触发输入、影响范围。能自己查的事实不问人。

## 2. 定契约（assets/task-contract.md）

- 目标：空输入返回 `{"ok": false, "error": "empty input"}`，退出码 1。
- 非目标：不改非空输入的既有行为。
- 可证伪完成条件：① 新增测试对空输入断言结构化输出，先跑为红；② 补丁后同测试为绿；③ 既有测试全绿。
- 授权：只改 `parse.py` 与其测试；不动其他文件。

## 3. 做增量

```text
python -m unittest tests.test_parse.TestEmptyInput   # 先红：确认测试真的能失败
# 写最小补丁：入口处判空并返回结构化错误
python -m unittest tests.test_parse.TestEmptyInput   # 后绿
```

决策留痕（追加到决策日志，不改旧行）：

```text
python scripts/decision_log.py --format-row 做增量 "先写失败测试再改实现" "先失败后通过" "两次运行记录" "采纳"
```

## 4. 验收

```text
python -m unittest discover -s tests                 # 全量回归
python scripts/workflow_gate.py assets/workflow-state.json   # 状态结构校验
python scripts/decision_log.py assets/decision-log.tsv       # 日志结构与只追加校验
```

关键声明（“非空行为未变”）由未参与产出的执行者复核：引用原句 + 复跑输出。

## 5. 交底

报实际产物（补丁 + 测试）、证据（红→绿两次输出、全量回归结果）、未测项（真实用户数据分布）、副作用状态（只改两个文件）、待人裁决项（无）。保存门禁记录（`assets/gate-record.md`）与决策日志后交接。

## 逃生阀演示

任一阶段喊停：冻结新副作用 → 核对真实盘面（git diff / 文件哈希）→ 回滚或续跑。续跑从决策日志最后一条恢复，不重问已知信息。
