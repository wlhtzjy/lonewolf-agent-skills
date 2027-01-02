# 孤狼算力管家（lonewolf-compute-budget）v0.4.2

算力预算管理：token/上下文预算与成本、节省量度、长上下文确定性压缩、大输出落库留指针、重复失败止损。

## 安装

1. 解压 zip，得到 `lonewolf-compute-budget/` 目录。
2. 放入运行环境技能目录，目录名保持不变。
3. 自检：确认 `SKILL.md` frontmatter `name` 与目录名一致；用技能盘点器 `--expect-skill` 检查 exit 0。

## 依赖

Python 3.10+（scripts 与 tests，纯标准库，不联网）。三脚本均支持 `--help`（exit 0）。

## 脚本

- `scripts/compact_session.py <session.json> <ledger_dir> <out.json>`：确定性引用式上下文压缩；拒绝同路径或已存在输出，按完整文件字节执行 25% 门。长工具正文存入 ledger，消息与顶层元数据尽量保留；长 `call` 预览可能截断。压缩件不是原始 session JSON 的完整备份，保留输入源文件。未知长纯文本默认留在正文；仅在确认非错误且不需全文时才可显式加 `--allow-unstructured`。削减不足或无可恢复引用不写压缩件/新落库文件（exit 3），异常 fail-open（exit 1）。
- `scripts/compact_session.py --verify <out.json> [--ledger-root DIR]`：逐 ref 按原始字节校验哈希和长度、检查消息结构及路径；拒绝空清单、越界 ref、符号链接及不可读/非 UTF-8 恢复文件。它验证工具正文引用，不证明完整 session JSON 可重建；不可信压缩件必须用隔离目录覆盖 `--ledger-root`；失败 exit 5。

用户/助手消息按原对象保留；工具正文原样存入 ledger，压缩件保留其余消息字段、工具 `call` 预览和引用；顶层非标准字段存入 `source_metadata`。长 `call` 预览会标记截断，需完整 session 或完整调用内容时应读取原始输入文件。脚本不做 schema 摘要或语义改写。
- `scripts/extract_keys.py <file.env> ...`：凭证只给键名与占位，白名单运行参数才显示原值；不可读或非 UTF-8 文件返回 exit 2，不回显文件内容。
- `scripts/measure.py <前> <后> ... [--host-tokens N]`：配对差分度量，无真实差分不报数。

## 触发示例

- “这轮省了多少 token” → 度量
- “会话太长，压缩一下再恢复” → 压缩
- “这个 200MB 日志帮我找出报错” → 先测大小再落库（用户明确要求处理大文件）

## 验证与边界

53 条脚本回归测试（`tests/test_compute.py`）；触发率与规则遵从率【未测】，结果模板见 `evals/RESULTS.md`。工具给出的是字节配对差分；未提供运行环境 token 计数时不把字节折算称作实测 token 节省。只管"省多少、怎么压"，不判断内容能否外发。
