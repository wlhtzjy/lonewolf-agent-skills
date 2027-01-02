# UI 组件现代做法·栈式下钻与滚动联动高亮

覆盖：滚动联动高亮 · 栈式下钻

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 滚动联动高亮（`scroll-target-group` / `:target-current`）
- **场景信号**：“目录随滚动高亮当前章节”“单页站点导航高亮”。
- **现代做法**：
  - 导航用同页片段链接（`<a href="#id">`），每个章节有唯一 `id` 并带 `tabindex="-1"`（跳转后可获焦，键盘用户可继续滚动）。
  - 导航容器设 `scroll-target-group: auto`（必须是放导航链接的专用容器），用 `nav a:target-current` 写激活样式；不要只靠颜色，加字重/下划线/圆点。
  - 语义必须镜像：`:target-current` 不暴露给读屏，用脚本在 `scrollend` 后给当前链接设 `aria-current="true"`，其余 `"false"`，初始也同步一次（`<script type="module">` 或 `DOMContentLoaded`）。
  - 章节要足够高，同屏一两个时识别最准。可滚动容器若不是 `body`，要 `tabindex="0"`、有名称与合适角色（如 `role="region"`，`main` 等已有隐式角色的除外）。
- **取代的老写法**：`IntersectionObserver` 手写高亮（现在仅作降级）。
- **降级/兼容**：`scroll-target-group`【实验性·默认不用】（仅 Chromium）。检测 `CSS.supports('scroll-target-group: auto')`，为假时用 `IntersectionObserver`（`rootMargin: '-50% 0px -50% 0px', threshold: 0`）观察各章节，给对应链接切换 `.target-current` 类并设 `aria-current`；样式必须写成 `nav a:is(:target-current, .target-current)`——**不要**逗号并列，否则不认识的伪类会让整条规则在旧浏览器失效。
- **坑点**：`aria-current` 必须镜像视觉状态，仅 CSS 高亮对读屏用户不可见。

### 栈式下钻（横向 scroll-snap + `scrollsnapchange` + History）
- **场景信号**：“类似手机 App 的层级页面：点进详情，右滑返回”“邮件/设置/文件夹逐层推入的视图”。
- **现代做法**：
  - 结构：`.Stack`（横向网格 `grid-auto-flow: column; grid-auto-columns: 100%; grid-template-rows: 100%; overflow-x: auto; scroll-snap-type: x mandatory; overscroll-behavior-x: none; height: 100dvh`）> 每层 `.Stack-view`（snap 目标，`scroll-snap-align: start; scroll-snap-stop: always`）> `.Stack-viewContent`（内容与视差变换的承载层，`overflow-y: auto`、`background-color: Canvas; color: CanvasText`）。**必须**有内层元素：直接对 snap 目标做 transform 会反馈进 snap 几何，造成中途跳动。静态 HTML 只放空 `.Stack`，视图由 JS 构建追加。`scroll-behavior: smooth` 仅在 no-preference 内，JS 里一律 `behavior: 'auto'`。
  - 视差/变暗/阴影（可选）：整块包进 `@supports (animation-timeline: view())`（否则不支持的浏览器会把 `to` 状态静态应用）；`.Stack-viewContent { animation: parallax linear both; animation-timeline: view(inline); animation-range: exit 0% exit 100% }`，非首层再叠 `shadow-fade`（range `entry 0% exit 100%`）；keyframes 的 `translateX(75%)` 与 `brightness(.8)` 只是示例。
  - 状态：`stack`、`rootView`（可为 null，深链进入时延迟创建）、`returnFocus`（WeakMap：视图→被点链接）、`entriesByDepth`（Map：深度→`{urlPath, view}`，History API 无法读取非当前条目的 state，所以必须自己维护）、`currentDepth`。应用自定义：`resolveUrl(path)`（仅下钻路由，根路径返回 null）、`createRootView()`（无返回按钮；`.Stack-viewContent` 带 `tabindex="-1"`）、`createDrillDownView(data)`（必须有返回按钮；标题用 `textContent` 设置防注入）。
  - 下钻：`history.pushState({depth}, '', url)`（先于建视图）→ 截断 `entriesByDepth` 中 ≥ 新深度的条目 → 追加视图 → `stack.scrollBy({left: stack.clientWidth, behavior:'auto'})`。点击拦截：`closest('.back')`→`goBack()`；链接点击保留 meta/ctrl/shift 与中键（`e.button !== 0`）；`resolveUrl` 为 null 时放行浏览器导航；记录 `returnFocus.set(parentView, link)`。
  - 返回：必须处理“深链直接进入”——此时 `currentDepth === 0` 且根视图不是当前视图，`history.back()` 会把用户带出应用，所以要 `synthesizeRootEntry()`：`pushState({depth: currentDepth+1}, '', '/')`，若根视图不存在就创建并 `stack.prepend`、同时 `stack.scrollLeft += clientWidth` 以免视觉跳动，再 `updateFromHistoryState`。
  - `popstate` → `updateFromHistoryState(state, behaviorOverride)`（这是**唯一**因历史变化而滚动的路径）：确保目标深度有条目（URL 变了就清缓存视图）；从 0 到目标深度**重建**已被剪掉的视图；已对齐（`fromIdx === toIdx`）则直接返回（滑动返回后同步历史时走到这里，不再滚动）；滚动行为：多步跳转与空间向右（前进）用 `'instant'`（多步会逐个吸附点触发 `scrollsnapchange` 白白做 N 轮；iOS Safari 常把边缘滑动误当浏览器“前进”，瞬切比误导性的下钻动画好），单步向左用 `'auto'`。“前进”指空间方向而非深度方向（`synthesizeRootEntry` 压入新深度却向左滚，应算返回，走平滑）。
  - `scrollsnapchange`（用 `event.snapTargetInline`）作为“活动视图变化”的**唯一**真相，所有路径（滑动/点击/编程滚动/popstate）汇聚到 `onActiveViewChanged(currentView)`：①记录 `focusWasInStack`（在改 inert/删节点之前）；②按 DOM 顺序遍历：当前视图之后的视图删除并把对应 `entriesByDepth[...].view = null`（路径保留以便重建），其余 `toggleAttribute('inert', view !== currentView)`（**必须**，否则 Tab 与读屏会进入视差背后看不见的内容）；③若当前视图深度≠`currentDepth`（是滑动而非点击到达）→`history.go(depth - currentDepth)` 同步历史；④`document.title` 设为“视图标题 | 应用名”（根用应用名），因为每次下钻都是一条历史记录；⑤返回按钮 `aria-label` 命名为“Back to 上一视图标题”（焦点落在它上面，仅“Back”没有信息）；⑥焦点：有记录的链接就还给它；否则非根视图聚焦返回按钮；否则根视图在 `focusWasInStack` 且焦点不在其内时聚焦 `.Stack-viewContent`（避免焦点落到 `body`）；**所有** `.focus()` 都要 `{preventScroll: true}`（否则与 snap 容器打架、停在两屏之间）。
  - 初始化（含深链）：按 URL 只创建一个初始视图（深链则下钻视图，否则根视图）；`entriesByDepth.set(0, …)`；`history.replaceState({depth:0}, '')`；`updateFromHistoryState(history.state, 'instant')`。
  - 其它原则：下钻触发器用真实 `<a href>`；每层都放显式返回按钮（滑动手势不可发现、也不是人人可用）；**不要**在 `popstate` 里 `pushState`；有滚动驱动动画时**不要**用 JS `scroll` 监听做视差（主线程掉帧）；对被移除的视图不要再修改，以 `entriesByDepth` 为准。
