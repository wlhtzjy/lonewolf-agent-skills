# 界面交互行为速查（一）·进出场、顶层、错峰动画与高亮/遮罩效果

覆盖：锚点标签下划线 · 元素进出场动画 · 顶层元素进出场动画 · 兄弟元素错峰动画 · 文本范围高亮 · 指针揭示遮罩

---

### 锚点标签下划线（`anchor-name` / `position-anchor` / `anchor()`）
- **场景信号**：「选中标签下面的线要平滑滑到新标签」「竖向标签栏的圆点指示器要动画」。仅限不换页的切换。
- **现代做法**：
  - 当前项 `li.active` 设 `anchor-name: --active`。
  - 指示器用容器（`ul`）的 `::before`，不额外加 DOM：`position: absolute; position-anchor: --active`。
  - 定位用逻辑 inset + `anchor(self-start)` / `anchor(self-end)`（取指示器自身书写模式，RTL 嵌套在 LTR 页面时仍对），块向用 `calc(anchor(self-end) + .1lh)` 留缝。
  - 线用 `border-block-end` 画；过渡写 `transition: inset .2s`，且必须包在 `@media (prefers-reduced-motion: no-preference)` 内。
  - 同步写 `aria-current="page"` 或 `aria-selected`，视觉指示器不能代替语义。
- **取代的老写法**：JS 测量 offsetLeft/width 再改 left/width；额外的装饰 `<span>`。
- **最小示例**：
```css
li.active { anchor-name: --active; }
ul::before { content:''; position:absolute; position-anchor:--active;
  inset-block-start: calc(anchor(self-end) + .1lh);
  inset-inline: anchor(self-start) anchor(self-end);
  border-block-end: .25lh solid red;
  @media (prefers-reduced-motion: no-preference) { transition: inset .2s; } }
```
- **降级/兼容**：锚点定位【新近可用】；锚点值过渡仅 Chromium/Safari，Firefox 不过渡（会直接跳到新位置，可接受）。无锚点支持时：`@supports not (position-anchor: --active)` 内 `ul::before{content:none}`，并给 `li.active` 画静态 `border-block-end`。
- **坑点**：不要用 `position-area`（不可过渡）；不要用 background 或 `box-shadow` 画线（强制颜色模式会移除，指示器消失），必须用 border。

### 元素进出场动画（`@starting-style` / `transition-behavior: allow-discrete`）
- **场景信号**：「元素显示/隐藏要淡入淡出」「`hidden` 切换要有动画」「删除节点前先播退出动画」。
- **现代做法**：
  - 基础类写可见态；`@starting-style` 写入场起点；`transition` 列表里加入 `display`，另起一行 `transition-behavior: allow-discrete`；退出态写在 `[hidden]`（`display:none` + 目标值）。
  - 动态插入：靠 `@starting-style` 自动入场。移除：先 `el.hidden = true`，再 `await Promise.race([Promise.allSettled(el.getAnimations().map(a=>a.finished)), 2 秒超时])`，最后 `el.remove()`。
  - 顶层元素（dialog/popover）还要把 `overlay` 加进过渡列表。
  - `prefers-reduced-motion: reduce` 下去掉位移、缩短时长为纯淡入。
- **取代的老写法**：`setTimeout` 等动画结束再设 `display:none`；`requestAnimationFrame` 双帧技巧；动画库仅为淡入。
- **最小示例**：
```css
.card { opacity:1; transition: display, opacity .4s ease-out; transition-behavior: allow-discrete; }
@starting-style { .card { opacity:0; } }
.card[hidden] { display:none; opacity:0; }
```
- **降级/兼容**：`@starting-style`、`transition-behavior` 【新近可用】；但离散 `display` 过渡 Firefox 实际不生效，且 `CSS.supports('transition-behavior','allow-discrete')` 在 Firefox 仍返回 true，不能靠它检测。检测法：建临时 div，`style.cssText='transition: display 1s allow-discrete !important; display:block'`，插入 body、读一次 computed 样式、改 `display:none`，若 computed display 仍为 `block` 则支持（用简写是故意的，`!important` 防全局 reduced-motion 重置）。不支持时：把视觉退出态拆到 `[data-closing]`（`:where([hidden],[data-closing])` 写 opacity/translate），先加 `data-closing`，等动画结束再设 `hidden`；若期间被重新显示则 `showElement` 清掉 `data-closing`，结束回调里要检查标记还在才真正隐藏。
- **坑点**：不要把 `allow-discrete` 写进 `transition` 简写（旧浏览器会整条丢弃）；缺 `allow-discrete` 则退出瞬间消失；`@starting-style` 只定义入场起点，不能用来做退出；循环动画不会 finish，必须有超时兜底。

