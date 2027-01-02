# CHANGELOG · lonewolf-web-frontend

## 1.8.1（2026-12-30）

- 新增 `references/kitesurf-cloud-browser.md`：Cloudflare Kitesurf 无状态浏览器三条接入路线、playground 免账号 CDP 实测数据（React/中文维基/HN 三样本）、与 Obscura 分工及不过盾边界；即用客户端 工作区工具目录下 `tools/kitesurf/kitesurf.mjs`。SKILL.md 路由表补无头浏览器一行（此前 obscura-headless.md 未挂路由，一并补上）。自有表述。

## 1.5.0（2026-12-24）

- 设计线量化门：新增量化反模板门（字族≤2、正文≤3字号档、首屏零<13px、行长分工65ch/80字符、每节≤1主CTA、过渡140–240ms、装饰禁令、图片与文案门）与双视口截图验收规格（桌面首屏+滚动段、390×844、单轮集中修复），进 process.md；首屏格式清单、四种 hero 空间方向、导航页眉规则、替代色域菜单、AI 状态视觉语言（单一隐喻/强度拨盘/语音四拍/叠加第三色）、色相漂移渐变法、图标主导色与剪影独立性进 overview.md；行长与字体层级分工写明进 principles.md；玻璃材质配方（L1–L3 栈、shine 边、字重升档）进 design-effects.md。
- 新增 `references/design/design-md-format.md`：设计系统文件双层格式（令牌规范值+散文语境、引用、分组撞名、明暗/断点分组、动效令牌、omitted、外部引用、十节序、组件变体与贴纸册、未知内容消费者行为、推荐令牌名、喂给生成工具与定向编辑格式、形容词落数值约束）+ 可填空模板。
- 新增 `references/design/extract-design-system.md`：源码/活页反抽流程（信号文件表、信号优先级、文件发现顺序、组件原型扫描、计算样式映射表、未观测标未知、抽取实现规格、氛围推断、颜色功能分组与近重复合并、环境约束推导、质量清单）。
- 新增 `references/web-mechanism.md`：检索两段式与查询纪律、实验特性两级门控、项目策略文件、Baseline 策略算术、回退预算量化、框架适配四条、旧模式扫描保留/可改判定表、持久化新手引导与语义骨架屏。
- 无障碍测量片段进 devtools-debugging.md：触控目标批量扫、对比度计算修坑版（祖先背景上溯+alpha 合成）、文档 .md.txt 取法。
- 响应式增量进 web 分卷：display-mode、update、scripting、国际化清单、dynamic-range/color-gamut、折叠屏 viewport-segments（实验标注）。
- SKILL.md 路由/触发词/硬规则、references/index.md 同步；版本 1.4.0 → 1.5.0。自有表述，无第三方署名。
## 1.4.0（2026-12-24）

- 新增 `references/walk-in-sites.md` 可逛网站（滚动漫游落地页）：概念与适用判断、六种走法选型表与平局裁决、3–6 站漫游规划、逐帧解码滚动引擎（scroll→time 缓动、时间映射表停顿、Worker 解复用解码、约 36 帧窗口、双帧混合、手机降分辨率、海报兜底、reduced-motion）、避坑清单（拖 currentTime 必卡、Blob worker 相对 URL、file 协议 fetch 失败、全帧 bitmap 内存、重复帧剔除、循环点冻结、多片段加载顺序）、素材三路线与访客式验收。自有表述带参数。
- SKILL.md 路由/触发词、references/index.md 同步；版本 1.3.0 → 1.4.0。

## 1.3.0（2026-12-24）

- 新增 `references/effects-catalog.md`：310 条效果/技法选型目录（12 类，名称+一句话用途+适用信号，逐条基于原文 description 实读）。
- 新增 `references/design-effects.md`：25 条深蒸馏（先出图再写码、高概念验收线、去AI味质量门、设计优先提示词、电影感滚动参数、滚动擦洗序列、3D巡游、雨玻璃折射、边框手电筒、水墨显影、人像重打光、照片网格涟漪、扫描投影、天空三职责、写实水面规则、粒子消散、地形等高线、镜头控制、程序化小鸟、Retina 分辨率、三种插画风格、游戏测试与像素游戏结构），自有表述带参数与验收判定。
- SKILL.md 路由/触发词、references/index.md 同步；版本 1.2.0 → 1.3.0。

