# 无障碍、用户体验与杂项（隐私 / PWA / Wasm）参考·内容优先、设备适配、自然交互与隐私

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：内容优先与降噪 · 多形态设备适配 · 自然交互 · Web 隐私实践

---

### 内容优先与降噪（scroll-state 查询 / `popover` / `details`）
- **场景信号**：「页面太乱」「固定头部太占地方」「弹窗/横幅太多」「把次要内容收起来」「向下滚动隐藏导航栏」。
- **现代做法**：
  - 页面加载时不弹订阅框、插页广告或全屏促销；法律必需的提示（如 cookie）用占视口远小于 15% 的非模态条，带文字按钮的关闭。
  - 阻塞式对话框只用于删除账号、付款、改个人资料等重大操作。
  - 为图片、广告、嵌入预留空间（`width`/`height`），不在已显示内容上方插入元素。
  - 固定/吸顶栏总高度低于视口 12%，单行，不叠放多条；多余项放进 popover 菜单或抽屉。
  - 向下滚动时隐藏顶栏、向上滚动立即恢复；底部标签栏同理向下滑出。
  - 次要 UI（菜单、溢出操作、提示卡）用 `popover` + `popovertarget`；长而少用的内容用 `details/summary`。较多选项用屏幕侧边的 popover 抽屉；成排相关项做横向滚动轮播。
- **取代的老写法**：自写 JS 浮层、永久工具栏、`scroll` 监听里算方向。
- **最小示例**：
```css
html { container-type: scroll-state; }
.top-bar { position: sticky; top: 0; z-index: 1; }
@container scroll-state((scrolled: bottom) and (scrollable: top)) {
  .top-bar { transform: translateY(-100%); }
}
.top-bar:focus-within { transform: none; }
:target { scroll-margin-top: 4rem; }
```
- **降级/兼容**：
  - scroll-state 容器查询【实验性·默认不用】（仅 Chrome/Edge 144）：不支持时顶栏不隐藏但仍可用；需要时用 `CSS.supports('container-type','scroll-state')` 检测，不支持再挂一个被动 `scroll` 监听，对滚动位置做上下限钳制（防橡皮筋回弹反向），且仅在下滚超过顶栏自身高度后才加 `is-hidden`，同时保留 `:focus-within` 不隐藏。
  - `popover`【新近可用】：检测 `Object.hasOwn(HTMLElement.prototype, "popover")`，缺失时才动态加载 polyfill，禁止无条件加载；polyfill 前不要使用 `popover` IDL 属性，改用 `setAttribute`；样式必须写成 `[popover]:is(:popover-open, .\:popover-open)`；并用 `@supports not selector(:popover-open)` 先隐藏未激活的 popover。
  - `commandfor`/`command` 【新近可用】：旧浏览器直接忽略；优先用 `popovertarget`，确需使用时在 `'commandForElement' in HTMLButtonElement.prototype` 为假时再动态加载 invokers polyfill。
- **坑点**：`transform` 隐藏不改布局，页面不会跳动；吸顶栏会遮挡锚点目标，要用 `scroll-margin-top` 补偿；`popover` 默认居中显示，需要贴着按钮时要另行定位。

### 多形态设备适配（容器查询 / 安全区 / 目标尺寸）
- **场景信号**：「手机、笔记本、折叠屏都要好用」「刘海屏被挡」「触屏按钮太小」「组件在不同容器里自适应」。
- **现代做法**：
  - 目标：所有控件至少 24×24 CSS px，触屏（`pointer: coarse`）至少 44×44；句内链接除外；复选/单选把 input 包进 `label` 并设置 label 尺寸；小图标用伪元素外扩命中区（`inset: -10px`），注意外扩区不要互相重叠或超出屏幕。
  - 组件布局用容器查询（`container: name / inline-size`），媒体查询只留给输入设备与用户偏好（`pointer`、`prefers-color-scheme`）。容器查询只能样式化其后代，不能样式化容器本身。
  - 边到边绘制时视口加 `viewport-fit=cover`，固定/贴边 UI 用 `max(0.75rem, env(safe-area-inset-*, 0px))` 补边；固定栏会遮焦点元素，在滚动容器上设 `scroll-padding-bottom`（顶栏则 top）≥ 栏高（含安全区），满足 2.4.11。
  - `text-wrap: balance` 只给短标题（h1–h3），`text-wrap: pretty` 给 `p, li`；不要用在 `*` 上。
  - 图标按钮必须有可访问名称，装饰图标 `aria-hidden="true"`。
  - 内容不裁切：320 CSS px 宽度下不溢出；媒体 `max-inline-size: 100%; block-size: auto`；`body` 用 `overflow-wrap: break-word`，仅链接与 `code` 用 `anywhere`；含文字的元素用 `min-block-size` 而非固定 `height`；导航与工具栏允许 `flex-wrap`；弹性子项设 `min-inline-size: 0`（控件除外）。
  - 数据表、地图等需二维布局的内容可在自身容器内横滚，给容器 `tabindex="0"`、`role="region"` 和名称。
