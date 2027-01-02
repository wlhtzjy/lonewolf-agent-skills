# UI 原子组件参考·滚动驱动的原子效果

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：轮播滑块滚动特效 · 下拉显露 / 隐藏搜索栏 · 滚动位置感知浮动元素 · 滚动进度条 · 可滚动性暗示：阴影与渐隐 · 滚动收缩页头 · 吸顶状态感知页头

---

### 轮播滑块滚动特效（`animation-timeline: view()`）
- **场景信号**：“轮播里居中的卡片放大、两侧缩小/淡出”“滑动时每张幻灯片随位置连续变化”“不想写滚动监听”。
- **现代做法**：
  - 横向容器 `overflow-x: scroll`；若幻灯片内没有可聚焦元素，给容器加 `tabindex="0"` 和可访问名称（`<div>` 还需 `role="region"`，`<ul>` 自带 list 角色）。
  - 可选 `scroll-snap-type: x mandatory` + 子项 `scroll-snap-align: center`。
  - 写一个 0%/50%/100% 三段 `@keyframes`（50% 即居中态），只动 `scale`/`transform`/`opacity`。
  - 子项上 `animation: x auto linear both;` 然后**在其后**写 `animation-timeline: view(inline)`（默认轴是 block，横向必须显式 inline）。
  - 动画元素与被追踪元素相同用匿名 `view()`；多元素共用或跨 DOM 才用命名 `view-timeline: --name inline`，必要时在共同祖先加 `timeline-scope`。
  - 整体包在 `@media (prefers-reduced-motion: no-preference)` 与 `@supports` 内。
- **取代的老写法**：scroll 事件里逐帧读 `getBoundingClientRect` 改样式；滚动时间线 polyfill 包。
- **最小示例**：
```css
@keyframes pop { 0%,100% { scale: .5 } 50% { scale: 1 } }
@media (prefers-reduced-motion: no-preference) {
  @supports ((animation-timeline: view()) and (animation-range: entry)) {
    .scroller > * { animation: pop auto linear both; animation-timeline: view(inline); }
  }
}
```
- **降级/兼容**：【新近可用】（Chrome/Edge 115、Safari 26、Firefox 159）。检测必须同时含 `animation-range: entry`，以排除仅部分支持的浏览器。纯装饰效果就不提供降级；需要时用 JS：`Element.animate()` 为每项建暂停动画（`duration: 1, fill: 'both'`），scroll 事件里按“项中心相对容器宽度的比例”写 `currentTime`；脚本自己用 `matchMedia('(prefers-reduced-motion: no-preference)')` 判断，因为 CSS 媒体查询管不到它。原生可用时永远走原生。
- **坑点**：`animation` 简写会重置 timeline，必须把 `animation-timeline`/`animation-range` 写在其后；不要动 width/height；不是所有效果都能用 JS 复刻。

---

### 下拉显露 / 隐藏搜索栏（`scroll-initial-target`）
- **场景信号**：“搜索栏默认藏在顶部，下拉才出现”“进入页面时滚动到主内容、顶部控件在视野之外”。
- **现代做法**：
  - 滚动容器（可以是根元素）内，第一个子元素放要隐藏的控件，紧随其后是主内容。
  - 主内容设 `scroll-initial-target: nearest`；容器 `scroll-snap-type: y mandatory`，隐藏控件和主内容都设 `scroll-snap-align: start`，保证隐藏控件要么完全可见要么完全隐藏。
  - 必须为同一动作提供可见按钮/菜单项（单击或 Enter 即可），按钮至少 24×24 CSS px，并以其操作对象命名（WCAG 2.5.1、2.5.8）。
- **取代的老写法**：DOMContentLoaded 里 `scrollIntoView()`；用 URL 片段 `#id` 定位。
- **最小示例**：
```css
.scroll-container { height: 100vh; overflow-y: auto; scroll-snap-type: y mandatory; }
.search-bar { height: 60px; scroll-snap-align: start; }
.main-content { scroll-snap-align: start; scroll-initial-target: nearest; }
```
- **降级/兼容**：【实验性·默认不用】（仅 Chrome/Edge 133+）。降级：`if (!CSS.supports("scroll-initial-target","nearest"))` 时 `main.scrollIntoView({behavior:'instant', block:'start'})`。
- **坑点**：只移动视觉视口，不移动键盘焦点，需要时自己 `focus()`；瞬时定位、无动画；同容器多个目标时取 DOM 顺序第一个；URL 片段与容器级 `scroll-start` 优先级高于它。

---

### 滚动位置感知浮动元素（`container-type: scroll-state`）
- **场景信号**：“回到顶部按钮滚动后才出现”“不用 scroll 监听/观察器”。
- **现代做法**：
  - 滚动容器设 `container-type: scroll-state`；按钮放容器内，默认 `visibility:hidden; opacity:0; translate:0 20px`，`position: sticky; bottom: 20px`，transition 含 `visibility`。
  - `@container scroll-state(scrollable: top)`（能向上滚=已下滚）内显示按钮。
  - 内容底部留足 padding，避免末尾内容被按钮永久遮住。
  - 焦点管理：按钮聚焦时若用 Page Up/Home 滚回顶部，按钮被隐藏导致焦点回到 body；监听 `focusout`，焦点没转移到其他元素时把焦点移到滚动区域。
