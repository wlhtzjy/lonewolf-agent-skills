# UI 组件现代做法·面包屑、响应式导航栏与导航抽屉

覆盖：面包屑 · 响应式站点导航栏 · 导航抽屉

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 面包屑（`nav` + `ol` + `aria-current`）
- **场景信号**：“显示当前位置的路径”“层级导航”“箭头/斜切样式的面包屑”。
- **现代做法**：
  - `<nav aria-label="Breadcrumbs">` > `<ol>` > `<li><a>`，层级有序用 `ol`；当前页（最后一项）仍是链接，加 `aria-current="page"`。
  - 分隔符不写进标记：`.breadcrumb > ol > li + li::before { content: "/" / "" }`（空替代文本把它移出无障碍树）。图标分隔符保持装饰性。
  - 布局 `flex-wrap` + `gap`。任何样式都必须读得出“路径”：保留分隔符或箭头/斜切形状，胶囊/标签/分段条别去掉分隔符，否则像标签页。默认用“朴素链接+分隔符”。
  - 分段条（bar）不换行：容器宽度不足时用容器查询（阈值取自然宽度向上取整）改为纵向堆叠，行间 1px `border-block-start`，箭头转向下，圆角用固定值（`999px` 变高后成椭圆）；容器 `overflow: clip` 裁圆角，端部链接同半径，使内缩焦点环不被切。
  - 斜切/箭头形状：优先 `corner-shape: bevel` + 不规则 `border-radius`（用逻辑角属性，RTL 自动镜像）；负 `margin-inline-start` 重叠；只有 `corner-shape` 做不到（如带凹口）才用 `border-shape: polygon()`，且 polygon 坐标不随逻辑属性翻转，需 `:dir(rtl)` 手写镜像。一条路径只用一种形状。
  - 重叠时用 `z-index: calc(sibling-count() - sibling-index())` 让前段在上，聚焦的 `li:has(> a:focus-visible)` 抬到最上。
  - 对比度：文字 4.5:1，焦点环 3:1；当前页除颜色外保留字重；`:focus-visible` 链接 `position: relative; z-index: 1`；形状段用负 `outline-offset`。
  - `forced-colors: active`：恢复当前页边框/下划线；遮罩图标分隔符需 `forced-color-adjust: none` + `CanvasText`。
  - 可选：长路径（>3 项）在窄容器折叠中间项到“…”弹层，保留首项和末两项，无脚本时显示全部；祖先标签单行截断但不截断当前页；祖先的兄弟菜单用独立按钮，不放进 `<a>`。
- **取代的老写法**：`ul` + 文本 `>` 分隔符；把当前页做成纯文本；伪元素分隔符不加空替代文本。
- **降级/兼容**：`corner-shape`【实验性·默认不用】（仅 Chromium）——基础样式保持带分隔符的矩形段，形状相关全部（`corner-shape`、半径、padding、重叠 margin、`content:none`）放进 `@supports (corner-shape: bevel)`；圆角不是斜切的可接受降级。`sibling-index()`【新近可用】——缺失时后段盖住前段箭头尖，箭头形状需同时门控 `@supports (corner-shape: bevel) and (z-index: sibling-index())`。`border-shape`【实验性·默认不用】——降级用同一 polygon 的 `clip-path`（会裁掉边框/轮廓，焦点改用颜色变化+负 offset；forced-colors 下丢掉 clip，改带 `2px solid LinkText` 的矩形段并恢复文字分隔符）。
- **坑点**：胶囊式无分隔符=看起来像过滤器；仅靠颜色标当前页不合格。

