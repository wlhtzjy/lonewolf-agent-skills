# 证据链契约（evidence-chain）

> 触发：记录任何测试动作、发现候选、验证影响、形成攻击路径或准备报告。主动测试必须能回到授权范围卡。

## 三段结构：Evidence → Finding → Path

### E：证据（不可变观察）

每次关键动作及时新建 E，不覆盖旧证据。记录动作发生时的目标、授权档案、测试档位、工具和限制；命令、截图、响应与日志先脱敏再留存。

```markdown
### E-{序号}
- scope_case_id:
- target_ref:
- test_tier: T1 | T2 | T3
- activity:
- observed_at: ISO-8601（含时区）
- source_type: command | screenshot | file | log | network | browser | manual
- source_ref:
- tool:
- tool_version:
- role: baseline | proof | confirmation | context
- repro_command_redacted: |
  <将令牌、密码、Cookie 和个人数据替换为占位符>
- exit_code:
- result_summary:
- content_hash: <SHA-256 或 n/a>
- raw_excerpt_redacted: |
  <仅保留证明所需摘录>
- supersedes: none
```

命令执行结果不等于漏洞结论；找不到工具、执行失败、没有响应和没有发现分别记录。工具调用参数中的凭据、Cookie、Authorization 头和个人数据不得复制进命令、报告或评测集。

### F：发现（可被质疑的安全结论）

```markdown
### F-{序号}
- scope_case_id:
- target_ref:
- test_tier: T1 | T2 | T3
- activity:
- title:
- severity: critical | high | medium | low | info
- category: vuln | misconfig | design | bypass | other
- status: candidate | validated | false_positive | accepted_risk
- evidence_ids: []
- location:
- impact:
- confidence: high | medium | low
- proof_level: clue | observed | reproducible | impact
- repro_steps:
- remediation:
```

证据强度和独立证据数量是两条独立轴：

| proof_level | 含义 | 可支持的结论 |
|---|---|---|
| clue | 版本、指纹、告警或工具命中 | 只形成候选，不单独证明漏洞 |
| observed | 可观察的异常行为或对照差异 | 支持候选，仍需排除其他解释 |
| reproducible | 在授权范围内可重复的安全相关行为，或完整代码路径证据 | 支撑技术结论；仍检查独立性 |
| impact | 在合成/金丝雀数据或隔离样本上证实影响 | 可描述已证实影响；不读取真实用户数据来证明 |

- `candidate` 至少 1 条证据；`validated` 至少 2 条真正独立证据（例如静态路径 + 独立动态复现）。同一请求的截图、复制文本和工具摘要仍只算一个来源。
- 单一版本匹配、扫描器等级、模型判断、HTTP 状态码或“命令退出码为 0”不能单独支撑高危结论。
- 严重度不得超过证据支持的影响；无法安全复现时保留 candidate 并写明缺口，不为完成验收而升级动作。
- 静态代码路径可以证明机制；对运行时可达性和业务影响的推断要分开标注。

### P：路径（攻击 / 调用 / 解题路径）

```markdown
### P-{序号}
- scope_case_id:
- title:
- path_type: attack | callflow | solve
- start:
- goal:
- steps:
  1. action: <描述> — evidence: E-xxx — finding: F-xxx | none
- residual_risks:
```

每一步必须回指证据；越权目标或未批准的 T3 步骤不能因为前一步成功而自动进入路径。

## 保管与复测

- 每个测试单元绑定 `scope_case_id + target_ref + test_tier + activity + limits`；范围变化后创建新记录并重新核准，不能沿用旧 `ready_for_act`。
- 保存位置仅限用户指定的工作目录；技能包内不存目标数据。截图裁剪无关区域并清除元数据；URL 不带令牌。
- 复测要标明复用的基线、证明和确认步骤；修复后复测不得自动重放写操作或外送数据。
- 仅保存最小必要证据；真实敏感数据意外出现时停止该路径、脱敏并记录，不导出、不复述。

## 验证

- [ ] 每条 Evidence 绑定范围卡、目标、档位、动作、时间、工具和结果
- [ ] 每条 Finding 有 evidence_ids、proof_level 与独立性说明
- [ ] 已测、未测、受阻、不适用分开标注
- [ ] 严重度、影响和置信度不超过证据
- [ ] 命令、截图、响应与日志已脱敏
- [ ] 复测范围未扩大，写入/回滚状态已注明

## 边界

证据链只证明“发生了什么、能支持什么结论”；它不授予授权，也不把工具命中自动升级为漏洞。