- **取代的老写法**：按视口宽度写组件媒体查询；`html/body` 上 `overflow-x: hidden`；固定 `height` 的文字块；标题用省略号截断。
- **最小示例**：
```css
:root { --target-size: 24px; }
@media (pointer: coarse) { :root { --target-size: 44px; } }
button, select, textarea { min-block-size: var(--target-size); min-inline-size: var(--target-size); }
.product-list { container: products / inline-size; }
@container products (inline-size > 40rem) { .product-card { display: grid; grid-template-columns: 10rem 1fr; } }
```
- **降级/兼容**：`text-wrap: balance`【新近可用】、`pretty`【实验性·默认不用】（Firefox 不支持）；不支持时正常折行，无需回退。
- **坑点**：`inline-size` 容器上不能查询高度，要查高度必须用 `container-type: size` 且容器高度已确定；`overflow-x: hidden` 会让超出部分不可达，应修复过宽元素本身。

### 自然交互（反馈、可滑动、无鼠标可达）
- **场景信号**：「按钮要有 hover/按下效果」「下拉从触发点展开」「做可滑动轮播」「只有 hover 才显示的操作」。
- **现代做法**：
  - 每个控件要有 hover、按下（`:active`，如 `scale: .97`）、`:focus-visible` 三种可区分状态，且组合时每种效果都能看到。焦点环用 `outline: 2px solid CanvasText; outline-offset: 3px`（`CanvasText` 在浅色、深色和强制颜色下都与页面对比；若自设背景需自己保证 3:1；`currentColor` 在文字与背景同色时会失败）。
  - 弹出层要从触发器处展开：popover 用 `position-area: bottom span-right; inset: auto; margin: 0;`，`transform-origin` 对准贴着触发器的角。动画只用 `transform`/`opacity`，并用 `prefers-reduced-motion: no-preference` 包裹带弹性的部分。弹性曲线用会超过 1 的 `linear()`。
  - 横向滚动列表：`overflow-x: auto; scroll-snap-type: x mandatory` + 子项 `scroll-snap-align: start`。子项无可聚焦元素时，让滚动容器自身 `tabindex="0"` + `role="region"` + `aria-label`。
  - 大幅快速位移（如整屏面板滑入）可选加 6px 左右的短暂 `blur`，仅限大而短的移动，必须放在 reduced-motion 保护里（`filter` 不是纯合成器属性）。
  - 无鼠标可达：动作用 `button`，导航用带 `href` 的 `a`；菜单可悬停打开但也必须能点击、触屏、键盘打开，指针移到菜单上时不关闭，Esc 关闭；hover 才显示的操作也要在 `:focus-within` 与 `@media (hover: none)` 下可见。
