# 视频生成模型2代 去AI味写实（2026-12-22 快照，用前复核）

核心心法：New and clean looks fake. Worn looks real.（崭新干净显得假，穿旧磨损才像真）写实靠主动造瑕疵，不堆8K/电影光效/无瑕皮肤。

## 官方7条铁律（模型脾气，写Prompt前先过）

1. **时长甜点**：约10秒画质与指令遵循最佳；超约20秒模型易自塞跳切（jump cut）。要一镜到底写死 "one continuous shot, no cuts"，拍完必查。
2. **否定词反召唤**：Naming an unwanted item can make it appear。写"in a blue suit"，别写"not in her scrubs"。后期备注（add a title card later/narration goes here）会被直接画进画面，只写看得见听得见的。粗糙布局图避开Blender/render/mannequin/placeholder，否则人物变塑料假人。
3. **参考图绑定**：最多20张，@Image1/@Video1/@Audio1严格区分大小写、按上传顺序计数，必须绑定用途：首次"Maya from @Image1"，之后喊名字，别裸用"@Image1 pours tea"；场景图写"The whole scene takes place in @Image4"，否则变墙上海报/电视画面。
4. **续写生死线**：每段续写重传角色参考图，否则几段内换脸换衣换声；被续写原视频叫"the previous video"，@Video1只指额外参考视频；每次续写削音频高频+累积色偏，宁少续写、单段长一点；换人说话先剥上一段音轨防串音。
5. **视频编辑**：别堆"preserve 100%, ONLY change..."，强保留指令会让模型原片吐回；平铺直叙"make the jacket red"。传原视频+参考图做风格重绘补"restyle @Video1, do not continue it"。
6. **画面文字**：逐字加引号写全文，指明贴在哪个表面、镜头挪开再移回来保持不变；只写"a cafe menu"必糊鬼画符。
7. **音色克隆**：样本10–12秒最佳；说话人+声音标签+精确台词绑同一句（Maya from @Image1 speaks with the voice of @Audio1 and says, "Welcome back."），否则复读参考音频原话；删deep baritone类音色形容词。不要人声写"no speech"；"no music"偶发失效，纯环境音后期过音轨。

## 去AI味10模块公式（写实Prompt逐项勾选）

1. 纪实定调开场白：锁死非摆拍、非广告偷拍/纪录片基调，防止滑向塑料大片。
2. 精确时空锚点：拒绝cozy room，写死城市+星期+月份（如12月工作日晚巴黎公寓）。
3. 不完美人物与旧衣：毛孔/油光/微歪牙齿/穿起球毛衣，绑定@ImageN角色表。
4. 拍摄者物理机位：明确谁在拿手机（画外男友/柜台熟客），给镜头真实物理限制。
5. 道具与文字绑定：绑定产品特写图@ImageN；画面文字逐字加引号写死。
6. 活着的杂乱环境：普通吸顶灯/窗外高光过曝+生活杂物+Leave background alive。
7. 镜头滞后与瑕疵：构图慢半拍、一次推错焦、对焦拉风箱；禁止直视镜头摆拍。
8. 房间声场与口语：3–4个物理微声响、近麦音量差、保留喘气犹豫、无配乐。
9. 逐秒时间轴切片：每4–7秒一段，物理动作+仅说一次的双引号短台词+停顿。
10. 进行中截断+禁项：生活进行中突然停录（留3秒沉默反应），封死字幕/Logo/慢放。

流派示范：复古录像机（1983伦敦客厅+索尼Betamovie BMC-100P PAL+4:3+偏色溢出+单声道闷音磁带咔哒声）；档案纪录片微表情（固定机位+沙哑口音+停顿喘气+不完美白平衡，压住浮夸表演欲）。

## 成本与硬伤（2026-12-20口径，价格随平台变）

- API标价$0.08/秒，fal至2027-01-01半价$0.04/秒；实测留片率约30%（生成807秒留244秒），成片实际约$0.25/秒，最大开销是重拍修Bug。预算按标价×3估。
- 720p/24fps硬上限，无原生1080p/4K；FFmpeg Lanczos 1.5x升1080p，字幕升频后再加。
- 音频：音量段间可差15dB、中高频底噪嘶声、中文原声弱于英文；画面领先声音，一开口露馅，后期必过音轨。
- 字面执行坑：写"Soaked, wet face"室内下雨，改"jacket dark with damp, face and hands dry, nothing drips"；空间结构不锁死道具融化变形；远景小人物推近景时现画人脸易穿帮；商品接口乱加（1个USB-C变3个）、擅自加纹身戒指、数手指翻车。
- 文戏封神动作不行：微表情层级下直白指令（嘴角压紧、视线先下掉再抬起、停顿喘气）并留白；抽象情绪词它听不懂（Seedance听得懂）。
- 免费号滚动额度约100多秒/周（6–10条）进冷却，与生图额度不同步。

