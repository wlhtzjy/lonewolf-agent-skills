# 分支：古人现代日常短视频

> 本分支隶属多模态创作：古代人物 + 现代日常题材（给出一个中国古代人物名，做 35~42 秒「古人过现代生活」短视频）走本分支全流程；触发场景：「做一期〈某古人〉的现代日常」「古人过现代生活」「把李白/苏轼/秦始皇转世到当代」「历史人物做现代事」，或给出任意中国古代人物名要做古人现代日常短视频。不用于：历史科普讲解、真实人物访谈、纯文字段子、非古人题材短片、多角色群像叙事（这些走主流程）。调用播报沿用主技能播报行，目标里注明「古人日常分支」。

## 目的

**输入一个中国古人的名字，产出一条 35~42 秒的 AI 短视频。** 主角是任意历史人物，不是固定名单：角色卡、现代职业、8 个梗、参考图、机位提示词全部现场生成。8 个梗各一条 5~6 秒片段，每条 3~4 个机位；主角全程一本正经，笑点来自旁人反应和结果；质感像老电视纪录片的重演段落；最后按歌的节拍剪成 4:3 与 9:16 两版。

产出五件：**角色卡 → 8 行梗表 → 参考图 → 8 份可直接粘贴的机位提示词 → 成片 mp4**。

## 铁律·零常驻开销

不注册工具集、不启动后台服务、不注入长篇指令。主入口只做索引与流程，细则全在 `references/branch-ancient-modern-life/references/`，可执行能力只在纯标准库脚本 `scripts/`，按需调用。本技能不联网、不上传、不保存用户素材到包内。

## 先说清楚

- **用户要有**：一个能出图的工具（环境提供的图像生成能力，或任意可用的文生图/图生图服务）、一个能图生视频的工具（环境提供的图生视频能力，或任意支持"参考图生视频"的服务）、一段自己有权使用的音频（没有就先出"只有现场声"版）。
- **红线**：只做古代人物；不用在世真人、不用近现代政治人物、不做民族宗教与领土题材、不戏说英烈；脸不能像任何明星或演员。帝王将相可以调侃生活琐事，不做政治评价、不做贬损性丑化。碰到这类请求，说明原因并给可替换的古人。
- **不碰别人的作品**：参考视频只拆规律，不搬画面、不搬梗、不去水印。
- **画面里不出现任何汉字**：牌匾、菜单、字幕一律不写进提示词，中文交给后期——模型写汉字必错。
- **音乐**：不代下载商用歌曲，用用户自有音频或已授权的曲库素材。

## 两种入口

| 用户给了什么 | 怎么起手 |
|---|---|
| **一个古人名字**（默认主路径） | 直接进步骤 1 造角色卡，不问"要不要先选角色" |
| 没给名字，只说"做一期" | 从 `references/branch-ancient-modern-life/references/00-roles.md` 的样例库挑一位画面最强、典故最好用的，报一句理由再动手 |
| 给的是禁忌人物 | 按红线说明并给两个可替换的古人，停下等选 |

`references/branch-ancient-modern-life/references/00-roles.md` 是**样例与灵感库，不是白名单**——里面的角色卡可以照抄格式，但名单外的人一样能做。

## 三种模式

模式写在 `episode.json` 的 `gates` 字段，决定"哪些点停下来问用户"。

| 模式 | `gates` | 用户怎么说 | 行为 |
|---|---|---|---|
| **A 全自动** | `[]` | "直接出片""不用问我""全自动" | 一口气跑到成片，只在红线、无授权音频、超预算时停 |
| **B 关卡制**（默认） | `["gag","ref","final"]` | 没特别说 | 梗表、参考图、成片三处停下等确认 |
| **C 只出方案** | `["gag","ref","shots"]` | "先给我方案/脚本" | 出到提示词就停，不花生成额度 |

可用关卡：`gag`（8 行梗表）、`ref`（人物参考图）、`shots`（机位提示词）、`clips`（每条片段）、`final`（成片）。用户说"这条不用问了"，就把对应关卡删掉继续跑。

## 工作区

每期一个 `EP/`，命令以技能根目录为当前目录：

```text
EP/ episode.json  refs/protagonist.png  prompts/  clips/NN_名字.mp4
    music/song.*  work/(seg、master、cuts)  final/(带歌版、_clean、9x16、copy.txt)
```

模板 `references/branch-ancient-modern-life/templates/episode.json`；范例 `references/branch-ancient-modern-life/examples/libai/`（完整 episode、真实提示词与剪辑表；示例图为控体积已移出，可按提示词重出）。

## 流程（八步）

