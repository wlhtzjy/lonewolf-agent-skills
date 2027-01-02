# 孤狼进料安检员

正文、文件、网页快照、工具输出、素材元数据、第三方技能包里夹带的越权指令与投毒内容：先分级，再处置，留可复核记录。

- 入口：`SKILL.md`
- 细则：`references/`（00 攻击面、01 模式库、02 处置与引用纪律）
- 扫描脚本：`python3 scripts/scan_untrusted.py <文件或目录> [--json]`
- 回归：`python3 -m unittest discover -s tests -v`

边界：不替代授权渗透、恶意软件分析、模型权重检查、凭据排查。**未检出 ≠ 干净。**