### 顶层元素进出场动画（`overlay` / `::backdrop`）
- **场景信号**：「dialog/popover 打开关闭要缩放淡入」「遮罩背景要渐变」。
- **现代做法**：
  - 过渡属性列表含 `opacity, transform, display, overlay`，另写 `transition-behavior: allow-discrete`。
  - 打开态选择器 `dialog[open], [popover]:popover-open` 内嵌 `@starting-style`（须在打开态之后/之内）；基础态为关闭态。
  - `::backdrop` 单独写 `background-color` + `display, overlay` 过渡，打开态也配 `@starting-style`。
  - `scale` 之类位移仅放在 `prefers-reduced-motion: no-preference`；`reduce` 下只缩短时长为淡入。
- **取代的老写法**：JS 加 `.is-opening/.is-closing` 类并计时；退出时手动延迟 `close()`。
- **最小示例**：
```css
dialog[open] { opacity:1; @starting-style { opacity:0; } }
dialog { opacity:0; transition: opacity .3s ease-out, display .3s, overlay .3s; transition-behavior: allow-discrete; }
dialog::backdrop { background:#0000; transition: background-color .3s, display .3s, overlay .3s; transition-behavior: allow-discrete; }
dialog[open]::backdrop { background:#0008; @starting-style { background:#0000; } }
```
- **降级/兼容**：入场纯 CSS 在支持 `@starting-style` 的浏览器都可用。退场需 `overlay`（【实验性·默认不用】仅 Chromium）+ 离散 display（Firefox 不行），任一不满足走兜底：打开态选择器改为 `:is(dialog[open],[popover]:popover-open):where(:not([data-closing]))`（内嵌 `&::backdrop` 与 `@starting-style`），关闭时先设 `data-closing`、等 `getAnimations({subtree:true})` 全部 settled（含 2 秒超时）、确认标记仍在后再 `close()` / `hidePopover()`；懒检测 `CSS.supports('overlay','auto') && canTransitionDisplay()`（不能在 head 里顶层求值，需要 body）；把 dialog 的 `cancel` 事件 `preventDefault` 后走同一关闭函数，Esc 才有动画。popover 的轻触关闭和 `popovertarget` 切换无法拦截（`beforetoggle` 仅打开时可取消），这些退出会是瞬时的，需动画就提供显式关闭按钮。popover 本身【新近可用】，旧浏览器按需加载 popover polyfill：先检测 `Object.hasOwn(HTMLElement.prototype,'popover')`，缺失才动态引入；用 polyfill 时不要在其加载前用 `popover` IDL 属性（改用 `setAttribute`），选择器写 `[popover]:is(:popover-open, .\:popover-open)`，并用 `@supports not selector(:popover-open)` 在加载前隐藏未打开项。
- **坑点**：遗漏 `overlay` 会在退场中途被剪裁出顶层；Firefox/Safari 的退场必须走兜底。

### 兄弟元素错峰动画（`sibling-index()`）
- **场景信号**：「列表项依次淡入」「菜单项逐个出现」「stagger 延迟」。
- **现代做法**：`animation: fade-in .4s both; animation-delay: calc(sibling-index() * var(--stagger-time))`（索引从 1 起）；`both` 让延迟期间保持首帧。`reduce` 下 `animation: none`。
- **取代的老写法**：手写一串 `:nth-child(n){animation-delay}`；JS 逐个设 `style.animationDelay`。
- **最小示例**：
```css
.item { --stagger-time:.1s; animation: fade-in .4s both; animation-delay: calc(sibling-index() * var(--stagger-time)); }
@media (prefers-reduced-motion: reduce) { .item { animation: none; } }
```
- **降级/兼容**：【新近可用】。检测用字面时间值：`@supports (animation-delay: calc(sibling-index() * 0.1s))`、JS `CSS.supports('animation-delay: calc(sibling-index() * 0.1s)')`，**不要**在检测里放 `var()`（自定义属性引用恒解析成功，检测永远为真）。动态列表兜底：不支持时 JS 给每个子元素设 `--sibling-index`（从 1 起），基础规则 `animation-delay: calc(var(--sibling-index) * var(--stagger-time))`，`sibling-index()` 版本必须包在 `@supports (...)` 内（否则含 `var()` 的声明在旧浏览器解析期被接受、在计算期失效，延迟被重置为 0s，把兜底也覆盖掉）。静态小列表不想加 JS：把旧的 `:nth-child()` 延迟规则放进 `@supports not (...)`，防止其更高优先级压过 `sibling-index()`。
- **坑点**：上述 `var()` 解析陷阱；`:nth-child` 特异性更高会覆盖新写法。