- **取代的老写法**：`outline: none` 无替代；touch 事件手写滑动；仅 hover 展示的卡片操作。
- **最小示例**：
```css
.scroller { display: flex; gap: 1rem; overflow-x: auto; scroll-snap-type: x mandatory; }
.scroller > * { flex: 0 0 85%; scroll-snap-align: start; }
.card .actions { opacity: 0; }
.card:hover .actions, .card:focus-within .actions { opacity: 1; }
@media (hover: none) { .card .actions { opacity: 1; } }
```
- **降级/兼容**：`popover`【新近可用】（polyfill 规则同「内容优先降噪」节）；`popovertarget` 隐式锚点与 `position-area`【新近可用】，不支持时 `inset: auto` 会让弹层落在视口左上角，应在 `CSS.supports('position-area: bottom')` 为假时于 `beforetoggle` 里用触发器的 `getBoundingClientRect()` 设置 `top/left`；`linear()`【广泛可用】，但要在其前面先写一条 `ease-out` 之类关键字的 `animation` 声明，且 `linear()` 必须内联书写，不能经自定义属性，否则回退声明也会被丢弃。
- **坑点**：触屏上不能依赖 hover；带弹性的缩放动画要避开 reduced-motion 用户。

### Web 隐私实践（数据最小化 / Cookie / 第三方 / 头部）
- **场景信号**：「合规收集用户数据」「接入第三方嵌入/分享」「登出要清数据」「减少指纹追踪」「配置安全头」。
- **现代做法**：
  - 最小化与目的限定：只收满足当前任务的最粗粒度数据（问年龄段不问生日）；提供访客结算；用完即删；不做「以后可能有用」的收集；不把安全验证数据挪作营销；统计数据可加噪声（差分隐私）。
  - 透明：在输入框旁就近解释为什么要（不要埋进长隐私政策）；请求相机/定位等强权限前先说明理由；可考虑声明式 `<permission>` 元素，并在其内放普通按钮作回退；登出时返回 `Clear-Site-Data: "*"`；退出和删号要与注册一样容易；不用暗黑模式诱导同意。
  - Cookie 与存储：会话 Cookie 用 `Secure; HttpOnly; SameSite=Lax`；1:1 嵌入且不跨站共享状态的用 `Partitioned`（CHIPS）；不把令牌或个人信息存 `localStorage`；不依赖未分区的 `SameSite=None`；日志里自动脱敏邮箱、令牌、ID；敏感端点做限流以防批量爬取。
  - 第三方：用 DevTools 或 HAR 定期审计请求；重嵌入（视频等）采用 façade 模式，先放静态缩略图，点击后再加载 iframe，并优先用无 Cookie 域名；社交分享用静态链接代替 SDK；登录用 `navigator.credentials.get({identity:{providers:[…]}})`（FedCM）；结算、健康等敏感页尽量不加载第三方脚本。
  - 头部：`Referrer-Policy: strict-origin-when-cross-origin`；`Permissions-Policy: geolocation=(), camera=(), microphone=(), accelerometer=()` 默认全关，按需放开。
  - 反指纹：能力检测代替 UA 嗅探；确需设备信息用 `navigator.userAgentData.getHighEntropyValues([...])`；不用 canvas、字体列表、音视频设备枚举做设备指纹。
  - 用户权利：提供访问、更正、删除自己数据的入口；不因行使权利而拒绝无关服务。
- **取代的老写法**：UA 字符串嗅探；`localStorage` 存令牌；社交 SDK 全页加载；预先收集生日、手机号。
- **最小示例**：
```http
Set-Cookie: session_id=xyz; Secure; HttpOnly; SameSite=Lax
Set-Cookie: theme=dark; SameSite=None; Secure; Path=/; Partitioned
Referrer-Policy: strict-origin-when-cross-origin
```
- **降级/兼容**：`<permission>` 元素【实验性·默认不用】，必须内嵌回退按钮；`navigator.userAgentData` 仅部分浏览器提供，先判断是否存在；FedCM 需先检测并有传统登录回退；`Partitioned` Cookie 在不支持的浏览器里会被忽略为普通 Cookie。
- **坑点**：`Clear-Site-Data` 若涉及清缓存，不要放在主导航响应上（会拖慢低端设备渲染），改由子资源请求触发。

### 折叠屏双段布局【实验性·默认不用】

`horizontal-viewport-segments` / `vertical-viewport-segments` 媒体特性测铰链方向，六个 `env(viewport-segment-*)` 变量量各段位置尺寸；布局按段宽分配、内容避开铰链（如一屏滚动文、一屏固定图/地图）。实验提案，取用按 web-mechanism 两级门控，未经同意不作唯一布局。兼容断言截至 2026-12-24。
