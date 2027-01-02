# UI 原子组件参考·位置感知提示框、视口感知下拉与响应式表格

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：位置感知提示框 · 响应式表格 · 视口感知下拉面板

---

### 位置感知提示框（`container-type: anchored` / `@container anchored()`）
- **场景信号**：“提示框翻转到下方后箭头要跟着换方向”“tooltip 箭头位置随回退位置变化”。
- **现代做法**：
  - 用 Popover：`<button popovertarget="tip" aria-describedby="tip">` + `<div id="tip" popover role="tooltip">`，`popovertarget` 自带隐式锚点，无需 `anchor-name`。
  - 仅在 `@supports (anchor-name: --a)` 内重置 `[popover] { inset:auto; margin:unset }`。
  - 定位元素：`position: fixed; position-area: block-start; position-try-fallbacks: flip-block; container-type: anchored`。
  - 容器查询只能样式化**后代**，所以内部再包一层 `.tooltip-content`，箭头画在它的 `::before`；用 `@container anchored(fallback: flip-block)` 切换箭头方向与外观（边距、圆角等也改内层）。
  - 优先逻辑关键字 `flip-block`/`flip-inline`。长文本时给内层 `max-block-size: calc(50dvb - 触发器高度); overflow-block: auto`。
- **取代的老写法**：JS 测量位置后手动加 `.above/.below` 类；Popper 式碰撞计算。
- **最小示例**：
```css
#tip { position: fixed; position-area: block-start;
  position-try-fallbacks: flip-block; container-type: anchored; }
.tip-content::before { content: "▼" / ""; position: absolute; inset-block-end: 0; }
@container anchored(fallback: flip-block) {
  .tip-content::before { content: "▲" / ""; inset-block: 0 auto; }
}
```
- **降级/兼容**：锚定容器查询【实验性·默认不用】（仅 Chrome/Edge 143+），箭头作为渐进增强，用 `@supports (container-type: anchored)` 包住箭头内容，不支持时不显示箭头。Popover【新近可用】：无原生支持时仅在 `!Object.hasOwn(HTMLElement.prototype, "popover")` 时动态加载 popover polyfill；polyfill 下用 `setAttribute` 而非 `popover` IDL 属性；样式写 `[popover]:is(:popover-open, .\:popover-open)`（否则旧浏览器丢弃整条规则）；未加载前用 `@supports not selector(:popover-open)` 先隐藏。没有 Popover 的浏览器也没有锚点定位，提示框会居中显示。
- **坑点**：无障碍——提示框可能遮住获得焦点的控件（WCAG 2.4.11 焦点不被遮挡）；`popover=auto` 不会因键盘导航自动关闭，要调整位置或主动关闭；箭头仅装饰，用伪元素不增 DOM。

---

### 响应式表格（sticky + 容器查询堆叠）
- **场景信号**：“大表格在手机上看不清”“表头/首列固定”“窄屏变卡片式”。
- **现代做法**：
  - 语义结构 `<table>/<caption>/<thead>/<tbody>/<th>`；外层 `.table-wrapper` 设 `overflow:auto; container-type: inline-size; max-block-size: min(500px, 80vh)`，并加 `tabindex="0"`、`role="region"`、`aria-labelledby`（指向 caption）或 `aria-label`，保证键盘可滚动。
  - `border-collapse: separate; border-spacing: 0`；`thead` 与 `tbody th` 分别 `position: sticky`（`inset-block-start:0` / `inset-inline-start:0`），表头 `z-index:1`；行头需实色背景遮住滚动内容。
  - 窄时用 `@container (width < 600px)`（不是 `@media`，按表格自身宽度）：元素设 `display:block`，`thead { display:none }`（同时对读屏隐藏），行变卡片，行头在卡片内吸顶（`z-index:2`）；用 `td:nth-child(n)::before { content: var(--label-n) ": " }` 注入列标签，标签变量常由 JS 从表头生成。
  - 长单元格文本保持单行并省略（见单行文本溢出）。
- **取代的老写法**：`@media` 视口断点；用 div 模拟表格；隐藏列。
- **降级/兼容**：容器查询【广泛可用】，sticky【广泛可用】，无需降级。
- **坑点**：每一列都要映射标签，漏映射则该列无标签；注入内容若是纯文本不要再加替代文本，否则读屏重复播报；仅非文本内容才用 `/` 后的替代名称。

---

### 视口感知下拉面板（`position-area` + `position-try-fallbacks` + Popover）
- **场景信号**：“按钮下方弹出操作面板，靠近边缘自动翻转”“不想用 Popper/Floating UI”“下拉菜单被屏幕边缘截断”。
- **现代做法**：
  - `<button popovertarget="panel">` + `<div id="panel" popover="auto">`，隐式锚定无需 `anchor-name`。本模式是“弹层里的按钮组”：除非完整实现方向键导航，否则不要用 `role="menu"/"menuitem"`，也不要给触发器加 `aria-haspopup`；要真菜单/combobox 等需自行叠加对应语义与键盘约定。
  - 定位：`position-area: block-end span-inline-end; inset: auto;`，只用逻辑关键字，**不要混用物理与逻辑关键字**。
  - 边缘韧性：`position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline`。
- **取代的老写法**：Popper.js/Floating UI 的 JS 碰撞计算；手写 top/left 偏移。
- **最小示例**：
```css
.panel { position-area: block-end span-inline-end; inset: auto;
  position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline; }
```
- **降级/兼容**：Popover【新近可用】，锚点定位【实验性·默认不用】（无 Firefox，Chrome/Edge 157、Safari 27）。
  - Popover：仅在 `!Object.hasOwn(HTMLElement.prototype,"popover")` 时动态加载 popover polyfill；polyfill 下改用 `setAttribute`，样式用 `[popover]:is(:popover-open, .\:popover-open)`，并用 `@supports not selector(:popover-open)` 预隐藏。
  - 锚点定位方案一（polyfill，仅在 `!CSS.supports("anchor-name: --a")` 时动态加载）：必须显式唯一 `anchor-name` + `position-anchor`（polyfill 不支持隐式锚点，如 `popovertarget`、`commandfor`、`interestfor`）；需要回退时不能用 `position-area`，改为 `inset:auto; top: anchor(bottom); left: anchor(left); margin:0`；**不要**把这些规则包进 `@supports`（不支持的浏览器会在 polyfill 处理前丢弃该块）。
  - 方案二（无 polyfill）：把 `inset:auto; margin:0; position-area…` 整体放进 `@supports (position-area: block-end)`，否则不支持的浏览器里面板会因 `inset:auto` 被丢到 (0,0)；可再配 `@supports not (...)` 的固定底部条等替代布局，或保持默认居中。
- **坑点**：无条件写 `inset:auto`/`margin:0` 会破坏弹层的默认居中；需要随回退位置改箭头样式时转而使用位置感知提示框的方案。