### 响应式站点导航栏（`popover` 折叠 + 容器溢出测量）
- **场景信号**：“顶部导航在窄屏变汉堡菜单”“带下拉子菜单的站点导航”“标出当前页”。这是导航而非应用菜单：链接留在 Tab 序里，**不要** focusgroup、`menubar/menu/menuitem` 角色、`aria-haspopup="menu"`、方向键处理。
- **现代做法**：
  - 窄/宽共用一个 `<nav aria-label="Primary">`，包在 `<header class="site-header">` 里；折叠态是默认（无 JS 也是折叠）。菜单按钮 `popovertarget="site-menu" popovertargetaction="toggle" aria-controls`，可见文字“Menu”即名称，图标装饰性隐藏；列表 `<ul popover="auto">`，紧跟触发器放置。（这里用 `popovertarget`，一个开关不需要 invoker commands。）
  - 窄布局：菜单 `position: fixed; inset: auto; inset-block-start: anchor(--menu-button bottom); inset-inline-end: 1rem; inline-size: min(80dvw, 24rem); max-inline-size: calc(100dvw - 2rem); block-size: fit-content; max-block-size: calc(100dvh - 6rem); overflow: auto`；按钮 `anchor-name: --menu-button`；`.header-inner > * { flex-shrink: 0; white-space: nowrap }` 以便测量自然宽度。
  - 宽布局：不用写死断点，由脚本在“品牌+操作+所有链接这一行放得下”时给 header 加 `is-wide`；宽布局下隐藏按钮、把列表重置成内联 `display:flex`（`position: static`，去掉背景/边框/阴影，`::backdrop { display:none }`）。判定：测量内层行 `scrollWidth <= clientWidth`；测量时临时加 `is-measuring`（`transition:none`）并在 rAF 里移除，否则每次 resize 菜单都会从内联样式动画而闪烁；折叠时才保留 `popover` 属性，内联时移除（移除会关掉已打开的菜单，所以记录之前是否开着，仍是折叠就再 `showPopover()`）；用同一函数挂 `ResizeObserver`（header 和列表各一个）；内联时每次通知都重测，折叠时只在 header 宽度变大时重测（否则每次缩小都切回内联测量会抖动）；代价是折叠后自己变小（如翻译更短）要等 header 变宽才恢复。不要用“隐藏的触发器”推断布局。
  - 嵌套：触发器用 `<button aria-expanded aria-controls>`，紧跟子列表；**不要**用 `<details>/<summary>`（读屏可能念成 “summary”/“disclosure triangle”）。子列表在标记里**不写** `popover`：窄布局是行内展开（脚本设 `hidden` 并在点击里切换 `hidden` 与 `aria-expanded`，hidden 由脚本而非标记设置），宽布局由脚本设 `popover="auto"`、清除 `hidden`，由原生 `toggle` 驱动 `aria-expanded`。统一在同一布局函数里：`wide ? setAttribute("popover","auto") : removeAttribute("popover"); submenu.hidden = !wide;`。必须用 `setAttribute/removeAttribute`，不要用 `popover` 属性（polyfill 下有竞态）。不要写 document 级点外部/Esc/焦点还原处理，原生 popover 已提供。
  - 悬停预览（仅宽布局）：`matchMedia("(hover: hover)")` 且 `pointerType !== "touch"` 时，父 `<li>` `pointerenter` → `submenu.showPopover({ source: trigger })`，`pointerleave` 时若仍只是悬停预览就关；预览中用户点触发器则清预览标志并 `preventDefault()`（让点击“钉住”而非切换关闭）；**不要**在键盘聚焦时打开，只有 Enter/Space 切换；焦点移出整个 `li`（`focusout` 且 `relatedTarget` 非空且在外）就关。
  - 宽子菜单：`position: absolute; position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline; inset: auto; height: auto`（Safari 否则把它拉伸到放置区域）`; inline-size: max-content; min-inline-size: 12rem; margin-block-start: .5rem; overflow: visible`；用 `::before` 桥（`inset-block-end:100%; block-size:.5rem`）跨过外边距缝隙，避免移向子菜单时触发 `pointerleave`；`.dropdown-list:not(:is(:popover-open, .\:popover-open)) { display: none }`（也避免脚本设 popover 前展开的窄布局子列表撑宽被测行）。
  - 当前页：`aria-current="page"` + `[aria-current="page"]` 作样式钩子，不能仅靠颜色（WCAG 1.4.1），指示器对背景 ≥3:1；`forced-colors: active` 下调整边框/当前页指示。
  - 动画（可选）：`@starting-style` + transition 含 `display, overlay` + `allow-discrete`，只动 `opacity/translate`，尊重 reduced-motion。窄布局子列表滑下展开（可选）：`[hidden]` 列表保持渲染 `display: grid; block-size: 0`，`interpolate-size: allow-keywords` 过渡到 `auto`，用 `clip-path: inset(-6px)`（至少=焦点环宽度+偏移）而非 `overflow: clip`（会裁焦点环），`content-visibility: hidden` 并把它纳入 transition + `allow-discrete`；限定在折叠布局 + no-preference，宽布局的 popover 子菜单不能被裁。
  - 使用逻辑属性，`dvw/dvh` 作视口限制，可见的 `:focus-visible`。
