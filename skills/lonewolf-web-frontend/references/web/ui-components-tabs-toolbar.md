# UI 组件现代做法·标签页与工具栏

覆盖：标签页 · 工具栏

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 标签页（`focusgroup="tablist"` + `hidden="until-found"`）
- **场景信号**：“选项卡切换内容”“标签太多放不下怎么办”“选中标签的下划线”。**不要**把它（或 ARIA tabs 模式）用于页面导航，即使视觉上是标签页。
- **现代做法**：
  - 结构：`<div focusgroup="tablist" aria-label>` 里放 `<button type="button" aria-selected>`（focusgroup 自动赋予 `tablist/tab` 角色，不要自己写 roving tabindex）；面板 `role="tabpanel" aria-labelledby=对应标签`；不加 `aria-controls`（无读屏使用）。**初始状态必须在 HTML 里渲染好**：除选中面板外都 `hidden`、选中标签 `aria-selected="true"`，否则脚本前所有面板叠在同一网格单元里。
  - 未选中面板用 `hidden="until-found"`（保持可被页内查找），要排除查找则用裸 `hidden`；用 `beforematch` 事件同步标签/面板选中状态；可见面板若无可聚焦内容则 `tabindex="0"`，隐藏面板移除之。
  - 选中方式：默认“选择跟随焦点”；当展示面板有代价（按需加载/渲染慢、选中有副作用如改 URL/统计/播放/保存、各面板高度差异大导致页面位移）时改“激活后选中”。无论哪种，进入组时焦点要落在选中项：用 `focusgroup="tablist nomemory"`，并把 `focusgroupstart` 属性移到当前选中标签（选择可在无焦点时变化：页内查找/脚本）。
  - 选中样式：用 `[aria-selected="true"]` 驱动，**不得改变标签尺寸**（padding/border/margin/font-size/font-weight 都不行）；不能仅靠颜色（WCAG 1.4.1），用伪元素的 `border-block-end` 画下划线——**不要**用 `box-shadow` 或背景（forced colors 会移除）。要在标签间动画下划线，用锚点定位把伪元素放到 tablist 上并系到选中标签。
  - **不要**给面板元素本身加 padding/border/margin/background：`hidden=until-found` 不是 `display:none`，隐藏面板仍渲染这些，形成空条带；放进面板内部的子包装上。`until-found` 面板仍参与 grid/flex 布局，`gap` 会为每个隐藏面板留空，所以把所有面板放同一网格单元或避免用 gap。
  - 放不下时保持**单行**，不要换行：①滚动（默认，触屏优先）：tablist `display:flex; overflow-x:auto`，标签 `flex: none`；可选 `scroll-snap-type: inline proximity` + 标签 `scroll-snap-align: start`（proximity 而非 mandatory）；每次选择变化用 `scrollIntoView({ block:'nearest', inline:'nearest', container:'nearest' })`（`container: 'nearest'` 只滚 tablist 不滚页面，也覆盖查找等无焦点选择）；边缘淡出提示见下。②溢出菜单（主标签少+长尾、用指针多）：③收缩非活动标签（用户创建的标签，如文档编辑器），可与①②组合。
  - 淡出边缘：在滚动器自身用 `mask`——一层不透明（`linear-gradient(black, black) no-clip subtract`）减去两端渐变带（`no-clip`，只遮带，所以焦点环不会被隐藏），带宽由 `@property --fade-start/--fade-end`（`<length>`，**必须**注册否则不插值而跳变）驱动，`animation-timeline: scroll(self inline)` + `animation-range: 0 var(--fade-size), calc(100% - var(--fade-size)) 100%`；内容放得下时时间线不活动，无淡出。方向与位置是物理的，RTL 需 `:dir(rtl)` 翻转 `--fade-dir/--fade-start-pos/--fade-end-pos`；竖向用 `to bottom` 与 `scroll(self block)`。滚动器若用 snap 或含可聚焦项，设 `scroll-padding-inline` = 淡出宽度。
  - 溢出菜单细节：“More”按钮放在 tablist **外**（tablist 只能含标签），用图标+可访问名（文字会像又一个标签），无溢出时 `hidden`（不会循环：显示它只会让 tablist 更窄，仍有溢出）；用 `IntersectionObserver`（`root: tablist, threshold: 1`）检测溢出（部分可见即视为溢出）；溢出标签用 `visibility: hidden`（保留布局盒以便再次报告“已放下”，同时离开焦点序与无障碍树；tablist 设 `overflow: clip`），**不要**用 `display:none/hidden`；每个标签镜像成一个 `menuitem`，只显示被隐藏的，激活→选中并聚焦标签（先聚焦标签再关 popover，否则 popover 把焦点还给先前聚焦的标签而再次选中它）；选中标签必须留在 tablist 中：若溢出则对它之前的标签由近及远加 `display:none`（`displaced`）直到它 `fits`（左右边缘都在 tablist 内，RTL 通用），**不要**重排标签（DOM 或 CSS `order`）；被选中或聚焦的溢出标签要保持可见（`.clipped:not([aria-selected="true"], :focus)` 才 hidden）。可选：焦点从最后一个可见标签用 ArrowRight/End 移到 More 按钮，但这是非常规自定义按键。
  - 收缩非活动标签：标签 `flex: 0 1 auto`，选中标签 `min-inline-size: max-content`（也覆盖 `max-inline-size`），设 `min-inline-size`；不要用 `flex-shrink: 0`（无法平滑过渡）；标签文字放独立元素上做 `text-overflow: ellipsis`（`overflow:hidden` 只作用于文字，图标不被裁），完整标签留在 DOM（名称与查找不受影响），悬停时（及手动激活模式下聚焦时）滚动显示全文；有图标则始终保留图标；过渡 `min-inline-size`，tablist 设 `interpolate-size: allow-keywords`，仅 no-preference；过渡 `flex-shrink` 无效（>0 就会缩到最小）。