- **取代的老写法**：scroll 监听 + 切换 class。
- **最小示例**：
```css
.scroller { overflow-y: auto; container-type: scroll-state; }
.back-to-top { visibility: hidden; opacity: 0; transition: visibility .3s, opacity .3s; }
@container scroll-state(scrollable: top) { .back-to-top { visibility: visible; opacity: 1; } }
```
- **降级/兼容**：【实验性·默认不用】（仅 Chrome/Edge 144+）。简单降级：默认可见，仅在 `@supports (container-type: scroll-state)` 内改为隐藏并加查询。需要动态显隐：滚动容器顶部放零尺寸哨兵元素，`IntersectionObserver({root: scroller})` 在哨兵不相交时给容器加 `.scrolled` 类。
- **坑点**：不支持时若默认隐藏，按钮会永远不可见——默认态要写成可见；哨兵不要影响布局。

---

### 滚动进度条（`animation-timeline: scroll()`）
- **场景信号**：“页面顶部阅读进度条”“滚动百分比指示”。
- **现代做法**：
  - 一个 `position: fixed` 的空元素，`transform-origin: 0 50%`，关键帧 `scaleX(0)→scaleX(1)`，`animation: grow auto linear` 之后写 `animation-timeline: scroll()`（默认追踪最近祖先滚动容器的 block 轴；要根滚动用 `scroll(root)`，自身用 `scroll(self)`，横向用 inline）。
  - 命名方式：`:root { scroll-timeline: --tl block }` + `animation-timeline: --tl`，名称必须是 `<dashed-ident>`；名称不在祖先链上时用 `timeline-scope`。
  - 包在 `prefers-reduced-motion: no-preference` 和 `@supports (animation-timeline: scroll())` 内；纯 CSS 空元素无需额外无障碍处理，含文字/图片则 `aria-hidden="true"`。
- **取代的老写法**：scroll 事件里算百分比写 width；scroll-timeline polyfill 包。
- **最小示例**：
```css
@keyframes grow { to { transform: scaleX(1) } }
#progress { position: fixed; inset: 0 0 auto 0; height: .5em; background: red;
  transform: scaleX(0); transform-origin: 0 50%;
  animation: grow auto linear; animation-timeline: scroll(); }
```
- **降级/兼容**：【新近可用】。装饰性则不降级；需要时 JS：`scrollY / (scrollHeight - innerHeight)` 写 `scaleX`。
- **坑点**：用 transform 而非 width；`animation-timeline` 写在简写之后；非支持浏览器需注意初始 `scaleX(0)` 的显示状态。

---

### 可滚动性暗示：阴影与渐隐（`scroll-state` / 遮罩 + 滚动驱动动画）
- **场景信号**：“让用户知道这里还能滚”“边缘渐隐”“滚动区域上下阴影”“隐藏了滚动条的横向标签栏”。
- **现代做法**：
  - 选型：横向条目行（标签/chips/轮播）、非纯色背景、无明显边界 → **渐隐**；内容必须贴边可读（长文、表格、表单）或被固定页眉页脚包围 → **阴影**；都不适用时垂直用阴影、水平用渐隐。
  - 阴影：滚动容器 `container-type: scroll-state`；用容器自身的 `::before/::after`（`position: sticky`、`block-size:.75rem`、负的反向 margin 抵消占位、`pointer-events:none`、`opacity:0`、径向渐变 `rgb(0 0 0 / .15)`），再由 `@container scroll-state(scrollable: block-start / block-end)` 把对应伪元素 `opacity` 设为 1。容器宜为块布局或单列 grid/flex。
  - 渐隐：对滚动容器自身用 `mask`：一层不透明 `linear-gradient(black,black) no-clip subtract`，减去两端渐变带（只遮带不遮整体，焦点轮廓才不被裁掉）；带宽由注册为 `<length>` 的 `--fade-start/--fade-end` 驱动，用 `animation-timeline: scroll(self inline)` 加 `animation-range: 0 var(--fade-size), calc(100% - var(--fade-size)) 100%`，两个关键帧分别 `to {--fade-start: size}` 与 `from {--fade-end: size}`。内容不溢出时时间线不活动，自然无渐隐。
  - 垂直渐隐：渐变方向 `to bottom`，带位置 `0 0`/`0 100%`，尺寸 `100% var(--fade-start)`，用 `scroll(self block)` 与 `overflow-y`。RTL：渐变方向与位置是物理的，用 `:dir(rtl)` 翻转 `--fade-dir` 与带位置。
  - 有吸附或可聚焦子项时设 `scroll-padding-inline/block` = 渐隐宽度。
