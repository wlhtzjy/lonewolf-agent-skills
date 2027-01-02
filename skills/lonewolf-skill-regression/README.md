# 孤狼技能回归管家

技能改完到发出去之间的那段活：回归矩阵、安装回滚演练、体积与预算看板、离线自包含检查。

- 入口：`SKILL.md`
- 细则：`references/`（00 矩阵、01 演练、02 看板口径、03 离线依赖）
- 看板脚本：`python3 scripts/budget_board.py <技能根> [--json]`
- 回归：`python3 -m unittest discover -s tests -v`

边界：不管技能怎么设计、合不合规、安不安全；只报"测了什么、怎么测、结论是什么"。
