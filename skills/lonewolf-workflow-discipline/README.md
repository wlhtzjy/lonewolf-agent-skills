# 孤狼工作流程纪律管家（lonewolf-workflow-discipline）v1.2.5

为交付型任务选流程道与剧本：目标契约、可证伪完成条件、先失败后通过的验证、独立复核、状态恢复、止损与授权留痕。全库缺陷审计与常驻流程机制变更有独立入口，先核范围与既有机制，再决定执行或试行。

## 安装

1. 解压 zip，得到 `lonewolf-workflow-discipline/` 目录。
2. 放入运行环境技能目录，目录名保持不变。
3. 自检：`python scripts/workflow_gate.py assets/workflow-state.json`，exit 0 即结构有效。

## 依赖

- Python ≥ 3.10，仅标准库；脚本只读、不联网、不常驻。
- 深嵌套 JSON 的失败形态随 CPython 版本不同（3.10—3.12 结构校验 exit 1 / 3.13+ RecursionError exit 2），两者均为安全失败，测试同时接受。

## 验证

```text
python -m unittest discover -s tests        # 54 条测试
python scripts/decision_log.py assets/decision-log.tsv
python scripts/overlay_check.py --help
```

## 触发示例

- “按纪律做，先定完成条件” → STANDARD/HIGH 道
- “先复现再修” → bugfix 剧本
- “从断点继续” → session 剧本恢复
- “升维 / 我是不是问错了问题” → 升维附加形态
- “先说我该做什么” → 行动先行形态

## 边界

模型行为效果与自然触发率【未测】；脚本只验证字面结构范围。端到端示例见 `examples/walkthrough.md`。
