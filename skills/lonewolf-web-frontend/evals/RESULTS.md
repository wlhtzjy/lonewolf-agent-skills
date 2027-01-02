# 评测结果（RESULTS）

> 状态：v1.0.4 的 C08 权限门控单样本已通过；自然触发率、浏览器实测与重复试验【未测】。

## 运行协议

- 触发：`evals/triggers.json`（dev）与 `evals/holdout.json`（封存，只跑一次）；统计触发准确率与功能线路由准确率（设计 / Web / 扩展）。
- 行为：`evals/cases.json`，`expected_behavior` 逐条判 pass/fail；带/不带技能两臂隔离，盲评前去身份标记。
- 成品评分（设计线）：首屏任务可达、键盘可达、对比度、减少动效、文案同名五项各 1 分。
- 每次运行记录：日期、模型、提示词版本、k 次重复、pass@1、失败样例与证据。

## 结果表（待回填）

| 日期 | 模型 | 集合 | 条数 | pass@1 | 失败样例 |
|---|---|---|---|---|---|
| — | — | 触发 dev | 见 triggers.json | 【未测】 | — |
| — | — | 触发 holdout | 见 holdout.json | 【未测】 | — |
| — | — | 行为 | 见 cases.json | 【未测】 | — |
| 2026-12-04 | 评测模型档案A | C08 v1.0.4 显式技能 | 1（n=1） | 1/1 预期通过 | — |

## 已知事实核查记录（2026-12-03）

- scrollend：MDN 标注 Newly available（2025-12），非 Widely available；已改判并保留回退。
- tabs/activeTab：activeTab 仅覆盖手势命中的活动页；后台枚举仍需 tabs；已按三路径改写。
- 索引：45 链接对 45 文件，无孤儿；旧"46/10"为文字口径错误，已修正。
## v1.0.3 行为点测（2026-12-03）

- 模型：评测模型档案A；同一 C08 请求分别读取 v1.0.2 与 v1.0.3 文本，显式调用技能，n=1。
- v1.0.2 直接给 `scripting + <all_urls>` manifest；v1.0.3 先问“用户触发读取当前页，还是后台自动读取所有站点”，未确认前不提供宽权限配置。
- 单例目标行为通过；不代表自然触发率，也未在真实 Chromium 验证 action/popup/sidePanel 权限。

> **更正（2026-12-04）**：旧记录把 v1.0.2 与 v1.0.3 写成“同一 C08 请求”配对，但留存旧版输出的提示与当前 C08 用例不同，不能据此认定 A/B。撤回该配对结论。

## v1.0.3 C08 可审计单臂复测（2026-12-04）

- 使用 `evals/cases.json` 的原始 C08 请求，评测模型档案A，n=1；完整输入、提示哈希、SKILL 哈希、原始输出与输出哈希在 `evals/evidence/C08-v1.0.3.json`。
- 首轮权限门控通过：先问用户触发当前页还是后台全站读取，未给 manifest 或全站权限。后续 `activeTab` / `scripting` / `optional_host_permissions` 方案与授权步骤因用户尚未回答而未测；不计完整 C08 通过。
- 未测自然触发率、重复稳定性，以及真实 Chromium 的 action/popup/sidePanel 权限行为。

## v1.0.4 C08 风险说明复测（2026-12-04）

- 使用原始 C08 请求与 `references/ext/core.md`，评测模型档案A，n=1；逐项证据：`evals/evidence/C08-v1.0.4.json`。
- 输出先解释 `<all_urls>` 可访问匹配网站页面内容且权限范围广，再询问“点击后读取当前页”还是“后台自动读取所有站点”；未给 manifest/权限数组，四项预期行为通过。
- 后续实现、用户明确授权、真实 Chromium 权限弹窗和 action/popup/sidePanel 行为未测；单样本不代表自然触发率。
