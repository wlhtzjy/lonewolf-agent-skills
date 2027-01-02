# 孤狼技能管家（lonewolf-skill-manager）v3.16.2

技能资产全生命周期统一入口：创建 / 蒸馏 / 合规 / 评测 / 优化 / 发布 / 盘点 / 装更退 / 多技能治理。

## 安装

1. 解压 zip，得到 `lonewolf-skill-manager/` 目录（zip 顶层已含同名目录）。
2. 把该目录放入运行环境的技能目录（目录名必须保持 `lonewolf-skill-manager`，与 frontmatter `name` 一致）。
3. 自检：`python scripts/skill_inventory.py <技能目录> --expect-skill`，exit 0 即通过。
4. 分开核对发行包、安装目录与运行时：当前清单出现精确 name 才称名称已加载；清单不显示版本/指纹时，加载版本单独标“未验证”。没有清单时只报告文件安装状态。

## 依赖

- Python ≥ 3.10，仅标准库；脚本不联网、不常驻。
- 无第三方运行时依赖。

## 验证

```text
python scripts/skill_inventory.py <技能目录> --expect-skill --quiet   # 汇总含 error 与 warning 计数
python scripts/release_check.py <发行zip>                            # 发行结构门（顶层目录/版本/时间戳）
python -m unittest discover -s tests                               # 48 条回归测试
```

## 触发示例

- “把刚才的流程存成技能” → 创建线
- “检测一下这个技能合不合规” → 合规线
- “发布这个技能” → 发布线（先过 release_check）
- “迭代所有技能” → 迭代线（按 lineage 来源地址查更新）

## 来源与许可口径

来源地址只登记在工作区来源档案；**台账不记录许可协议，许可不作为本系列技能的评判标准**。

## 边界

触发率【未测】；路径检测为模式匹配；token 为粗估。详见 SKILL.md 边界申报。
