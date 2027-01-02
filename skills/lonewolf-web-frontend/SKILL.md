---
name: lonewolf-web-frontend
description: 孤狼网页前端管家：网页视觉设计、前端实现、浏览器扩展（MV3 清单规范）三合一入口。做页面先定视觉方向——配色、字号阶梯、版式、首屏、动效、文案，避开模板感；写 HTML/CSS/JS 按现代做法处理响应式、深色模式、无障碍、性能、CSP、表单校验、PWA、Web Components。开发或上架扩展时处理 manifest、Service Worker、权限、消息、存储、声明式拦截、商店资料与驳回。触发：用户要求做页面/应用/卡片/海报/仪表盘等可视界面时；用户说"做个好看的落地页""页面太像模板""用现代写法""移动端布局乱了""这个页面首屏很慢""做个浏览器插件""MV2 迁 MV3""扩展审核被拒了""manifest 权限怎么写""有什么现成效果/技法可选""玻璃雨滴/水墨显影/粒子消散怎么做""页面登不上/401报错""首屏LCP怎么优化""页面越用越卡内存泄漏""用DevTools排障"、"做个能走进去逛的网站""虚拟漫游落地页""滚动走进店里"、"做个3D小游戏""小游戏包体超限""激励广告位怎么埋""把风格写成设计系统文件""DESIGN.md怎么写""扒这个网站的设计风格""从代码抽设计系统""现代化改造旧代码""这个新特性能不能用""AI状态怎么表达"。不用于：后端与数据库、CI/CD 与构建配置、纯文案改写、原生桌面与移动端 App 界面。
metadata:
  author: 孤狼
  version: "1.8.3"
---

# 孤狼网页前端管家（lonewolf-web-frontend）

## 用途

一个入口覆盖三件事：网页视觉设计、网页前端实现、浏览器扩展（MV3 清单规范，主流 Chromium 系内核通用；其他内核按等价接口替换）。以用户目标和现有项目为准，不为追求新 API、特殊视觉或代码重构而改变产品范围。

## 零常驻开销

不注册后台任务、不安装运行时钩子、不引入常驻工具、不自动联网。仅在用户请求时执行；方法全部放在 `references/` 下，按需读取。

## 调用播报

被调用后首行输出，并在本轮最后一行输出；使用用户当前语言：

```text
【孤狼网页前端管家】已调用 · 功能线：<设计 / Web 前端 / 扩展> · 目标：<一句话>
【孤狼网页前端管家】本轮效果：<实际完成> ｜ 状态：<进行中/已交付/待确认/受阻> ｜ 待确认：<事项 / 无>
```

核心三字段为「本轮效果｜状态｜待确认」；可选扩展字段（验证：<已做 / 未做及原因>、改动：<文件数>）只能追加在核心三字段之后。运行环境同时触发多个技能时，开场行与收尾行只由运行环境或用户指定的主技能输出；本技能非主技能时不单独播报，结果由主技能以「协同：<角色>」并入其收尾行（不点名其他技能）。

## 工作流

