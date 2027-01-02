# 评测结果（本版）

| 项 | 状态 |
|---|---|
| 触发用例（`triggers.json`，11 正 / 7 负） | 【未测】仅人工核对过正负例互不重叠 |
| 行为用例（`cases.json`，6 条） | 【未测】 |
| 脚本回归（`tests/test_prompt_lint.py` 9 条） | 已实跑通过（Python 3.11 / Linux，stdlib） |

未测原因：本版只做结构与脚本验证，模型行为与自然触发率需在真实会话中复测。复测时逐条回填 `cases.json` 的 `status` 与证据。
