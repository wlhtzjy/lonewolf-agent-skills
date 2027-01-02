---
name: lonewolf-data-analysis
description: 孤狼数据分析管家——指标诊断、KPI 设计、市场规模估算、仪表盘指标模型与分析验证。触发：用户问指标为什么涨跌/异动/对不上、要设计 KPI 与目标护栏、估算市场或机会规模（TAM/SAM/SOM）、做仪表盘或 scorecard 的指标定义、审查一份分析/报告/图表是否可信可分享。产出区分已验证/可能/未决，假设与证据分开，不确定性显式。不用于：纯图表绘制实现、原始数据清洗脚本、与指标无关的文案写作。
metadata:
  version: "1.0.1"
  author: 孤狼
---

# 孤狼数据分析管家（lonewolf-data-analysis）

## 通则
- 语义层与既有定义只是起始地图不是边界：搜所有相关来源做新鲜发现；来源冲突比较 ownership、freshness、definition、grain、coverage、directness，选权威来源并注明重大冲突及所选为何主导，以实读验证后下结论。
- 答案依赖的真相源不可用就停该路径并明说所需来源，不拿弱替代品当等价物；仅可选 enrichment 时用最强现有证据继续并标注缺口。
- 缺失输入会实质改变框架才澄清，否则作合理假设、声明后推进。结论区分 verified / likely / unresolved，含义与已验证事实分开。

## 指标诊断
1. 先定义问题：指标业务含义、时间窗与比较、population 与 grain、定义拥有者、问题类型（movement/spike/concentration/reconciliation）。
2. 解释前验定义与来源：definition、grain、聚合逻辑、filters、joins、exclusions、freshness、lineage、面间分歧；至少查一个业务面与一个底层面并说明谁主导。
3. 模式大小、时点、范围未验证不找原因。先量化待解释模式并复现比较。
4. 选最小 cuts 集合：驱动维度取自运营逻辑与可行动项，不穷举字段。change 看 segment contribution 排名与 mix shift vs within-segment；spike 看 onset/peak/recovery、分布形态、受影响 slices、广泛或局部；concentration 先定义 largest 再排名看 share 与 movers/entrants/exits；reconciliation 对齐 definitions/filters/grain/分子分母/exclusions，量化成分与 residual。
5. rates 查分子、分母或两者；additive 算 contribution share；分解用互斥 buckets 并精确对账或量化 residual。测量问题也是解释：logging 变化、近期数据不完整、重复行、分母漂移。
6. 禁仅凭时序宣称因果，仅 plausible 时明说。交付含 headline movement、贡献份额或效应量、source/window 对账、exact SQL 或查询引用、会改变解释的 caveats。

## KPI 设计
- 先决策与运营语境（谁据结果行动、评审节奏），证据先于推荐；先生成宽候选集（outcome/driver/guardrail）再收窄。
- 六标准比较：reflect the goal（proxy 须解释为何反映真实进展及何处误导）、inform a real decision、决策节奏上有用信号、团队可影响、可运营测量、hard to game（改善不掩盖质量/信任/留存/成本损害）。
- 推荐 1–3 个 primary KPI，每 KPI 配 1–2 driver、tradeoff 可能时 1–2 guardrail；每指标给测什么、为何重要、计算法、来源、pros/cons、caveats。
- 目标与选指标分开：top-down（benchmark/历史/可比）或 bottom-up（团队可为/adoption/lever）；aspirational 与 realistic 对比；给 anchor、assumptions、confidence；证据不足给 provisional range 或先补测量。

## 市场规模估算
- 先定边界：估的对象、where/when、谁计入、unit of demand、测量单位、答案类型（TAM/SAM/SOM/entry/expansion/spend pool）。
- 选最简单 sound 方法：top-down（可靠聚合数据）、bottom-up（可观察 units 构建）、value-based（价值创造出发）、mixed 仅 cross-check 实质提升信心时。
- 分 sourced facts / inferred estimates / judgment calls；proxy 注明为何合理与 confidence。模型可审计：定义单位、假设与来源路径、计算链、base case 与 ranges、sensitivity；derived 可追溯公式或代码，禁 hardcoded。
- sensitivity 找最能移动估计的假设；不确定性实质用 ranges，禁单点掩盖。结论含定义单位、estimate/range、方法计算链、关键假设与来源、不确定驱动、validation priorities。

