# UI 交互行为（二）：动效、滚动、过渡与手势·动效通则、视差、弹簧缓动与滚动叙事

覆盖：动效通则与动画事件 · 视差滚动 · 物理感缓动：弹簧与弹跳 · 元素进出视口效果 · 滚动叙事

---

### 动效通则与动画事件（`prefers-reduced-motion` / `event.animation`）
- **场景信号**：「加个动画」「尊重减少动效」「动画结束后移除元素」「轮播/自动播放要可暂停」。
- **现代做法**：
  - 只动画 `opacity` 与 `transform`（优先独立属性 `translate`/`scale`，不要改 `left/top`），保持合成器线程。
  - 离散进出场（`display`、顶层元素）用 `transition-behavior: allow-discrete` + `@starting-style`，顶层元素（`<dialog>`、`[popover]`）再加 `overlay` 一起过渡；`transition-behavior` 单独写在简写之后，避免被重置。
  - 减少动效二选一：**整个动画取消** → 默认静态，把动画写进 `@media (prefers-reduced-motion: no-preference)`；**只调参数**（如放慢）→ 基础动画照写，在 `@media (prefers-reduced-motion: reduce)` 内覆盖 `animation-duration`。把 `@media` 嵌套在规则里让两版并排。
  - 自动开始、持续超过 5 秒且与其他内容并存的移动/闪烁/滚动内容，必须提供可见、键盘可用的暂停/停止/隐藏 `<button>`；`prefers-reduced-motion` 不能代替该按钮。按钮文案在「暂停/播放」间切换时不要再加 `aria-pressed`。
  - 任何内容每秒闪烁不得超过 3 次，且不能藏在 `no-preference` 里规避。
  - 关闭动画后元素必须停在最终态（不能留在 `opacity: 0`，焦点/选区指示仍要显示）。
  - 监听动画事件时用 `event.animation` 直接拿 `Animation` 对象（含 `CSSAnimation`/`CSSTransition`，`effect.pseudoElement` 可区分伪元素）。
- **取代的老写法**：全局 `animation-duration: 0.01ms`（会让部分动画更突兀）；先声明动画再 `animation: none` 取消；用 `target.getAnimations().find(name 匹配)` 反查。
- **最小示例**：
```css
.spinner { @media (prefers-reduced-motion: no-preference) { animation: spin 1s linear infinite; } }
```
- **降级/兼容**：`event.animation`【新近可用】，检测 `'animation' in AnimationEvent.prototype`（过渡用 `TransitionEvent.prototype`）；缺失时退回 `getAnimations()` 过滤（`animationName` / `propertyName`），但 WAAPI 动画、同名重复动画、伪元素匹配会失效。
- **坑点**：减少动效下动画若根本不运行（未应用、`none`、零时长零延迟），`animationend`/`transitionend` 永不触发——依赖它们移除/隐藏元素的代码，要在 `element.getAnimations()` 为空时立即继续，或保留一个短 opacity 过渡。颜色/背景色这类非空间过渡可以保留。`clip-path`/`mask-image` 会连带裁掉元素自身焦点轮廓，可聚焦的被裁元素（如 `tabindex="0"` 滚动容器）要把焦点样式画在未被裁剪的父元素上。

---

### 视差滚动（`view-timeline` / `animation-timeline`）
- **场景信号**：「多层背景不同速度滚动」「视差效果」「景深感」。
- **现代做法**：
  1. 外层 wrapper 设 `overflow: clip` 与一层的高度，并声明 `view-timeline: --wrapper`。
  2. 各层 `animation: parallax linear both; animation-timeline: --wrapper;`（`animation-timeline`/`animation-range` 必须写在 `animation` 简写**之后**，否则被重置）。
  3. `@keyframes` 只写 `from { transform: translateY(...) }`。
  4. 错开速度二选一：关键帧里错开位移（`translateY(calc(100px * sibling-index()))`，或每层自定义属性 `--offset`）；或错开 `animation-range`：所有层起点相同（如 `entry 25%`），终点用 `exit calc(100% / sibling-count() * sibling-index())`。层数少用硬编码，多用 `sibling-index()`/`sibling-count()`。
- **取代的老写法**：`scroll` 监听里手算 `transform`；`scroll-timeline-polyfill`（不完整、问题多，禁用）。
- **最小示例**：
```css
@keyframes parallax { from { transform: translateY(calc(100px * sibling-index())); } }
.wrapper { view-timeline: --wrapper; }
.layer { animation: parallax linear both; animation-timeline: --wrapper; }
```
- **降级/兼容**：滚动驱动动画【新近可用】。检测 `@supports ((animation-timeline: view()) and (animation-range: entry))`（`animation-range` 一项必须带，用来排除部分支持的浏览器）。纯装饰效果直接渐进增强、不做回退；需要回退时用 `IntersectionObserver` 判断 wrapper 可见，可见期间挂 `scroll` 监听，按滚动百分比更新各层 `transform`。支持原生时一律走原生。
- **坑点**：JS 回退设置的是内联样式，CSS 里的 `prefers-reduced-motion` 管不到，脚本里要用 `matchMedia()` 自行判断并不运行；`sibling-index()`/`sibling-count()` 本身较新，不支持时退回硬编码偏移；不要动画 `width/height`。