- **取代的老写法**：scroll 监听 + 额外指示元素；在内容里插空 div 做阴影。
- **降级/兼容**：scroll-state 【实验性·默认不用】（仅 Chrome/Edge 144+）；滚动驱动动画【新近可用】。降级链：
  1. 无 scroll-state → `@supports not (container-type: scroll-state)` 内改用 `animation-timeline: scroll()`：`::before` 的 `animation-range: 0 2rem`，`::after` 加 `animation-direction: reverse` 与 `calc(100% - 2rem) 100%`，关键帧 `to { opacity:1 }`。
  2. 两者都无且背景为纯色 → 经典 `background-attachment` 法：`local` 的同色渐变遮罩盖住 `scroll` 的径向阴影（内容自带不透明背景则无效）。
  3. 任意背景/渐隐 → `IntersectionObserver`：`root: scroller, threshold: 1, rootMargin: '1px'` 观察首尾子元素，不完全可见则加 `.more-start/.more-end`，CSS 据此显示阴影或设置 `--fade-*`（并 `transition: --fade-start .2s`）。单个子元素可能比容器大时，改观察两端脚本插入的哨兵（`min-inline-size/min-block-size: 1px`，用 `!isIntersecting`，列表中需合法子元素如 `<li aria-hidden="true">`）。
- **坑点**：`--fade-start/--fade-end` 必须 `@property` 注册，否则不插值会跳变；滚动条被隐藏时暗示是唯一线索，必须有降级；仅在去掉滚动条时暗示需满足 3:1 非文本对比度，否则作为辅助提示无硬性要求。

---

### 滚动收缩页头（`scroll(block root)` + `animation-range`）
- **场景信号**：“页头滚动时变矮”“吸顶导航栏缩小”。
- **现代做法**：
  - `header { position: fixed; height: 200px; top:0; left:0; right:0 }`；关键帧 `to { height: 50px }`；`animation: shrink auto linear both; animation-timeline: scroll(block root); animation-range: 0px 150px`（范围终点 = 起止高度差，使内容与收缩同步）。
  - 动画元素不能是 `static`/`relative`（在文档流中收缩会改变总滚动长度，使百分比范围漂移）；用百分比 range 时尤其要注意。
  - 正文加等于初始页头高度的 `padding-top`；页头吸顶时设 `scroll-padding-top` 为页头高度（可用同一时间线对其做动画），满足焦点不被遮挡（WCAG 2.4.11）。
  - 外层加 `prefers-reduced-motion` 与 `@supports ((animation-timeline: scroll()) and (animation-range: 0% 100%))`。
- **取代的老写法**：scroll 事件里改 `height`/切 `.small` 类。
- **降级/兼容**：【新近可用】。JS 降级：`scrollY` 除以 150 取 min(1)，线性插值高度；装饰性可不降级。
- **坑点**：动画 `height` 会触发布局，非合成器属性，能用 transform 替代时优先；简写顺序同上。

---

### 吸顶状态感知页头（`scroll-state(stuck: top)`）
- **场景信号**：“页头吸顶后加阴影/变色/变紧凑”“sticky 标题粘住时样式不同”。
- **现代做法**：
  - 结构：`.section > .sticky-container(sticky) > .sticky-header`。`container-type: scroll-state` 设在 **sticky 元素本身**（不是滚动祖先），并**必须**命名（`container-name: section-header`，可与 `inline-size` 组合）。
  - 查询只作用于其后代：`@container section-header scroll-state(stuck: top) { .sticky-header { … } }`；容器自身不能被自己的查询样式化。逻辑写法 `stuck: block-start` / `inline-start` 利于 RTL。
  - 滚动容器设 `scroll-padding-top` ≥ 吸顶元素高度，满足焦点不被遮挡。
  - 吸顶态要改会影响布局的属性（高度、padding、字号）时，给 sticky 元素的**直接父元素**加 `overflow-anchor: none`，否则滚动锚定补偿会把元素顶出吸顶位置造成抖动。不要加在 `:root`/`body`。
- **取代的老写法**：scroll 监听或 sentinel+IntersectionObserver 切 `.is-stuck`。
- **最小示例**：
```css
.sticky-container { position: sticky; top: 0; container-type: scroll-state; container-name: section-header; }
.section { overflow-anchor: none; }
@container section-header scroll-state(stuck: top) { .sticky-header { box-shadow: 0 4px 6px rgb(0 0 0 / .15); } }
```
- **降级/兼容**：【实验性·默认不用】（仅 Chrome/Edge 144+）。多数情况直接渐进增强：不支持时仍吸顶只是不变样。若“无变样的吸顶比不吸顶更糟”，把 sticky 相关声明整体放进 `@supports (container-type: scroll-state)`。若变样至关重要：在 `.is-stuck` 类下复制样式，用 `IntersectionObserver`（`threshold:[1]`，`rootMargin: -(top+1)px 0 0 0`，`root` 为最近的真实滚动祖先，默认视口）当 `intersectionRatio < 1` 时切换类；同一模式也可模拟 `scrollable` 查询。
- **坑点**：底部吸附元素上 `overflow-anchor: none` 无效（锚定只补偿当前位置上方的布局偏移），避免在底部吸附态改盒模型属性。