- **取代的老写法**：写死 `@media (max-width: 768px)` 断点；`details` 做导航下拉；JS 自写点外部关闭与 Esc。
- **降级/兼容**：无脚本时没人加 `is-wide`，header 保持折叠：按钮开原生 popover、子菜单是嵌套列表——不要另写 no-js 布局或 `no-js` 类。`anchor()` 函数【新近可用】：在 `anchor()` 声明**之前**先写一个绝对偏移回退（如 `inset-block-start: 4.75rem`，约等于头部高度）；不支持的 `anchor()` 声明会被丢弃而保留前一条，**不要**为此包 `@supports`。宽子菜单没有锚点定位时：`@supports not (position-area: block-end)` 里设 `position: fixed; margin: 0`，并在 `toggle` 的 `newState === "open" && !CSS.supports("position-area","block-end")` 时用触发器与子菜单的 `getBoundingClientRect()` 算 `top/left`（下方放不下就翻到上方，`left` 夹在 `[0, innerWidth - width]`）。`@starting-style`/`transition-behavior`【新近可用】，缺失只是瞬间开合；`interpolate-size`【实验性·默认不用】——滑下动画规则要放进 `@supports (interpolate-size: allow-keywords)`，否则缺失时会直接“咔”地关上；`content-visibility`【新近可用】。
- **坑点**：测量用的宽度会被已展开的窄布局子列表撑大，必须先把它隐藏。