- **取代的老写法**：JS 指针拖拽 + `transform` 做滑动返回；hash 路由而不同步 History；`display:none` 切换视图。
- **降级/兼容**：scroll snap、IntersectionObserver、`inert` 均【广泛可用】。`scrollsnapchange`【实验性·默认不用】（仅 Chromium）→`if (!('onscrollsnapchange' in HTMLElement.prototype))`（在 `HTMLElement.prototype` 上检测）用 `IntersectionObserver`（`root: stack, threshold: 1`）观察各 `.Stack-view`，只处理 `intersectionRatio === 1` 的“进入”，并调同一个 `onActiveViewChanged`；用 `MutationObserver` 自动观察/取消观察新增删除的视图，使主逻辑不含降级代码。滚动驱动动画【新近可用】是增强：不支持时视图只是在吸附点间切换；需要视差则 `CSS.supports('animation-timeline: view()')` 为假时监听 `scroll`，按 `progress = clamp(-(offsetLeft - scrollLeft)/clientWidth, 0, 1)` 写内层 `translateX(progress*75%)` 与 `brightness(1 - progress*0.2)`。
- **坑点**：不要让 transform 作用在 snap 目标上；被剪掉的视图靠缓存路径重建，别持有已移除节点的引用。
## 最小示例（栈式下钻：设置 → 子页）

```html
<section id="root">
  <h2>设置</h2>
  <button type="button" data-go="account">账户</button>
</section>
<section id="account" hidden>
  <button type="button" data-back>← 返回</button>
  <h2>账户</h2>
  <p>子页内容</p>
</section>
<script>
  const stack = ["root"];
  const show = (id) => {
    for (const s of document.querySelectorAll("section")) s.hidden = s.id !== id;
  };
  document.addEventListener("click", (e) => {
    const go = e.target.closest("[data-go]");
    const back = e.target.closest("[data-back]");
    if (go) { stack.push(go.dataset.go); show(go.dataset.go); }
    if (back && stack.length > 1) { stack.pop(); show(stack.at(-1)); }
  });
</script>
```

返回键只弹栈不重建；进入子页时把焦点移到子页标题，返回时还原到触发按钮。