## 1.2.0（2026-12-24）

- 新增 `references/devtools-debugging.md` 浏览器深度排障：证据分级与取数纪律、登录失败/Cookie 判定链、LCP 四段拆解与速查片段、内存泄漏三快照法、无障碍审计流程、扩展实测、排障通道连接问题。自有表述通用化，不绑定具体工具实现；SKILL.md 路由与触发词同步。
- 版本 1.1.7 → 1.2.0。

## 1.1.5（2026-12-23）

- 通用化改造：工作区备份/引擎等具体环境指向通用化；版本 1.1.4 → 1.1.5。

## 1.1.0（2026-12-22）

- 一级标题统一为「展示名（name）」，与 description 点名一致。
- 「监控与边界」拆成「监控与介入」与「边界申报」两节。
- 版本 1.0.4 → 1.1.0；description 重写为网页视觉 + 前端实现 + 扩展三合一入口，补触发词与「不用于」（后端、CI/CD、原生 App 界面）。
- 去平台化：不绑定单一内核，扩展线统一写为 MV3 清单规范；`chrome.*` 标注为"Chromium 系通用，其他内核按等价接口替换"。
- 身份登录示例改为中立的第三方身份提供方表述。

## 1.0.4（2026-12-04）

- C08 在询问访问时机前补充 `<all_urls>` 的实际读取范围与隐私影响；仍只问一次、未确认前不生成权限配置。
- 依据 v1.0.3 单臂复测暴露的缺口更新权限决策门；真实 Chromium 权限弹窗仍未测试。


## 1.0.3（2026-12-03）

- C08 权限门前移：对“任意网站 / 所有网址”先澄清用户手势单页还是后台全站；未确认前禁止给 `<all_urls>` manifest。当前页优先 `activeTab`，DOM 注入才加 `scripting`，后台跨站优先按需申请。
- 扩展 C08 评测断言同步，防止再次把宽权限配置当默认答案。


## 1.0.2（2026-12-03）

依据三份终审/独立评测报告的最终优化升级：

- **scrollend 兼容改判**（独立评测 P0）：`performance-responsiveness.md` 由【广泛可用】改为【新近可用】（Baseline newly available 2025-12；广泛可用预计 2028-06 前后），明确生产必须保留 `'onscrollend' in window` 检测 + 100ms 定时器回退。
- **tabs/activeTab 最小权限**（独立评测 P0）：`references/ext/core.md` 按"当前活动页+手势→activeTab / 非活动页→tabs / 跨站→scripting+host_permissions"三路径改写，新增权限最小化对照表；`references/ext/tabs.md` 同步并澄清 activeTab 不能替代后台枚举。
- **索引计数修正**：`references/index.md` "46 份 / 10 域" → "45 份内容 / 11 域 / 12 节"（与实物一致，45 链接无孤儿）。
- **8 份分卷补最小示例**：performance-loading、ui-components-{controls-theme, conventions, drilldown, menus, navigation, progress, tabs-toolbar}，各附 10—20 行可运行片段与降级说明。
- **19 份版本断言补截至日期**：统一加"兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准"；来源地址登记在技能来源台账（doc01—doc04），不随包分发。
- **设计线扩写**：design 四份由 121 行扩至 202 行（密度与留白、颜色角色、状态可见、图像与图形、响应式与断点、可信与克制、验收与失败模式、交接与迭代、替代思路、边界与非目标、清单维护）。
- SKILL.md：播报统一核心三字段「本轮效果｜状态｜待确认」+ 套件仲裁；实现线读取上限 ≤3；监控与边界补触发率【未测】声明。
- 新增 README.md、evals/RESULTS.md。

## 1.0.1 及更早

见技能管家来源台账 工作区来源档案/lonewolf-web-frontend.jsonl 的 iterate 记录。


外部引擎原址见 references/obscura-headless.md（https://github.com/h4ckf0r0day/obscura，0.3.0）与 references/kitesurf-cloud-browser.md（https://kitesurf.dev）。
