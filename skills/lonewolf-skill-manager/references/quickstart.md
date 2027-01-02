# 零上下文起步（30 秒定动作）

> 给无任何前置上下文的代理：只凭本文件与主入口即可对典型请求定出第一步；细则按需加载对应 references。前置条件不猜，缺失反问一次。投入档位未指定用标准档并明示用户。

## 路由表（用户原话 → 动作 → 闸门 → 第一步；主入口速查的展开）

| 用户原话含 | 动作 | 闸门 | 第一步 |
|---|---|---|---|
| "合规吗 / 格式对不对" | 检测线·合规 | **G2 安装门**（硬） | 加载 `references/conformance.md` |
| "能不能装 / 安全吗 / 审查一下" | 检测线·安全 | **G2 安装门**（硬） | 跑盘点脚本取机械事实 → 加载 `references/review.md` 做八类信号扫描 |
| "做得怎样 / 评测 / 评分 / 测一下 / 触发准不准 / 能不能交付" | 评测线 | **G3 交付建议门**：建议外部交叉评测 | 复用 `evals/` 用例，补 2—3 正向 + 1—2 诱饵请用户确认 → 加载 `references/evaluate.md` |
| "有哪些技能 / 变了什么 / 整体状况" | 盘点线 | 落盘即盘点（含 token 预算） | `python scripts/skill_inventory.py <工作区根> --out <基线.json>`；单技能根加 `--expect-skill`；禁命令行时导入模块调用 `skill_inventory.main([...])`，返回值即退出码（见 inventory.md） |
| "做个技能 / 把材料蒸馏成技能" | 创建线 | **G1 落盘门**（硬）：盘点 `--expect-skill` exit 0 | (g, S, C) 规范化，缺失反问 → 加载 `references/create.md` |
| "对齐标准架构 / 改造这个老技能" | 标准化线 | 冻结基线 + 漂移对账 | 冻结基线（命令模板见 standardize.md 第 2 节）→ 差距诊断 |
| "迭代所有技能 / 迭代某技能 / 来源更新了吗" | 迭代分支 | 按来源查询，有更新才增量写入 | 读工作区来源档案 → 加载 `references/iterate.md` |
| "优化 / 迭代一下 / 改进已有技能" | 优化线 | 写后指纹复核 | 无评测先走评测线 → 加载 `references/optimize.md` |
| "把刚才的流程存成技能 / 生成测试 / 搜索安装技能" | 合并承接 | 按所落功能线 | 加载 `references/absorb.md` 定功能线与执行手段 |
| "发布 / 共享 / 移交别人" | 公共化线 | 发布前检查 + 出师六问 | 前提核查四问，任一不成立即停 → 加载 `references/polish.md` |
| "安装 / 更新 / 退役" | 生命周期 | 祈使句授权 | 确认祈使句授权（疑问句不构成）→ 加载 `references/lifecycle.md` |
| "这批技能整体怎样" | 治理线 | 人保留删除与价值裁决 | 加载 `references/governance.md` |
| "改名 / 加孤狼前缀 / 换展示名 / 换创建者" | 改名（标准化线 + 优化线） | 四处同步 + 盘点 + 台账 update | 冻结基线 → 目录与 `name` 同步改 → 展示名与触发词同步改 → 盘点 + 合规核对 → 台账 `action=update`（细则见 `references/naming.md`） |
| 任一动作完成 | 台账 | 无记录=未发生 | 加载 `references/registry.md` 追加记录 |

**不触发**：与技能资产无关的文件管理、非技能文档写作——只答边界与交还路径，不加载任何细则。

## 最小加载集（省算力：一次只加载当前动作必需的细则，不预读全包）

| 动作 | 必需加载 | 按需追加 |
|---|---|---|
| 盘点 / 漂移 | inventory.md | 对账台账时 registry.md |
| 合规核对 | conformance.md | 判决入账 registry.md |
| 安全审查 | review.md | 目检脚本后实跑 |
| 创建 | create.md（落盘前加 naming.md、selfcontained.md） | 蒸馏 distill.md；前置审查 review.md；架构 standardize.md；写触发前 evidence.md §1—§2；交付评测 evaluate.md + cross-review-prompts.md，输出评测再加 evidence.md §2—§4；入账 registry.md |
| 评测 | evaluate.md | 按 evidence.md §0 只加载命中章节；投喂包 cross-review-prompts.md |
| 优化 | optimize.md | 无评测先走 evaluate.md；输出 / 声明 / 反馈信号命中时只加载 evidence.md 对应节 |
| 标准化 | standardize.md | 核对 conformance.md；自包含口径 selfcontained.md；命名 naming.md |
| 公共化 | polish.md | 验证门 conformance.md；署名与命名 naming.md；有强声明时 evidence.md §5 |
| 生命周期 | lifecycle.md | 安装前审查 review.md；入账 registry.md |
| 治理 | governance.md | 盘点脚本；有明确反馈时 evidence.md §6 |
| 改名 | naming.md | 冻结基线 standardize.md 第 2 节；入账 registry.md |
| 台账 | registry.md | — |

**检索纪律（找技能/找细则时）**：先把用户意图翻译成能力原语再查——查「确认弹窗」而不是照抄业务原话；查询词 2–5 个、动词+对象，去掉框架名与业务名词，多能力拆开逐个查。索引/搜索结果弱时只换词重查一次，再落分类清单逐项核；无匹配就如实报无匹配，不硬取无关技能或细则凑数。取用前核对触发边界与本任务是否真对口，取错比不取更贵。

主入口常驻；本文件定动作与第一步；细则按上表一次一份，跨线动作再追加，不预读全包；主入口目标 ≤120 行、≤5 KB，以脚本实测为准。命中主入口排除面时不进入本表：不加载 references / 脚本，只答边界与交还路径，不引用按需层条款。

## 三个前置条件（缺失反问一次，不猜）

1. **目标路径**：`<技能包路径>` 或 `<工作区根>` 未提供则反问一次，不猜目录。
2. **台账**：`skill-registry.jsonl` 缺失时在工作区根建空台账并首记 `action=inventory`（见 registry.md「首次建账」）；未见到真实台账文件前，任何「台账已记」检查项不得勾选，标「待建账」。
3. **档位**：投入档位未指定用标准档并明示用户；快速档合并确认关卡须显式留痕。投入档只约束本次成本；资产风险级按 `references/evidence.md` 另判，高信任 / 高权限 / 公开声明不得被快速档降门。

## G3 外部评测状态卡（建议项；投喂后不必停等）

```text
外部评测：未做 / 已投喂待回填 / 已回填 <N> 路
当前判决：<判决>（证据封顶：外部验证 / 未经外部验证 / 设计态）
下一步：可直接交付；回填到达后按 cross-review-prompts.md 交叉判定规则补记台账
```

外部评测是建议，不是闸门：用户不做或只有单路时如实申报，照常交付；不以对话内自查冒充第三方评测。外部评测若回填「不合格 / 拒绝」，其阻断结论有效。
