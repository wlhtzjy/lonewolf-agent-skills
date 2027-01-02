# 任务剧本索引

> 用法：按“适用信号”匹配一个剧本，**只读它所在的那一份**，把步骤抄进待办再按步执行。每个剧本写明你负责什么、怎么做、何时停、回复里必须有什么。剧本只管流程，不替领域专业判断。所有剧本都继承十条硬纪律（`references/discipline.md`）。剧本间转交（如原型→新增能力、取证→修复）时再读目标剧本那份。

| 剧本 | 适用信号（摘要，全文在剧本内） | 读哪份 |
|---|---|---|
| 一 只读调查 | “先别改”“为什么会这样”“怎么运作”“A 和 B 选哪个”；交付任务中明确怀疑问题定义或目标/做法错位 | `references/playbooks/investigate.md` |
| 七 取证诊断 | 现场症状（卡死、泄漏、空转、闪烁）或已有日志、剖析、转储 | `references/playbooks/investigate.md` |
| 十五 架构摩擦扫描 | “哪里最难维护”“结构体检”“架构改善报告” | `references/playbooks/investigate.md` |
| 二 缺陷修复 | 报错、行为不符、回归、偶发故障 | `references/playbooks/bugfix.md` |
| 三 新增能力 | 要一个现在不存在的行为、产物或功能 | `references/playbooks/build.md` |
| 六 原型决策 | 能靠“跑一下”解决的分歧：布局、交互、时序、算法取舍 | `references/playbooks/build.md` |
| 四 重构 | 整理、拆分、合并、迁移接口、零行为变化的等价迁移 | `references/playbooks/refactor.md` |
| 五 指标爬坡 | 耗时、内存、通过率、转化率、错误率、成本要变好 | `references/playbooks/metric.md` |
| 八 多阶段计划 | 要一份跨多个变更单元的计划而不是实施 | `references/playbooks/plan.md` |
| 十三 方案拷问 | 动手前把一个大想法问透，“挑我方案的毛病” | `references/playbooks/plan.md` |
| 十四 问题分诊 | 一批问题单或外部提交要分类、补信息、整理成待办 | `references/playbooks/plan.md` |
| 九 无人值守运行 | “我去睡了”“跑到完成为止”“别停” | `references/playbooks/session.md` |
| 十 暂停 | 明确要求暂停、即将离线、压缩上下文或重启 | `references/playbooks/session.md` |
| 十一 续接接手 | “从上次断点继续”“接手半成品”“我之前在做什么” | `references/playbooks/session.md` |
| 十二 变更落地 | 合并、发布、上线、提交给他人 | `references/playbooks/land.md` |
| 十六 知识采集采访 | 明确要求逐轮提问并把个人经验整理成面向特定读者的可复用知识稿 | `references/playbooks/knowledge-capture.md` |
| 十七 全库潜在缺陷审计 | 明确要求审计整个代码库的潜在缺陷，不只是本次 diff | `references/playbooks/investigate.md` |
| 十八 流程机制变更 | 新增、改造、合并或退役长期运行的流程、规则、检查、审计或自动化 | `references/playbooks/mechanism-change.md` |
| 末节 先设计剧本 | 无剧本适配，或工作大而跨面：大规模迁移、多部分大改动、需离开后回来审计 | `references/playbooks/design.md` |