- **取代的老写法**：手写 roving tabindex/`aria-activedescendant`；用 `display:none` 隐藏面板导致无法查找；标签换行多行。
- **降级/兼容**：focusgroup【实验性·默认不用】（Chromium 150+）——`Object.hasOwn(HTMLElement.prototype,'focusGroup')` 为假时动态 import focusgroup polyfill 并调用 `polyfill()`；标记里仍用 `focusgroup`/`focusgroupstart` 属性（不是 `focusGroup` 属性）；polyfill 不感知后来显隐，隐藏项加 `focusgroup="none"`。`hidden="until-found"`【实验性·默认不用】（Safari 无）——当增强处理，**不要** polyfill（页内查找无法复现）；脚本里设 `panel.hidden = 'until-found'` 无需检测（不支持时等同布尔 hidden，面板仅隐藏不可搜）。`interpolate-size`【实验性·默认不用】无需降级（瞬间调整）。滚动驱动动画【新近可用】；缺失则无淡出：①实色背景用 background-attachment 画阴影（`local` 背景作“盖板”+ `scroll` 背景作“阴影”，放在 `@supports not ((container-type: scroll-state) or (animation-timeline: scroll()))` 内，盖板色必须等于滚动器自身背景色；内容有自己不透明背景时会遮住阴影）；②任意背景用 `IntersectionObserver` 观察首尾子元素（`root: scroller, threshold: 1, rootMargin: '1px'`，容错亚像素）给滚动器切 `.more-start/.more-end` 类，再由类驱动 `--fade-start/--fade-end` 或阴影伪元素；若单个子元素可能比滚动器还大（永远不完全可见），改观察脚本添加的两端哨兵元素（至少 1px 尺寸，零尺寸哨兵永远不相交；用默认阈值并改为判断 `!isIntersecting`；哨兵须是滚动器的合法子元素，如列表里的 `<li aria-hidden="true">`）。
- **坑点**：`hidden=until-found` 的面板带 padding/border 会留空条；溢出菜单里先聚焦标签再关 popover。