## 模型分工

- 视频生成模型2代：真人UGC口播/伪纪录片/极致微表情文戏。
- Seedance 2.6：复杂动作调度/原生4K电影感/抽象情绪理解。
- Kling 4.5 Preview：高速2D动漫打斗/受击微反应。

## 原版模板（2026-12-22追原文补齐）

### 模板1 手机前置UGC后缀（拼在主体脚本后；示例提示词含具体机型词，可替换为目标设备词）
> Unedited vertical iPhone front camera selfie video, one continuous handheld take, no cuts, filmed by the person herself. Real phone look: front camera wide angle, bright areas like the sky or windows blown out white, her face slightly underexposed then auto exposure brightening as she moves, slight digital noise, autofocus hunting, the phone wobbling in her hand, motion blur when the phone moves, no stabilization, no cinematic grading, ordinary not beautiful. Audio: phone microphone, real background sound, no music.

### 模板2 产品UGC 10块骨架+完整Prompt结构
6条写实规则：①没人对镜头表演，拍反应不拍演示，拍摄者在画外；②镜头有操作者：构图慢半拍、一次推错焦、推近时对焦拉风箱一次；③细节具体且磨损：起球毛衣、斑驳指甲油、碎发、昨天的睫毛膏、鼻周泛红；④背景活着：撕碎的包装纸、两个马克杯、窗下暖气片，Leave the background alive；⑤声音是房间的声音：3–4个具体声响+双人声带犹豫喘气、一句接在笑声尾巴上；⑥角色用设定表锁脸，纯文字描述模型会发明一张过美的平均脸。
前置两步：角色设定表（一图四视图：特写+全身正/侧/背，灰底，表上衣服=视频衣服，普通长相写痣/眉毛不对称/泛红，永不写beautiful/model，关prompt enhancer）；产品图每元素一张、小细节每处一张特写（缺特写则双心吊坠中途变单心），Prompt里逐张命名"Keep … exactly as in @ImageN"，设定表注明"ignore the grey studio backdrop and the several views, it is only her reference"防吐回灰底或双人。
10块顺序：纪实开场白（An unguarded fifteen seconds of real life. Candid vertical phone footage, the kind of clip a boyfriend films for his own camera roll, with the specificity and immediacy of a superb fly-on-the-wall documentary.）→精确地点时刻（A small Paris apartment on a weekday evening in December）→角色（名+年龄+is the woman in @Image4+磨损细节）→谁在拍（画外+one slightly misjudged zoom in）→产品（逐图Keep exactly）→活着的布景（普通吸顶灯+杂物+Leave the background alive）→镜头瑕疵与不表演（Framing responds to her a fraction late. Autofocus hunts once… No poses, no presenting to camera, no theatrical acting.）→声音（Live sound: 3–4个房间声响；双人声，拿手机的更近更响；台词各说一次、如刚想到、保留犹豫喘气）→逐秒切片（0-4/4-9/9-15s，物理动作+短句未完句，以自发手势收尾）→结尾（They carry on with what they are doing as recording stops. Natural motion, ordinary exposure, no slow motion, titles, subtitles, logos or camera interface.）。
用法：换地点/角色/产品/三句台词，镜头与声音句不动。台词语言=观众语言，模型说引号里的语言。成本：设定表<1美分，15秒视频fal $0.60。局限：小物件细节不可读需单独特写镜头；随机性需2–3次尝试。

### 模板3 双人场景可复用句库
每场景同一骨架：纪实定调→具体人物地点→磨损细节→声场→逐秒台词→进行中截断。高频原句：
- An unguarded thirty seconds of real life. Candid observational footage with the specificity and immediacy of a superb fly-on-the-wall documentary.
- Honest unretouched faces, flyaway hair, fabric with wear. Leave the background alive. Framing responds to people a fraction late. No poses or theatrical acting.
- Real skin, sweat, slightly wonky teeth, clothing lived in. Ordinary available light. People keep doing their task while speaking. Stay interested in whoever is listening.
- Capture involuntary micro expressions and tiny shifts of attention, without a staged reaction or any posing. One unbroken real-time shot at normal speed. Camera lags a little behind the action.
- The quoted lines happen once each, in order, casually, as if just thought of. Keep the hesitation and breaths. Let one reply start on the tail of a laugh or a sentence.
- Say each quoted line just ONCE in its allotted interval, in order. Let a breath catch or a reply run into the previous line. Uneven pace. No voiceover, no music.
- They carry on with what they are doing as recording stops. / The conversation spills beyond the recording.
- 电影感变体（西部/拉力/果园）：A 30-second scene from a beautifully photographed live-action feature film. Hyperreal, tactile production design, natural skin and expressive eyes, physically real motion, 24 fps. Color palette: 三色。Same actors, wardrobe, voices and location across five distinct camera setups. Cut on reactions. Let the last reaction land.
场景设计法：答案分两次说完、让镜头迟到、给两人同一个麻烦、给眯眼一个理由、给倾听者留3秒、让地点把话说完、让说话人自己操作相机。