1. **角色卡**：读 `references/branch-ancient-modern-life/references/09-character-builder.md`，按五步法产出 `role_card` 七字段写进 `episode.json`。三件锚点（时代/身份/可画的标志物）→ 转世职业（延续/反差/职业矛盾，须有固定日常场所）→ 脾气写成"遇到 X 就 Y"→ 结尾典故（传说那一幕 + 今天有无低配版）→ 八条梗的凑法。判停：`name`/`era`/`identity`/`prop`/`job`/`ending` 六样齐才往下走。
2. **写梗**（只写不生成）：按 `references/branch-ancient-modern-life/references/01-gags.md` 的四要素与七条规则，现成料在 `02-gag-bank.md`。先出 8 行表（梗/古法对照物/结果/主要运镜）整体看节奏与查重，再写进 `shots`；第 1 条一眼就懂，第 8 条用角色典故反转。有往期先读往期 `episode.json` 查重。**关卡 `gag`**：梗表未确认不写任何提示词。
3. **人物参考图**：按 `03-look-and-history.md` 写 `protagonist.ref_prompt`（正面 + 四分之三侧面并排、纯色背景、朝代锚点写准、原创长相、不加质感词），同时填 `protagonist.match`。出图存 `refs/protagonist.png`；参考图只用来认人，不决定构图与质感。**关卡 `ref`**：脸不像、朝代错了只改 `ref_prompt` 重出。
4. **机位与提示词**：按 `04-shots-and-prompts.md`，每条 3 个机位（8 秒写 4 个），按"交代 → 高潮 → 结果"排，写清时间段、机位、运镜、全身动作、结果。跑 `python scripts/branch-ancient/build_prompts.py EP` 拼出 `prompts/`，脚本校验秒数首尾相接、合计等于时长、机位字段齐全、无禁用词，不过就 exit 1 并指出位置。**关卡 `shots`**：秒数对不上不生成。
5. **逐条生成**：按 `05-generate-and-review.md`，**只传人物参考图，不传首帧图**；比例、时长与提示词一致；先低分辨率试再放大。先做第 1 条和第 8 条探路，这两条站住中间六条才值得花额度。
6. **逐条验收**：对着 `05` 的六项清单看：同一主角？机位齐？结果拍到？有乱码汉字或真实商标？有人看镜头？时长对得上？用 `ffmpeg -y -i clips/08.mp4 -vf "fps=2,scale=320:-1,tile=5x4" -frames:v 1 work/review/08.jpg` 抽帧肉眼看。不合格只改出错的那个机位，重生成这一条；同类失败重试上限 2 次，同一处连挂两次换梗。
7. **剪成片**：`python scripts/branch-ancient/beat_tool.py EP --bpm`（测速）→ `--plan`（出剪辑表）→ `python scripts/branch-ancient/assemble.py EP`（裁切、拼接、混音、定格淡出、三版输出）。规则见 `06-edit-and-music.md`：开场用最大画面、第一下重拍对准最强切点、音乐为主现场声 −10 dB、结尾定格 0.6 秒淡出、每个机位只剪头尾。缺 ffmpeg 时先装 ffmpeg 的 Python 分发包，再重跑。
8. **交付**：按 `07-publish-and-compliance.md` 在成片目录写文案稿 `copy.txt`（标题、正文、话题、AI 生成标注）。竖版走竖版短视频平台，横版走横版视频平台，尺寸与时长上限按目标平台当前规则核对。标题不堆表情，不写"震惊"。

## 关卡与判停

| 关卡 | 触发 | 不过怎么办 |
|---|---|---|
| `gag` | 8 行表未确认 | 停在表上等确认，不写提示词 |
| `ref` | 脸/朝代/标志物不对 | 只改 `ref_prompt` 重出 |
| `shots` | 机位合计 ≠ 时长 | 改 `beats` 后重跑 `build_prompts.py` |
| `clips` | 六项验收任一条不过 | 只重生成那一条 |
| `final` | 剪辑或混音不对 | 改 `music.in`/`edit` 后重跑 `assemble.py`，不重生成片段 |

**A 模式也必须停的三件事**：碰到红线人物、没有可授权音频、超出 `auto.budget_clips` 预算。

## 速查

| 文件 | 什么时候读 |
|---|---|
| `references/branch-ancient-modern-life/references/09-character-builder.md` | 从名字造角色卡（主路径先读） |
| `references/branch-ancient-modern-life/references/10-auto-pipeline.md` | 全自动跑法、工具参数、失败重试、预算与砍条 |
| `references/branch-ancient-modern-life/references/00-roles.md` / `02-gag-bank.md` | 样例角色卡、职业灵感、现成梗 |
| `references/branch-ancient-modern-life/references/01-gags.md` | 写梗、判节奏、查重 |
| `references/branch-ancient-modern-life/references/03-look-and-history.md` | 写参考图、防止影楼风与朝代错配 |
| `references/branch-ancient-modern-life/references/04-shots-and-prompts.md` | 写机位、套模板、避禁用词 |
| `references/branch-ancient-modern-life/references/05-generate-and-review.md` | 选工具、设参数、逐条验收 |
| `references/branch-ancient-modern-life/references/06-edit-and-music.md` | 测速、剪辑表、混音、调色 |
| `references/branch-ancient-modern-life/references/07-publish-and-compliance.md` | 标题文案、平台差异、红线复核 |
| `references/branch-ancient-modern-life/references/08-pitfalls.md` | 动手前读一遍 |
| `references/branch-ancient-modern-life/references/distilled-legacy.md` | 蒸馏并入：古风汉服结构/构图调用/弹性喜剧/古人带货口径 |

## 监控与介入

- **进度查哪**：`episode.json` 的 `log` 数组 + `prompts/`、`clips/`、`final/` 文件是否存在。中断后从最小缺口那一步续跑，不从头重来。
- **哪里可停**：任何步骤之间都可停，停点写进 `log` 即可续跑；`gates` 是天然停点。
- **并发**：`auto.concurrency` 默认 2，不要一次并发八条。
- **哪些动作等授权**：删除或覆盖已有 `clips/`、`final/`、付费批量生成、对外发布，都要用户明确指令；疑问句不构成授权。
- **怎么回滚**：梗与机位全在 `episode.json`，改字段重跑脚本即可重出提示词；已生成片段不删，覆盖前备份到 `clips/_bak/`。

## 边界申报

自有表述，无第三方署名、无包外指向。适用：单人主角、8 段结构、图生视频、任意中国古代人物。不适用：多主角群像、需要精确历史复原的科普片、真人出演、长于一分钟的单条叙事。触发率【未测】；时长与节奏建议取自小样本实践，不保证平台推流。角色卡的"现代职业"是喜剧设定，不构成对历史人物的评价。