---

### 物理感缓动：弹簧与弹跳（`linear()`）
- **场景信号**：「弹簧动画」「回弹/弹跳效果」「过冲后回稳」。
- **现代做法**：用工具把 JS 缓动函数或 SVG 路径转换成 `linear(...)` 停靠点，存成自定义属性（`--spring-easing`）复用，赋给 `transition-timing-function`/`animation-timing-function`。**必须显式写 duration**（`linear()` 不会自动推算，弹簧约 0.8s、弹跳约 0.4s 为起点，按观感调）。
- **取代的老写法**：`cubic-bezier()` 硬凑弹跳；为弹簧引入整套 JS 动画库。
- **最小示例**：
```css
.spring { --spring: linear(0, 1.2 10%, 0.9 25%, 1.05 45%, 1); transition: scale .8s var(--spring); }
.spring:hover { scale: 1.2; }
```
- **降级/兼容**：【广泛可用】。不认识 `linear()` 时整条声明被丢弃：先写 `ease-out` 声明，再写 `linear()` 覆盖；或 `@supports not (animation-timing-function: linear(0, 1))` 里改用 `cubic-bezier(0.34, 1.56, 0.64, 1)`；确需高保真再按 `CSS.supports('animation-timing-function', 'linear(0, 1)')` 为否时加载 JS 动画库的 spring。
- **坑点**：停靠点之间是直线插值，点越多越平滑但 CSS 越大，生成器里做“简化”取平衡；回弹缓动不要用在 `opacity` 上（过冲到 <0 或 >1 会闪烁）；优先用于 `transform`/`opacity` 类属性；`reduce` 下 `transition: none`。

---

### 元素进出视口效果（`view()` 时间线 + `animation-range: entry, exit`）
- **场景信号**：「元素滚入时淡入/放大，滚出时缩小」「横向滚动器里的进出场」。
- **现代做法**：
  - 分别写入场与出场关键帧，`animation: grow auto linear backwards, shrink auto linear forwards;`，入场 `backwards`、出场 `forwards`。
  - 然后 `animation-timeline: view()`（横向用 `view(inline)`，默认 block 轴），`animation-range: entry, exit`。
  - 也可用单个 `@keyframes`，用 `entry 0%`/`entry 100%`/`exit 0%`/`exit 100%` 选择器配 `animation-fill-mode: both`，并在 `entry 100%, exit 0%` 显式写静止态，防止从 entry 0% 直接插值到 exit 100%。
  - 动画元素就是被追踪元素时用匿名 `view()`；多元素复用或跨 DOM 时用命名 `view-timeline: --tl`（`<dashed-ident>` 命名，轴用 `view-timeline-axis`），声明者不是动画元素的祖先时在共同祖先上用 `timeline-scope` 提升可见范围。
- **取代的老写法**：`scroll` 监听 + `getBoundingClientRect` 算进度；`scroll-timeline-polyfill`（禁用）。
- **最小示例**：
```css
.scroller > * { animation: grow auto linear backwards, shrink auto linear forwards;
  animation-timeline: view(inline); animation-range: entry, exit; }
```
- **降级/兼容**：【新近可用】。外层包 `@media (prefers-reduced-motion: no-preference)` 与 `@supports ((animation-timeline: view()) and (animation-range: entry))`。装饰性效果不必回退；需要时用 `IntersectionObserver`（`threshold` 取 0–1 共 101 档），按 `intersectionRatio` 设内联 `scale`；脚本须自行用 `matchMedia` 判断减少动效。
- **坑点**：`animation-timeline`/`animation-range` 写在 `animation` 简写之后；仅动画 `transform`/`opacity`。

---

### 滚动叙事（命名 `view-timeline` + `timeline-scope`）
- **场景信号**：「滚动讲故事」「一边是追踪区、一边是被动画区」「滚到某段时让另一处元素变化」。
- **现代做法**：
  - 被追踪元素各声明 `view-timeline: --tl-N block`；被动画元素用 `animation-timeline: --tl-N`。
  - 两者不在祖先-后代关系时，在共同祖先（常用 `html`）用 `timeline-scope: --tl-1, --tl-2, ...` 提升名字可见范围。
  - `animation: animate-in auto linear both, animate-out auto linear forwards;` 配 `animation-range: entry 25% cover 50%, exit 50% exit 75%;`（入场与出场各一段）。
- **取代的老写法**：IntersectionObserver + 类名切换 + 手动补间；全局 scroll 监听。
- **降级/兼容**：【新近可用】。检测 `@supports ((animation-timeline: scroll()) and (animation-range: 0% 100%))`。回退：脚本先给 `#animated` 加 `.scroll-fallback`（初始隐藏样式只在该类下生效，脚本没跑时内容仍可见），再用 `IntersectionObserver`（101 档阈值）按 `ratio = min(1, intersectionRect.height / min(boundingClientRect.height, innerHeight))` 推算透明度/缩放/旋转/平移（`ratio` 对高于视口的区块也能到 1）。减少动效下强制 `opacity:1; transform:none; translate:0 0`，内容保持可见可读。
- **坑点**：`animation-timeline` 写在 `animation` 之后；`backface-visibility: hidden` 配合翻转；名字用 `<dashed-ident>`。