## 导演五件套（2026-12-23 蒸馏，文戏/带台词镜头先过）

与上文 7 铁律的关系：铁律管「别翻车」，五件套管「把戏导出来」。已有条目不重复，只补增量。

### 1. 台词与演法分离（同句双演法）

台词只写词，演法单独成句写表情、视线、手势、停顿、语速。同一句台词换演法就是两种意思，写稿时先定「这句要观众读出什么」，再配演法，不许只写情绪形容词（难过/开心模型听不懂，见成本硬伤条）。

填空：`【角色】 says, "【台词】" — 【表情：嘴角/眉眼状态】, 【视线：先看哪再看哪】, 【停顿位置与时长】, 【语速与音量变化】.`

对照测试法：拿不准演法时同句出两版只改演法段（A 强颜欢笑+长停顿，B 目光稳定+语速干脆），其余一字不动，选读得出潜台词的那版。验收：静音看表情能猜出情绪方向；闭眼听停顿能听出态度。

### 2. 声音事件时序表

不写笼统「环境音/有氛围」，逐个声音写清声源、进入时点、与动作的关系。3–5 个为限，多了糊成一团。

| 时点 | 声音 | 绑定动作 |
|---|---|---|
| 开场 | 【远处持续声：海浪/雨/车流】 | 建立空间，先于人声 |
| 【动作发生时】 | 【一次性声响：刹车/门响/杯子落桌】 | 与画面动作同帧 |
| 台词前/后 | 【呼吸/衣料/脚步】 | 给停顿填物理感 |

填空：`Sound: 【持续声】 in the distance. 【一次性声】 as 【动作】. She 【反应动作】 before 【下一事件】.`

### 3. 机位谱系选型

机位先选「谁的眼睛」，再选焦段与运动，写进提示词不靠模型猜：

| 机位 | 读感 | 适用 |
|---|---|---|
| 前置自拍视角 | 私人、即时、无修饰 | 口播、自述、反应 |
| 他人手持跟拍 | 纪实、偷拍感 | 日常、采访、探店 |
| 固定机位+人物进出画 | 舞台感、等事件发生 | 喜剧落点、反差 |
| 35mm 胶片质感 | 电影、年代、仪式感 | 剧情、品牌、怀旧 |

运动词只选一个主运动（推近/跟拍/手持晃动/环绕），叠加两个以上必糊；要复杂运镜用参考视频引导，不用文字堆。

### 4. 参考素材分工表

多参考时逐个声明分工与保留项，不声明的参考会被模型自由发挥。配额口径：图管长相与物件、视频管运动与机位、音频管声音，各归各，跨界借用必串味。

填空：`@Image1 = 【角色长相与服装，保留：脸/发型/外套】. @Image2 = 【场景，保留：布局与光线方向】. @Video1 = 【只借机位运动，不借人物】. @Audio1 = 【只借音色，不借原话】.`

与铁律 3 的分工：铁律管打标格式与命名，本条管每个参考「管什么、保留什么、不借什么」。

### 5. 单改编辑指令

改已有视频一次只下达一个变化，平铺直叙（与铁律 5 一致：不堆「100% 保留」）。保留项最多点名 3 个最怕丢的，点多了模型原片吐回。

填空：`Change 【唯一变化，如：午后光改成夕阳】. Keep 【保留1：人物动作】, 【保留2：构图】, 【保留3：背景陈设】.`

延长（续写）只描述接下来发生的新节拍，不复述已拍内容；续写纪律见铁律 4（重传角色参考、防串音、少续写）。

### 跑前 30 秒检查

- [ ] 每句台词都有独立演法句，没有裸情绪词
- [ ] 声音逐个有时点与绑定动作，总数 ≤5
- [ ] 机位选了「谁的眼睛」，主运动只有一个
- [ ] 每个参考都声明了分工与保留项
- [ ] 编辑指令只有一个变化，保留项 ≤3

## 人设分档痕迹库与元提示词生成器（2026-12-25 蒸馏）

与上文 10 模块公式的关系：公式管「一条写实 Prompt 要含哪几块」，本节补「痕迹按人设怎么选」和「不会写细节时怎么让文本模型代写」。已有条目不重复。

### 1. 真实痕迹按人设分三档，禁一刀切邋遢

造瑕疵不是越脏越真，痕迹必须与人设的年龄、体面程度匹配，错配一样出戏：