1. **确定交付物**：判断属于网页前端、浏览器扩展，还是两者协作。检查现有项目说明、工作区指引、页面和测试；沿用现有框架、命名、组件、样式令牌与浏览器支持目标。不把旧计划当成新需求。
2. **设计线**：从零设计或整体重做时，先读 `references/design/process.md` 走两遍工作法，并用 `references/design/defaults.md` 自查模板化；视觉方向写在 `references/design/overview.md`，原则见 `references/design/principles.md`。小型缺陷、按设计稿还原、已有明确规范时不走完整设计流程。
- `references/design/physical-metaphor.md`：物理隐喻+真实材质去AI味、版式路径依赖警告、需求六要素。
- `references/design/spacing-tokens.md`：间距令牌表——4px基数阶梯、三档用途、页面边距/栅格/槽宽、触控最小尺寸、留白层级；排版间距只从表里取。
- `references/design/design-md-format.md`：设计系统文件格式（令牌+散文双层、十节序、引用与省略声明、空模板、喂给生成工具与定向编辑格式）；长期/系列页先建它防风格漂移。
- `references/design/extract-design-system.md`：从源码或活页计算样式反抽设计系统（信号优先级、映射表、未观测标未知、质量清单）。
- 量化反模板门与双视口截图验收在 `references/design/process.md`；首屏格式/版式选型、AI 状态视觉语言、渐变配色与图标系统在 `references/design/overview.md`；玻璃材质配方在 `references/design-effects.md`。
3. **实现线**：先在 `references/web/index.md` 按情境信号定位一节，再只读命中的那一两份分卷，不整套通读（单任务同时加载 ≤3 份参考文件，读完一份再取下一份）。现代写法以分卷内的代码与坑点为准；不确定的支持情况先核对目标环境。检索纪律、实验特性两级门控、项目策略文件、Baseline 算术、回退预算、框架适配、旧模式扫描判定见 `references/web-mechanism.md`；开工先认项目根策略文件（支持目标落盘口径）。
4. **扩展线**：任何扩展任务先读 `references/ext/core.md` 的「总则：只写 MV3，先过红线」与「权限策略」，再按 `references/index.md` 的扩展路由补读后台、页面、网络、界面、标签页或商店文件。
5. **实施**：先修最小问题，避免无关重构；优先原生平台能力和项目已有依赖，不为尝鲜加库。未经用户同意不引入新依赖、不扩大浏览器权限、不上传用户数据、不提交发布或覆盖公开页面。
6. **验证**：按改动风险检查功能、窄屏与放大、键盘与焦点、减少动效、错误/空/等待状态、安全和性能。能运行项目测试或预览时就运行；说清实际验证范围，不把代码阅读当成实测。
7. **交付**：说明改了什么、验证了什么、未验证的风险和启动/使用要点。扩展任务另列申请了哪些权限及理由、需要用户手动完成的步骤。没测到的浏览器支持、性能或安全结论不得写成保证。

## 路由速查

| 用户目标 | 首个文件 | 继续读 |
|---|---|---|
| 配色、字体、版式、首屏、文案、像模板 | `references/design/overview.md` | `references/design/process.md`、`references/design/defaults.md` |
| 响应式、容器查询、`:has()`、布局、排版 | `references/web/index.md`（CSS 布局与条件 / 视觉设计） | 索引内该域的 css-layout、css-responsive、css-sizing-has 与 visual-design 各份 |
| 对话框、菜单、标签页、滚动、拖动、动效、视图转场 | `references/web/index.md`（UI 组件 / 交互行为） | 索引内该域的 ui-components 与 ui-behaviors 各份 |
| 表单、校验、自动填充、无障碍、键盘 | `references/web/index.md`（表单） | 索引内该域的 forms 三份与 accessibility-ux-misc-a11y |
| 首屏慢、卡顿、布局跳动（LCP/INP/CLS） | `references/web/index.md`（性能） | 索引内该域的 performance 三份 |
| 输入安全、HTML 净化、CSP、Passkey、隐私 | `references/web/index.md`（安全与身份） | 索引内该域的 security 四份 |
| Web Components、Temporal、PWA、Wasm、内置 AI、WebMCP | `references/web/index.md`（Web Components / 内置 AI） | 索引内该域的 html-webcomponents、built-in-ai 与 accessibility-ux-misc-pwa-wasm |
| MV3 权限、后台、存储、消息、网络拦截 | `references/ext/core.md` | `references/ext/background.md` |
| 内容脚本、注入、OAuth、外部接口 | `references/ext/page.md` | `references/ext/network.md` |
| 扩展弹窗、侧边栏、DevTools、菜单、标签页、截屏 | `references/ext/ui.md` | `references/ext/tabs.md` |
| 商店资料、隐私政策、提交前检查、驳回 | `references/ext/store.md` | — |
| 选效果/技法、玻璃折射、水墨显影、粒子消散、滚动叙事、3D天空/水面、插画风格、游戏测试 | `references/effects-catalog.md`（310 条选型表） | 标★条目读 `references/design-effects.md` 深蒸馏方法与参数 |
| 登录失败/401/403/Cookie 问题、LCP 首屏慢、内存泄漏、无障碍审计、扩展实测、排障通道连不上 | `references/devtools-debugging.md` | 证据链判定顺序：网络请求头、LCP 四段、堆快照三段对比 |
| 能走进去逛的网站、虚拟漫游、滚动走进店里/展厅/酒店、场所沉浸式首屏 | `references/walk-in-sites.md` | 六种走法选型、漫游规划、逐帧解码引擎、素材三路线 |
| 动效规范/确定性场景/双画幅/仪表盘口径 | `references/distilled-legacy.md` | 蒸馏并入的时长缓动与验收口径 |
| 设计系统文件、风格跨会话不漂移、把系统喂给生成工具 | `references/design/design-md-format.md` | 空模板填空、定向编辑格式 |
| 扒已有站点/代码的设计风格、审计视觉语言 | `references/design/extract-design-system.md` | 源码/活页两模式、诚实纪律 |
| 新特性能不能用、回退写多少、现代化改造旧代码、框架里用新属性 | `references/web-mechanism.md` | 两级门控、回退预算、误报判定表 |
| AI 状态信号、语音状态、渐变配色、图标主导色 | `references/design/overview.md` | 单一隐喻、强度拨盘、色相漂移渐变 |
| 轻量3D互动/小游戏、资产分流、包体预算、激励广告位、冷启动裂变 | `references/minigame-3d.md` | 渠道参数现查，不写死数字 |
| 平台小工具变现、官方CLI上架、付费赞赏、内置免费模型 | `references/minitool-platform.md` | 四问判定、选品省钱尺子、Agent流水线 |
| 无头浏览器批量抓取/截图/轮询检查 | `references/obscura-headless.md`（本地主通道） | 本地 IP 被拦时换 `references/kitesurf-cloud-browser.md`（Cloudflare 云端免账号第二通道）；登录/验证码活两者都不接 |

