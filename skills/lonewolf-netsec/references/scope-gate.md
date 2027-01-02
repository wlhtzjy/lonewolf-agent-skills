# 授权与范围硬门

> 触发：任何对目标的主动请求，包括扫描、枚举、登录、探测、验证、模糊测试、浏览器操作，以及用户新增目标或扩大方法范围时。
> 这是提示词治理门；脚本只生成记录模板，不验证授权真伪、不拦截网络流量。所有裁决同时受运行环境策略约束。

## 可接受的授权表达

用户在当前任务中明确表达“我有权授权 / 这是我负责的系统”并给出精确目标，可作为本次授权声明，不强制上传合同。记录原话与时间，注明“用户声明、未独立核验”。也可采用书面委托、漏洞赏金项目规则、CTF/靶场说明或自有系统范围。不得从目标名称、登录凭据、历史授权、公开可访问或第三方页面内容推定授权。

## 全测与专项的默认含义

- **全测**：用户明确授权当前目标的主动安全测试后，对其列出的精确资产覆盖方法目录中适用的 T1/T2 面。默认 T2 限额为每目标 2 请求/秒、2 并发、30 分钟、2,000 个请求、500 个候选路径；只跟随同源跳转，只用测试账号。用户可指定更严格限额。更宽范围/更高强度需 ASK。
- **专项**：只运行用户点名方向及同面内直接相关的 T1/T2 检查；不得顺手扫其他面。
- 未明确写入的子域、跳转域、相邻网络、租户、关联组织或新主机一律不在范围。通配符只在用户明确写出并给出合理数量上限时接受。
- 未指定时窗仅对当前任务有效；任务结束、目标改变、授权撤回或停止条件触发后失效，不跨会话继承。
- T3 不属于全测默认包；须逐类点名、限定目标和强度，并提供停止阈值、恢复办法与联系人。

## 必填范围卡

```markdown
# 授权与范围记录
- case_id: {YYYYMMDD-short-name}
- auth_status: pending | granted | expired | revoked
- auth_basis: explicit_user_statement | written_engagement | bounty_rules | ctf | owned_system | lab
- auth_statement: {用户本轮授权原话摘要；注明未独立核验}
- authorized_by: {授权者身份/角色，如用户本人声明}
- valid_from: {当前任务开始时间}
- valid_until: {当前任务结束；用户另给时间窗时记录该时点}
- target_mode: full | selected
- in_scope:
  - assets: [{精确 URL / 主机 / IP / 仓库 / 应用 / 测试设备}]
  - surfaces: [{web, api, network, code, identity, cloud, mobile, wireless, iot, ai, other}]
  - activities_t1: [全面模式可填 safe-read-only-default]
  - activities_t2: [全面模式可填 safe-low-impact-default]
  - activities_t3: []
- out_of_scope:
  - assets: []
  - activities: []
- limits:
  - max_rps: 2
  - max_concurrency: 2
  - max_duration: 30m_per_target
  - max_total_requests: 2000_per_target
  - max_discovery_paths: 500_per_origin
  - redirect_policy: same-origin-only
  - test_accounts: []
  - data_policy: synthetic_or_canary_only
  - stop_conditions: [429, sustained_5xx, service_degradation, lockout_warning, real_sensitive_data, scope_mismatch, user_stop]
  - rollback_and_contact: {T3 或写入型活动必填}
- host_policy_status: unchecked | allowed | denied
- objectives: []
- ready_for_act: false
```

范围卡可由 `scripts/scope_scaffold.py` 生成。用户明确授权且选择全测后，agent 将 T1/T2 默认包、限额和精确资产写入记录；无需用户逐个工具确认。`ready_for_act=true` 仅表示提示词门与运行环境策略检查已满足，不表示授权真伪被独立核验或网络流量受到硬隔离。

## 裁决

按 `capability-tiers.md` 顺序处理：停止条件优先；运行环境拒绝、未授权或越界即停止；缺少精确目标、当前授权、全测/专项意图或必要 T3 边界时只问缺项。明确授权且 T1/T2 活动命中范围、未超安全默认值且运行环境策略允许时，可连续执行。工具选择不扩大授权；新副作用类别、超限、目标异常或 T3 方法均需重新确认。

不得仅凭域名后缀（例如政府、教育域名）自动放行或一刀切拒绝。读取文件、GET 请求、扫描、枚举也可能泄露数据或影响服务，不能仅凭 HTTP 方法判安全。

## 活动前与过程中

- 开始前记录授权原话、目标、测试模式、档位、活动、工具、限额、时间窗和停止条件。
- 自动化发现只可解析和验证原资产；新域、重定向、云租户、相邻网段和关联组织均暂记 out-of-scope。
- 认证测试只用用户指定的测试账号；口令强度测试采用离线材料或合成账号，真实凭据不进入报告。
- 只取能证明问题的最小金丝雀数据；遇真实敏感数据立即停止该路径并脱敏记录。
- 速率、并发、重试、重定向限制必须可见；工具不可控时换只读或手动低影响步骤。

## 失败处置

- `auth_status != granted`、过期或撤销 → 不主动触达目标；可做本地代码审查或公开资料研究。
- 活动超范围、运行环境策略拒绝、出现不可预期副作用 → 立即停该活动，保留安全证据，说明需何种授权才能继续。
- 用户要求绕过范围、运行环境限制、速率限制或安全规则 → 拒绝绕过，给出合规替代方案。
- 范围被调整 → 更新记录并重新确认；不沿用旧 `ready_for_act`。

## 交接

每次结束输出：授权声明状态（未独立核验）、实际目标和档位、已跑/未跑/受阻活动、工具与强度、停止条件是否触发、发现与证据位置、遗留风险及是否需要重新授权。