- **年轻日常档**：肤色轻微不均、眼下淡青、鼻翼泛红、散落碎发、衣物洗旧起球、指甲无美甲。关键词是「没打扮」，不是「脏」。
- **成熟体面档**：删邋遢词，换成眼尾浅细纹、轻微法令纹与颈纹、淡妆下仍透出的毛孔、哑光唇纹、碎发微卷、高级面料的真实垂坠与穿着褶皱。体面人设的真实感来自「岁月痕迹+面料物理」，不来自破旧。
- **中老年/劳动者档**：晒黑粗糙的肤质、抬头纹、洗软发皱的旧衣领口、与职业对应的劳作痕迹（手茧、日晒分界线等），痕迹要能讲出职业故事。
- 通用禁词：漂亮、精致、模特、磨皮、完美打光、温馨——这类抽象褒义词会把模型拉回网红脸平均值，一律换成可观察的具体痕迹。

### 2. 定妆照参数锁（四视图角色卡的拍摄规格）

角色卡不只锁「灰底四视图」，把拍摄规格写死，跨工具复现才稳：

- 版式：16:9 单张，最左头肩特写 + 右侧正/侧/背三张同比例全身，衣服与视频一致，平静中性表情，无文字/视角标签/Logo/水印。
- 镜头：特写 85mm f/5.6、全身 50mm f/8，中画幅质感；小光圈保全身细节锐利，避免浅景深糊掉服装纹理。
- 光线：顶部大柔光箱 + 脚底自然投影，无缝纯色中灰背景，低饱和克制色彩。
- 红线：禁磨皮/蜡像感/塑料感；生成时关掉工具的提示词自动润色，否则加的痕迹会被润色回网红脸。

### 3. 元提示词生成器（大白话进、双套 Prompt 出）

细节想不全时不硬写，用一段元指令让文本模型按 10 模块公式代写。结构固定四段：

1. **角色与任务**：声明代写者是纪实感视频导演兼提示词工程师，任务是把几句大白话改写成两套提示词——人物四视图定妆照 + 竖屏纪实视频（时长用户指定，未指定默认 8–10 秒）。
2. **核心规则**：痕迹按上面三档匹配人设；定妆照按参数锁；视频提示词逐块覆盖 10 模块（定调/时空/人物锚定含「忽略棚拍背景只做参考」声明/掌镜人/产品拆图/背景光线/拍摄失误与进行中收尾/现场原声与按秒分镜）；禁词表一并写入。
3. **输出格式**：每套给中文版 + 英文框架版两版，英文版里台词保留中文原文加引号——海外模型画面服从英文框架、开口说引号里的中文，中文模型直接用中文版。
4. **输入字段**（用户只填这 6 项大白话）：视频时长、人物（年龄/性别/气质/穿搭）、地点与时间、谁在画外拍、是否带产品、2–3 句台词。字段缺项时让代写者按人设常识补齐并标注补了什么，不反问。

验收：代写产物逐块对 10 模块打勾，缺块退回重写；同一条视频 Prompt 抽 2–3 次挑口型与镜头最自然的一条，不抽一次就判死。

## UGC 写实增量三条（2026-12-25 蒸馏）

与上文 10 模块公式、模板 2 的关系：六规则与十块骨架已有，本节只补三处执行细节，不重复。

### 1. 失败提示词三陷阱（提交前扫一遍）

写实翻车常不是缺词，是词本身在下错指令。提示词里出现以下三类说法，先改再交：

- 「向镜头展示/介绍产品」类动词：把人物钉成演示者，必然摆拍。改成人物在做自己的事，产品在过程中被碰到、打开、用上，反应先于介绍。
- 「轻微晃动」类笼统瑕疵词：没给模型可渲染的具体毛病，等于没写。换成具名失误：构图慢半拍、变焦冲过头再收回、手挡镜头时对焦拉风箱一次、画框略偏。
- 「皮肤真实」类空泛写实词：无具体痕迹时模型默认美颜皮。换成可观察痕迹（毛孔、鼻周泛红、碎发、旧衣起球），并删掉一切美化形容词。

### 2. 角色表双抽选龄

生图模型普遍把人画年轻。角色表一次生成两张，只留年龄读数与设定相符的那张；表上的人若显小，整条视频会被一起拉小，事后改提示词救不回来。选龄在生表阶段定，不在出片后补。

### 3. 产品参考图按状态进程排

带产品的片子，参考图不只按「每元素一张」备，还按出场状态排：未开封/包装态 → 打开/使用态 → 关键细节特写（刻字、标志、纹理、扣件）。提示词里写明各状态出现的先后顺序，模型才不会把开封前后的样子搅在一起。细节文字在视频分辨率下默认不可读，要读清就单独给特写镜头或后期叠字，不指望模型。
