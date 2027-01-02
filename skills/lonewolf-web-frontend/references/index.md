# 参考地图

先定功能线（设计 / Web 前端 / 扩展），再进对应域索引，最后只读命中的一两份分卷。不要把整包载入。

## 设计线（references/design/）

| 文件 | 内容 |
|---|---|
| `references/design/overview.md` | 视觉方向与界面文案：从题材推导、文字线框、颜色角色、记忆点、去模板清单 |
| `references/design/process.md` | 两遍工作法：设计计划模板、写代码前自审、构建与自评、交付前质量底线清单 |
| `references/design/principles.md` | 设计原则：内容优先、层级、密度、对齐、克制 |
| `references/design/defaults.md` | 常见默认套路清单，用于逐条对照自查 |
| `references/design/design-md-format.md` | 设计系统文件格式：令牌+散文双层、十节序、空模板、喂给生成工具与定向编辑 |
| `references/design/extract-design-system.md` | 从源码/活页反抽设计系统：信号优先级、计算样式映射、诚实纪律 |
| `references/web-mechanism.md` | 机制层：检索纪律、实验两级门控、策略文件、回退预算、框架适配、旧模式扫描判定 |

## Web 前端线（references/web/，45 份内容分卷，按 11 个域组织；域索引共 12 个小节）

先读 `references/web/index.md`，按“信号”定位域，再读域内具体分卷；域内只读命中的 `###` 小节。

| 域 | 分卷（均在 references/web/ 下） |
|---|---|
| 无障碍·UX·隐私·PWA·Wasm | accessibility-ux-misc-a11y、accessibility-ux-misc-ux-privacy、accessibility-ux-misc-pwa-wasm |
| 内置 AI·WebMCP | built-in-ai-webmcp-apis、built-in-ai-webmcp-webmcp |
| CSS 布局与条件 | css-layout、css-responsive、css-sizing-has |
| 表单 | forms-validation、forms-autofill、forms-controls |
| Web Components·HTML·JS·Temporal | html-webcomponents-js-wc-basics、html-webcomponents-js-wc-shadow、html-webcomponents-js-html-js、html-webcomponents-js-temporal |
| 性能 | performance-loading、performance-responsiveness、performance-telemetry |
| 安全与身份 | security-passkey、security-content、security-hardening、security-crypto-network |
| UI 原子 | ui-atoms-theme-icons-text、ui-atoms-scroll、ui-atoms-positioned-table |
| 交互行为 | ui-behaviors-1-animation、ui-behaviors-1-transitions、ui-behaviors-1-commands-interest、ui-behaviors-1-drag-scroll、ui-behaviors-2-motion、ui-behaviors-2-dom-modal-vt、ui-behaviors-2-scroll-gesture |
| UI 组件 | 先读 ui-components-conventions，再读 ui-components-disclosure / menus / navigation / overlays / controls-theme / progress / drilldown / tabs-toolbar |
| 视觉设计 | visual-design-color、visual-design-typography、visual-design-effects-masks、visual-design-html-in-canvas |

## 扩展线（references/ext/，7 份）

| 文件 | 内容 |
|---|---|
| `references/ext/core.md` | 总则：只写 MV3、先过红线；权限策略（permissions / host_permissions / activeTab / optional） |
| `references/ext/background.md` | Service Worker 生命周期、定时与调度、存储、组件消息、声明式网络拦截、MV2 迁 MV3 |
| `references/ext/page.md` | 内容脚本、注入、DOM 操作、代码隔离、用户脚本 |
| `references/ext/network.md` | 登录与外部接口、OAuth、跨域请求、扩展内置模型 |
| `references/ext/ui.md` | 弹窗、侧边栏、DevTools 面板、右键菜单、地址栏、图标 |
| `references/ext/tabs.md` | 标签页、窗口、截屏 |
| `references/ext/store.md` | 商店资料、隐私政策、提交前检查清单、驳回处理 |

## 效果选型与高阶方法（references/effects-catalog.md + design-effects.md）

310 条效果/技法选型目录（网页设计/3D/游戏/插画/UI/媒体/剪辑/电影等 12 类，名称+用途+适用信号）；标★的 25 条已深蒸馏进 design-effects.md（方向质量门、滚动叙事、指针表面效果、3D 场景、插画风格、游戏通用方法，带参数与验收判定）。先查表选型，再读深蒸馏条目实施。

## 可逛网站（references/walk-in-sites.md）

滚动漫游落地页完整工作流：六种走法选型（按走法不按行业）、3–6 站漫游规划、逐帧解码滚动引擎（Worker+VideoDecoder、约 36 帧窗口、双帧混合、时间映射表停顿）、避坑清单、素材三路线（实拍规格/静帧连走廊/替身标注）、访客式验收。

## 深度排障（references/devtools-debugging.md）

登录失败/401/Cookie 判定、LCP 四段拆解、内存泄漏三快照、无障碍审计、扩展实测、排障通道连接问题。先取底层证据再下结论，修完同口径复测。

## 组合建议

- 视觉改造：先 `references/design/overview.md`，再 `references/design/process.md`，然后读实现涉及的 Web 分卷。
- 表单：`references/web/forms-validation.md` 加 `references/web/accessibility-ux-misc-a11y.md`；涉及登录再读 `references/web/security-passkey.md`。
- 扩展开工：`references/ext/core.md` 打底，再按注入 / 联网 / 界面 / 发布各读一份。
- 兼容性不确定时，先看项目目标与当前官方兼容信息，不为找“最新写法”泛读全部主题。

## 轻量 3D 互动 / 小游戏

| 文件 | 内容 |
|---|---|
| `references/minigame-3d.md` | 资产分流三边界、设定板与白底参考图、包体预算与贴图分级压缩、变现位道具化、搜索查重与分享物裂变、双轨分级制片、最小闭环三步 |
| `references/design/spacing-tokens.md` | 间距令牌表：4px基数阶梯、三档用途、边距/栅格/槽宽、触控下限、留白层级与落地检查 |