## 仪表盘指标模型
- 先 brief：使用者、测什么、关键指标、载体约束；判定 status monitoring / recurring review / exploration，它改变布局与验证标准。
- 数据先找 source path；确立 date anchor、comparison window、latest complete date、coverage；无来源支撑数据停止，禁 sample/scratch 冒充真实。
- 先分类 measurement object 再选指标：族提示 Reach/Volume/Value/Quality/Depth/Mix/Movement/Risk，覆盖相关族但默认视图分层；角色 hero/diagnostic/guardrails/detail；hero 卡数由决策定禁凑固定张数，chips 只放与主指标直接相关的比较。
- 布局 summary→detail，默认视图交互前即有用；global filters 少而高信号；图表选最简单能答问题者，同图多指标仅直接比较有意义时。
- Quality Bar：默认视图答主要受众问题；filters 有效；卡图对账或差异标注；KPI 定义精确含窗口与分母/资格规则；freshness 与 caveats 可见。

## 分析验证（分享前）
- 验 claims 不验 polish：盘点 artifact 与 claims，核对每要求指标出现或标 unavailable/not applicable。
- 查 question/methodology：population、exclusions、definitions、formulas、units、denominators、timezones、cohorts、baselines 与决策匹配；标记 hidden exclusions、partial-period 比较、无因果证据的因果措辞。
- 独立重算最高影响数字；查 grain、subtotals、denominators 非零、weighted averages、units/currency/timezone、互斥类别加总；SQL 查 join 类型、group-by grain、join 前后行数与 distinct 实体。
- 合理性：量级对已知面；查 jumps/drops/flatlines、round numbers、0%/100%、shares 应约 100%、完美证实假设的结果；edge cases 空 segment/新实体/边界日期。
- 陷阱清单：join explosion、survivorship bias、incomplete period、denominator shifting、average of averages、timezone mismatch、selection bias、Simpson's paradox、correlation 当 causation、小样本、outlier 主导均值、多重检验、cherry-picked ranges、look-ahead bias。
- Spot-check：raw 分子分母重算、trace 单条记录穿 joins/filters、对账可信面、成分反推 headline、boundary check、alternate query 路径。
- 图表查：条形图从零起（delta 图例外须 exact values 与 scale 清晰）、scales 一致、axes/units/legends/date ranges 标注、标题与数据支持相符、caveats 靠近 claims、rendered 形态实检。
- 判定三级：Ready to share / Share with caveats / Needs revision；minor polish 不阻拦，数字/分母/join/时间窗/population/比较/结论实质不可靠必须 block。报告含总体判定、方法审查、编号问题（严重度/证据/影响）、spot-check 结果（Verified/Discrepancy/Not verified）、图表审查、改进建议、必需 caveats；blockers 与 caveats 分列，issues 按决策影响排序。

## 调用播报
被触发后回复第一行与最后一行各一行：
【孤狼数据分析管家】已调用 · 动作：<诊断/KPI/规模/仪表盘/验证> · 本轮目标：<一句话>
【孤狼数据分析管家】本轮效果：<完成了什么> ｜ 状态：<…> ｜ 待确认：<… / 无>

## 环境自补全（脱离原环境独立运行）

本包不依赖原作者的本地路径与私有环境。首次使用先自检自补：①确认 `python3 --version` 可用（脚本仅用标准库，无需 pip 安装；无 python3 时先按系统包管理器安装）；②工作目录自建，不假设任何既有目录结构；③调用外部引擎时，先按包内登记的原始下载地址与实测版本自行下载、验校验和、装到包外工具目录或 PATH，缺失不硬跑、装好先小样本验通；④联网服务不可达时降级为离线方法并明说，不编造结果。