### 文本范围高亮（CSS Custom Highlight API：`CSS.highlights` / `::highlight()`）
- **场景信号**：「搜索结果高亮」「语法着色」「协同光标」「拼写错误标记」，且不想改 DOM 结构。
- **现代做法**：
  - 用 `TreeWalker(root, NodeFilter.SHOW_TEXT)` 收集文本节点（缓存，内容变化才重建）；`new Range()` 的起止点必须设在**文本节点**上，不能是元素。
  - `new Highlight(...ranges)`；每次注册前先 `CSS.highlights.clear()`（或删除旧名）避免残留；`CSS.highlights.set('search-results', h)`。
  - 重叠时用 `highlight.priority`（数值大的画在上面）。
  - 样式 `::highlight(search-results) { background-color; color }`。
- **取代的老写法**：把匹配文本用 `innerHTML` 替换成 `<mark>`/`<span>`（破坏事件监听与结构、有注入风险）。
- **最小示例**：
```js
const r = new Range(); r.setStart(textNode, s); r.setEnd(textNode, e);
CSS.highlights.clear(); CSS.highlights.set('hit', new Highlight(r));
```
- **降级/兼容**：【新近可用】。检测 `CSS.highlights`；不支持且高亮关键时，遍历文本节点把匹配片段用 `textContent` 赋值（防注入）包进 `<mark>` 并用 `replaceWith(fragment)` 替换；注意这会改 DOM，要保护监听器与结构。
- **坑点**：`::highlight()` 只支持 `color`、`background-color`、`text-decoration` 及其子属性、`text-shadow`、`-webkit-text-stroke-color`、`-webkit-text-fill-color`、`-webkit-text-stroke-width`，其余（`background-image`、`font-size`、`padding`）被忽略；自定义高亮不进无障碍树，语义上重要的文字（用户选段、表示标题/ARIA 属性的教程内容）要用 `<mark>`；文字对高亮底色对比度 ≥4.5:1（大字 ≥3:1），高亮底色对邻近色 ≥3:1（否则再配下划线或 `text-shadow`）；不能只靠颜色表意，错误类配波浪下划线、文字标签或图标。

### 指针揭示遮罩（`@property` + `mask-image: radial-gradient`）
- **场景信号**：「鼠标跟随的聚光灯/手电筒揭示效果」「悬停时圆形遮罩平滑展开」。
- **现代做法**：
  - 用 `@property` 注册渐变停靠点（`--inner-size`、`--outer-size`，`syntax: "<length-percentage>"`、`inherits: true`、初值 `0px`），只对这两个尺寸属性设 `transition`；位置变量 `--mouse-x/--mouse-y` 无需注册、不过渡，才能紧跟指针。
  - 揭示层：`mask-image: radial-gradient(circle at var(--mouse-x) var(--mouse-y), black var(--inner-size,0%), transparent var(--outer-size,0%))`、`mask-repeat: no-repeat`、`pointer-events: none`；容器 `:hover` 里设尺寸变量（会继承到揭示层）。
  - JS：缓存容器 rect，用 `ResizeObserver` 更新；`pointermove` 里把位置换算成百分比写进容器样式。
  - `reduce` 下 `transition: none !important`。
- **取代的老写法**：多层 canvas 手绘；每帧改 `clip-path`；多个叠加元素跟随。
- **最小示例**：
```css
@property --inner-size { syntax:"<length-percentage>"; inherits:true; initial-value:0px; }
.reveal { mask-image: radial-gradient(circle at var(--mouse-x) var(--mouse-y), #000 var(--inner-size,0%), transparent var(--outer-size,0%)); pointer-events:none; }
```
- **降级/兼容**：注册属性【新近可用】，遮罩【广泛可用】。不支持 `@property` 时遮罩仍显示但开关是跳变而非过渡，`var()` 必须带兜底值。完全不支持遮罩时加 `-webkit-mask-image`，并保证基础 UI 不依赖该效果仍完整可读。
- **坑点**：无障碍硬性要求——底层内容默认就必须完全可见、可读、可键盘到达，聚光灯仅为指针用户的视觉增强，绝不可用它遮挡或限制重要内容；200% 缩放不丢功能，1280×1024 起始视口 400% 缩放无需二维滚动；闪烁每秒不超过三次。