### 工具栏（`role="toolbar"` + `focusgroup="toolbar wrap"`）
- **场景信号**：“编辑器格式工具栏”“带分组与分隔线的按钮行”“竖向工具面板”。只用于作用于其它元素（编辑器/预览/画布）的控件；站点导航用 navbar，只有下拉命令用菜单。
- **现代做法**：
  - 容器 `role="toolbar"` + `aria-label`（可选 `aria-controls` 指向它操作的**特定**元素）；相关控件包进 `role="group"`+`aria-label`；组间用 `role="separator" aria-orientation="vertical"`。换行后孤立在行尾的分隔符用 `opacity: 0` 隐藏，**不要** `display:none/visibility:hidden`（会移出无障碍树）。
  - 控件用 `<button type="button">`；图标按钮需 `aria-label`（tooltip 不能代替）；装饰图标 `svg aria-hidden="true"` + `currentColor`，或 CSS `mask` + `background-color: currentColor` + `forced-color-adjust: none`。切换按钮（加粗/斜体）用 `aria-pressed`，切换时**不改标签**；互斥集合（左/中/右）每个都用 `aria-pressed` 且脚本保证恰好一个为 true；一次性动作按钮（复制/撤销/保存）**不要**加 `aria-pressed`。禁用用 `aria-disabled="true"`（保持可聚焦并可被方向键到达），并忽略点击。
  - 动作反馈：切换靠 `aria-pressed`；动作无状态，当结果不可见（复制/保存）时写入工具栏**外**、常驻 DOM 的 `<p role="status">`，失败也要报告；若动作改变了已播报/已聚焦内容则不用。
  - 键盘：`focusgroup="toolbar wrap"` 放在 `role="toolbar"` 容器上，提供单一 Tab 停靠、跨所有分组的方向键移动（首尾循环，RTL 反向）、Home/End、点击后的焦点还原；不要再叠第二套 roving tabindex。
  - 竖向：`aria-orientation="vertical"` + `focusgroup="toolbar wrap block"`（上下键），`flex-direction: column` 不换行；堆叠项之间的分隔符是横向的（`aria-orientation="horizontal"`，默认）；提示放在按钮侧边（`position-area: inline-end`）。
  - 可见状态：按钮 `min-inline-size/min-block-size` ≥24px（`@media (pointer: coarse)` 放大，2.5rem/3rem 仅示例）；`:focus-visible` 带 offset，不可移除；切换态用 `[aria-pressed="true"]` 改背景（若与相邻背景对比 <3:1，在每个支持的配色方案下补轮廓/内阴影到 3:1）；`forced-colors` 用 `ButtonText`/`Highlight`；分隔线与 tooltip 框用边框（透明边框也行）而非仅 `background`（会被替换成页面色）；hover 样式包进 `@media (hover: hover)`，transition 包进 no-preference。
  - 图标按钮提示：基线用 `title`；仅当同时支持 interest invokers 与锚点定位时才升级成 `interestfor` + `popover="hint"`（`"interestForElement" in HTMLButtonElement.prototype && CSS.supports("position-area","block-end")`）：创建 hint、`removeAttribute("title")`（避免第二个原生提示）、挂到 `document.body`（让打开的 hint 节点不在 `role=group/toolbar` 里）。**必须**把提示放在工具栏**不堆叠的那条轴**上：横向工具栏 `position-area: block-end`（回退 `flip-block`），竖向 `inline-end`（`flip-inline`）；沿堆叠轴放会盖住下一个控件，且 hint 在指针停在其上时保持打开，吞掉那个点击。ARIA 补全规则、`interest-delay` 与连续悬停置零的做法同“悬浮预览卡”小节（相同名称→不加；无名→`aria-labelledby`；激活型→`role=tooltip`+`aria-expanded`；其它→`role=tooltip`+`aria-describedby`且绝不 `aria-expanded`；捕获 `toggle` 同步；不移动焦点；不覆盖作者 ARIA）。`[popover="hint"] { inset: auto; position-area: block-end; position-try-fallbacks: flip-block }`。
  - 窄空间的两种方案：溢出菜单（桌面更好）或横向滚动工具栏（手机更好，`overflow-x:auto; scrollbar-width:none; scroll-snap-type: x proximity`，用边缘淡出或露出一半的末项暗示），按 `@media (pointer: coarse)` 或容器宽度选择。次要操作/窄容器加“More actions”溢出菜单；若控件都常用且放得下就不要。触发器是最后一个工具栏项（`aria-label="More actions" aria-haspopup="menu" aria-expanded="false" popovertarget`，常规竖三点 `⋮`），**仅在激活时**打开，方向键经过工具栏时绝不聚焦即预览。菜单容器 `inset:auto; position-area: block-end span-inline-start; position-try-fallbacks: flip-block, flip-inline`，里面嵌套 `<div focusgroup="menu nomemory" aria-label="More actions">`，仅当 `'focusGroup' in HTMLElement.prototype` 为假时补 `role="menu"`、`role="menuitem"`、`tabindex="-1"` 与上/下/Home/End；`toggle` 里同步 `aria-expanded` 并聚焦首项；Tab 关闭 popover 不陷阱；`role="menuitemcheckbox"` 上 Space 切换 `aria-checked` 不关闭；嵌套子菜单/单选组参见 `references/web/ui-components-menus.md`“弹出菜单”。每次菜单激活都要在工具栏 live region 播报结果（如 “Strikethrough on”）；若关闭菜单会把焦点还给触发器，延迟约 500ms 再写入，免得被焦点切换播报抢掉。需要动态把溢出项移进菜单就自己实现。
