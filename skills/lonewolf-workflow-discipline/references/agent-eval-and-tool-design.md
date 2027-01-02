# Agent 评测与工具设计（蒸馏增量，2026-12-28）

## Agent 应用构建
- 先分类请求：新应用取能证明工作流的最小可运行实现；已有应用只加最小 agent 层；既往讨论先整理 build brief（确认事实/推断/开放问题分开，不放秘密只提缺失环境变量名，冲突时以最新用户方向为准）。
- 应用契约先行：目标、输入形态、预期输出、工具、状态、审批门、证明工作流的本地命令。从单个 agent、清晰静态 instructions、单次运行开始，工作流证明需要才加 specialists/handoffs/结构化输出/sandbox。
- 工具刻意添加：确定性本地动作做函数工具，副作用窄、schema 明确；sandbox 仅工作区任务（查文件/跑 shell/隔离造产物），普通业务流程用普通 agent 加工具。
- 可运行交付：本地 smoke 命令、样例输入、预期可观察输出；有 UI 接通 agent 路径验核心工作流不只看渲染；服务型应用暴露健康检查端点。收尾分开列 app 文件、eval 文件、部署生成文件，blocker 明说。

## Eval harness
- 跑真实 agent 路径，不 mock、不只测契约。case 矩阵覆盖：happy path、缺证据、升级边界、必需与禁止工具调用、审批门、状态更新、已观察 bug 回归。
- 评结构化输出、工具调用、handoffs、guardrails、trace、事件日志、状态变化、审批行为；不评易变 ID 与精确措辞（措辞是契约时除外）。
- 运行器逐例隔离/重置状态，预先要求所需环境变量名（不打印值），结果写固定文件，失败非零退出。

## 工具（Tool）设计与标注
- 先分类形态再选代码：tool-only / widget / interactive-decoupled / submission-ready，选能满足的最小者并明说。官方 example 优先于自写 scaffold，拷贝后与当前文档对账（名称/描述/标注/CSP/URI 版本）。
- 一工具一件事；描述以使用时机开头；输入显式机器友好（enums、required、bounds）；区分 data-only / render-only / 两者；结构化内容简洁，大或敏感的仅 UI payload 放元数据层。
- 标注按真实行为不凭名称推断，须读实现与被调用 helper：readOnly 仅严格 fetch/list/compute 不改状态才 true，能 create/update/delete/send/enqueue/write 即 false；destructive 能删/覆盖/发不可逆消息交易/撤销权限（含经参数模式）为 true；openWorld 能改公开互联网或外部第三方系统状态为 true，仅封闭私有系统 false；幂等为真才标 idempotent。标注缺失或与行为不符是阻断项，改源码前列明每工具当前值、观察行为、建议值请批准。
- 输入 schema 非严格必需不索取敏感数据；工具名与实际动作相符不暗示未实现能力；描述准确写输入、副作用、用户可见结果；CSP 精确域名，查 wildcard/未用/过宽/缺失。
- 提交类材料：恰好 5 个正例测试（主要工作流与边界，工具名精确）+ 3 个负例（不应触发，含相近超范围）；justification 一句话写实际行为不写标注本身；材料不含 secrets、源码片段、本地路径、request ID、堆栈；评审 findings 单独报告不混入提交文件；缺失 outputSchema 给警告不编造 schema。
- 验证不能只看文件生成：对最小工作仓库契约验证（入口可达、描述清晰、标注准确、本地运行命令），低成本静态检查先行再运行时检查，验重试与重复调用的幂等，明说未跑项。