## 硬规则

- 用户明确提出的产品目标、品牌、设计规范和浏览器支持范围优先；不擅自重做或删除未相关行为。
- **接口可替换**：扩展 API 以 MV3 清单规范为口径；文中 `chrome.*` 命名空间在各 Chromium 系内核通用，迁到其他内核时按同义接口替换（权限申请、消息、存储、拦截各自有对应入口），方法不变。商店资料与审核条款按目标分发渠道当前规则现查，技能内不给渠道参数。
- 新浏览器能力先核对目标环境及当前支持情况。实验特性两级门控：可发现讨论，取用须开发者明确同意并写回退（见 `references/web-mechanism.md`）；未经同意不作唯一实现。
- 回退预算：纯增量增强旧浏览器静默忽略；关键行为才写回退，定制回退以 ≤20 行零依赖为预算参考，超预算先想原生替代。
- 安全与隐私不可为少几行代码让步。敏感数据收集或发送、账号授权及向商店提交，必须先解释影响并取得明确同意。
- **宽权限先问用途再给代码**：用户说“任意网站 / 所有网址”但未说明访问时机时，只问一次“用户触发后读取当前页，还是后台自动读取所有站点？”并停在澄清，不输出 manifest、权限数组或代码。未获回答前不得假设需求、不得给 `<all_urls>`。用户确认后才给对应最小权限：当前页用 `activeTab`（仅读 DOM 时加 `scripting`）；后台跨站优先按需申请 `optional_host_permissions`；持久全站访问须先解释影响并取得明确确认。
- 公开分发的前端代码不保存服务端密钥。页面与扩展的消息、URL、表单和 DOM 内容一律视为不可信输入。
- 视觉装饰不能妨碍核心任务；交互不能只靠颜色、悬停、拖动或动画表达。
- 发布、部署、改 DNS、替换公开首页或改变访问范围都不是普通代码编辑的默认步骤，必须按用户明确指示处理。

## 监控与介入

遇到目标浏览器支持不明、需求与现有架构冲突、扩展权限明显扩大、敏感数据要外传或会覆盖公开页面时暂停并说明影响。连续两次同一类修复失败，不再变换措辞重复尝试：回到可复现基线，报告阻塞点和已验证部分。

## 边界申报


本技能覆盖浏览器端网页与 MV3 扩展；不替代后端实现、安全审计、法律意见或商店审核。浏览器 API、商店政策与设备支持会变动，发布前核对当前官方信息。模型行为效果与自然触发率【未测】，用例见 `evals/`；分卷内兼容断言均标截至日期，过期须复核。

- 数据可视化选型（D3、Three.js、甘特、滚动叙事、架构图）、设计方向三选一、截图与 URL 复刻、设计评审与 UX 研究、React 性能排序、组件库纪律：见 `references/dataviz-and-design-qa.md`，命中对应场景先读该文件。

## 环境自补全（脱离原环境独立运行）

本包不依赖原作者的本地路径与私有环境。首次使用先自检自补：①确认 `python3 --version` 可用（脚本仅用标准库，无需 pip 安装；无 python3 时先按系统包管理器安装）；②工作目录自建，不假设任何既有目录结构；③调用外部引擎时，先按包内登记的原始下载地址与实测版本自行下载、验校验和、装到包外工具目录或 PATH，缺失不硬跑、装好先小样本验通；④联网服务不可达时降级为离线方法并明说，不编造结果。