- **取代的老写法**：每个按钮各自 tabindex；分组用 div 无角色；用 `disabled` 让控件脱离方向键序列。
- **降级/兼容**：focusgroup【实验性·默认不用】——保留标记属性，仅当 `'focusGroup' in HTMLElement.prototype` 为假时装 roving tabindex 兜底：首项 `tabindex=0` 其余 -1；`focusin` 时把 0 移到获焦项（保证点击后回到工具栏能恢复位置）；横向 ArrowRight/Left 跨所有分组移动并首尾循环、RTL 反向、不处理上下；竖向 ArrowDown/Up 移动、左右无效；Home/End 首末；仅对已处理的按键 `preventDefault()`（保证 Tab 正常）；**在事件发生时**读取方向与 `aria-orientation`（尊重运行时变化），且只有横向工具栏随 RTL 翻转，上下键不翻转。Interest invokers【实验性·默认不用】——不加载 polyfill，缺失（或缺锚点定位）就跳过升级脚本，按钮保留 `title` 提示。`popover="hint"`【实验性·默认不用】——popover polyfill 不添加它；有 `popover` 无 `hint` 的环境下两个 tooltip 可能同时开着（如聚焦一个、悬停另一个），视为可接受的降级（升级只在支持 interest invokers 的浏览器运行）。popover【新近可用】；Clipboard【广泛可用】，不可用时 `navigator.clipboard` 为 undefined、调用抛错、`catch` 分支报告失败。锚点定位缺失：tooltip 不需降级（升级被跳过），溢出菜单在 `@supports not (position-area: block-end)` 里设 `#more-menu { position: fixed; inset: auto; margin: 0 }`，并在 `toggle`（`newState === "open"` 且 `!CSS.supports("position-area","block-end")`）里按触发器 `getBoundingClientRect()` 放在下方、放不下翻到上方，`left` 与触发器右对齐并夹在视口内。
- **坑点**：分隔符和 tooltip 框只用背景会被强制颜色模式替换；沿堆叠轴放 tooltip 会吞点击。
## 最小示例（基线标签页：无实验性特性）

```html
<div role="tablist" aria-label="示例">
  <button role="tab" id="t1" aria-selected="true" aria-controls="p1" type="button">概览</button>
  <button role="tab" id="t2" aria-selected="false" aria-controls="p2" type="button" tabindex="-1">详情</button>
</div>
<div role="tabpanel" id="p1" aria-labelledby="t1">概览内容</div>
<div role="tabpanel" id="p2" aria-labelledby="t2" hidden>详情内容</div>
<script>
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  tabs.forEach((t, i) => t.addEventListener("click", () => {
    tabs.forEach((x, j) => {
      x.setAttribute("aria-selected", String(i === j));
      x.tabIndex = i === j ? 0 : -1;
      document.getElementById(x.getAttribute("aria-controls")).hidden = i !== j;
    });
  }));
</script>
```

这是 focusgroup 不可用时的 roving tabindex 基线；支持 focusgroup 的环境按正文改用 `focusgroup="tablist"` 并删除手写键盘逻辑。选中样式只驱动下划线，不改标签尺寸。