### 导航抽屉（模态 `dialog` + 横向 scroll-snap）
- **场景信号**：“侧滑抽屉菜单”“手机汉堡抽屉，可以滑动关闭”。
- **现代做法**：
  - 选元素：只作抽屉→`<dialog>` + `showModal()`；同一元素宽屏还要变成常驻侧栏→`<div popover="manual" role="dialog">`，并在作侧栏时去掉 `role`（`<dialog>` 总被暴露为对话框，而侧栏不是）。
  - 原理：顶层元素 + 横向滚动容器的两个 snap 停靠点（开/关），滑动手势交给浏览器；滚动驱动动画把 `::backdrop` 不透明度绑到滚动位置；`IntersectionObserver` 观察面板是否完全进出视口来关闭/更新状态。
  - 标记：`<dialog id="drawer" aria-label>` > `.Drawer-scroller` > `<nav class="Drawer-sheet">`（里面有带 `autofocus` 的关闭按钮 + 导航）；触发器 `aria-label="Menu" aria-expanded="false" aria-controls`。对话框必须有可访问名。
  - 重置 dialog：`inset:0; width/height:auto; max-*:none; margin:0; padding:0; background:transparent; border:0; overflow:visible`；`--drawer-width: min(20em, 80dvw, 100dvw - 24px)`（窄屏露出约 20% 页面作“点击外部可关”提示）；`::backdrop { background:#000; opacity: calc(var(--drawer-backdrop) / 2) }`。
  - 滚动器：`display:grid; grid-template-columns: var(--drawer-width) 100%; overflow-x: scroll; overscroll-behavior: none; scrollbar-width: none; scroll-snap-type: x mandatory`；`::after` 空占位 `scroll-snap-align: end; scroll-initial-target: nearest`（使抽屉进入顶层时已在“关闭”位置）；面板 `scroll-snap-align: start; height: 100svh`（用 `svh` 避免 iOS 地址栏变化时高度跳动）；平滑滚动仅在 no-preference。
  - 背景渐隐：整块包进 `@supports (animation-timeline: scroll())`（否则不支持的浏览器仍解析 `@keyframes`，`0%` 值会让遮罩永远不透明）；`.Drawer { timeline-scope: --drawer-fade; animation: fade-drawer-backdrop linear both; animation-timeline: --drawer-fade }`，滚动器 `scroll-timeline: --drawer-fade x`；`@property --drawer-backdrop { syntax:'<number>'; inherits:true; initial-value:0 }` 是**必需**的（否则按字符串，无法插值，0→1 直接跳）；keyframes `0% {--drawer-backdrop:1}`、`100% {…:0}`。
  - 开关：`openDrawer()` 先 `showModal()` 再 `scroller.scrollTo({left:0, behavior:'auto'})`；`closeDrawer()` 只滚回占位（`left: scroller.offsetWidth`），**不要**直接 `close()`（会在动画中途移出顶层）；`IntersectionObserver`（`root: drawer`，threshold `[1/innerWidth, 1]`，批量时只取 `entries.at(-1)`）作为状态唯一真相：ratio < 阈值→`drawer.close()` 并 `aria-expanded=false`；ratio===1→`aria-expanded=true`。点击面板外（`!sheet.contains(e.target)`）→`closeDrawer()`（**不要**用 `closedby="any"`：对话框铺满视口，点击落在 dialog 而非 `::backdrop`，且会无动画关闭）；`cancel` 事件里 `preventDefault()` 后 `closeDrawer()`（重复 Esc 无用户激活时 `cancel` 可能不可取消，会瞬间关闭，先检查 `event.cancelable`）。
  - 兼作侧栏的变体：`popover="manual"`（不要 auto/hint，其轻关闭会在滑动中途触发），`showPopover()/hidePopover()` 替代 `showModal()/close()`；因 popover 非模态，需手动：打开时给主内容 `inert`（若有同级 header/footer 地标也要）、加 `aria-modal="true"`；关闭时还原并 `openBtn.focus()`；Esc 用 document 级 `keydown`（popover 不触发 `cancel`）；observer 在页面加载时也会报“关闭”，用 `aria-modal` 是否存在过滤。随媒体查询（`matchMedia`）切换 `role`。
- **取代的老写法**：JS 驱动 `transform` 的指针拖拽抽屉；`position: fixed` + z-index 遮罩。
- **降级/兼容**：scroll snap【广泛可用】、IntersectionObserver【广泛可用】。滚动驱动动画【新近可用】；不支持时检测 `CSS.supports('animation-timeline: scroll()')`，用 `scroll` 监听写 `--drawer-backdrop = 1 - scrollLeft / sheet.offsetWidth`（此时无需 `@property` 兜底）。`scroll-initial-target`【实验性·默认不用】（仅 Chromium）——不支持时在 `openDrawer()` 里 `showModal()` 之后 `scrollTo({left: offsetWidth, behavior:'instant'})`，再等**两帧** rAF（一帧不够，第二次 `scrollTo` 会取消第一次）再滚回 0。`@property`【新近可用】。侧栏变体需更广支持时直接不用 popover：去掉属性，改 `position: fixed` + 高 `z-index`、同级元素充当遮罩（共用 `--drawer-backdrop`）、用类切换显隐，打开后 `closeBtn.focus({preventScroll:true})`。
- **坑点**：IntersectionObserver 在加载时也会说“已关闭”；`scrollTo` 的 `behavior:'auto'` 才会遵循 CSS 的 reduced-motion 设置。
## 最小示例（面包屑）

```html
<nav aria-label="面包屑">
  <ol style="display:flex; gap:.5rem; list-style:none; padding:0; margin:0;">
    <li><a href="/">首页</a></li>
    <li aria-hidden="true">/</li>
    <li><a href="/docs">文档</a></li>
    <li aria-hidden="true">/</li>
    <li><a href="/docs/install" aria-current="page">安装</a></li>
  </ol>
</nav>
```

当前页用 `aria-current="page"` 标注；分隔符是装饰，`aria-hidden` 避免读屏逐条念出。站点导航栏与抽屉的完整降级见正文。
