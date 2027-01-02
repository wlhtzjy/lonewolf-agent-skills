# CSS 现代写法参考（布局、响应式、选择器、条件与动画）·布局选型、架构总则、令牌、序号、变换与裁剪

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：布局模式选型与布局细则 · CSS 架构总则 · 设计令牌响应式变化 · 按兄弟序号与总数计算样式 · 容器单位流式缩放 · 独立变换属性 · 精细溢出裁剪

---

### 布局模式选型与布局细则（flex / grid / subgrid / 容器查询 / 溢出）
- **场景信号**：「这个该用 flex 还是 grid」「卡片内标题/按钮跨卡片对齐」「瀑布流」「卡片列表自适应列数」「滚动区域不要穿透」「多行截断」。
- **现代做法**：
  - **选型顺序**（命中即停）：单行/单列→flexbox；嵌套元素要对齐祖父网格轨道→subgrid；行列都有的骨架→grid；长文分栏→multi-column；高度不一紧凑排布→grid + `grid-auto-flow: dense`（原生瀑布流未普及前）；悬浮元素需锚定触发器→anchor positioning。
  - 优先用内在尺寸、`fr`、`minmax()`、`aspect-ratio`、逻辑属性、`place-*` 简写，少用固定宽高与媒体查询。
  - **flex**：可能溢出就 `flex-wrap: wrap`；紧凑项（标签/胶囊/按钮组）在 `wrap` 之后再声明 `flex-wrap: balance` 避免末行孤项；用 `flex: 1 1 250px` 简写；间距用 `gap`；`align-items: safe center` 防裁切；单项推到末端用 `margin-inline-start: auto`；含长 URL/代码的项加 `min-inline-size: 0`。
  - **grid**：未知数量列用 `repeat(auto-fit, minmax(200px, 1fr))`（末行拉伸）或 `auto-fill`（保留空轨道）；复杂页面骨架用 `grid-template-areas`；卡片内部对齐用 `grid-template-rows: subgrid`，并在其前面先写一条显式 `grid-template-rows` 作同层级后备。
  - **容器查询**：祖先设 `container-type: inline-size`（或 `container: card / inline-size`），后代用 `@container`；流式字号 `clamp(1rem, 4cqi, 2rem)`；`container-type: size` 必须给容器确定的 `block-size`，否则塌陷。
  - **覆盖层**：非模态用 `popover`（顶层，无需 z-index）；模态用 `<dialog>.showModal()`；二者不要用在同一元素上。锚点定位用 `position-area`/`anchor()`/`anchor-size()` + `position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline`，不要混用物理与逻辑关键字。
  - **溢出**：只想裁切不要滚动容器用 `overflow: clip`；`scrollbar-gutter: stable` 防抖动；嵌套滚动区加 `overscroll-behavior: contain`；多行截断用 `display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical` 并附未加前缀的 `line-clamp`；`overflow: auto` 优于 `scroll`。
  - **视口**：移动端容器用 `dvh`/`dvw`；不要用 `100vw` 做全宽（含滚动条会横向溢出）。
  - 不要用 `overflow: hidden` 掩盖布局问题：`<img>`/`<canvas>`/`<video>`/`<svg>`/`<iframe>` 默认 inline 产生的缝隙，改 `display: block` 解决。
- **取代的老写法**：浮动布局；固定宽高；用 `order`/`*-reverse` 重排可交互内容；`justify-self` 用在 flex 项上。
- **最小示例**：
```css
.gallery { columns: 3 200px; column-gap: 1rem; }
.gallery > * { break-inline: avoid; break-inside: avoid; margin-block-end: 1rem; }
@supports (grid-template-rows: masonry) {
  .gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr));
    grid-template-rows:masonry; columns:unset; }
}
```
- **降级/兼容**：subgrid、容器尺寸查询、`dvh` 系单位、`<dialog>`【广泛可用】；`popover`、`scrollbar-gutter`【新近可用】；`flex-wrap: balance`【实验性·默认不用，仅作后备可叠加】；锚点定位【新近可用·Firefox 缺失，需 `@supports (anchor-name: --x)` 与绝对定位后备】；`grid-lanes`/`masonry`【实验性·默认不用】；`line-clamp` 无前缀尚无原生支持。
- **坑点**：flex 项同时设 `flex-basis` 与 `width` 时 `width` 被忽略；`column` 方向下 `justify-content` 与 `align-items` 轴互换；`space-around` 与 `space-evenly` 不同；`order`/`dense`/`*-reverse` 只改视觉顺序，Tab 顺序仍按 DOM；变长子项时 subgrid 只用单轴，另一轴用 `grid-auto-rows/columns`；`auto-fit/fill` 需容器有确定宽度；`justify-items`（轨道内）与 `justify-content`（轨道整体）别混；容器查询单位在无合格祖先时回退到小视口；`overflow: hidden` 会建立可被程序滚动的滚动容器。

### CSS 架构总则（层叠、选择器、令牌、形状）
- **场景信号**：「样式优先级打架」「怎么组织主题/令牌」「不想写 BEM」「全局 reset」「:not 还是覆盖」。
- **现代做法**：
  - 去重复知识：用 `currentColor`、`inherit`、`em`、`cqi/cqb`，而不是再定义变量；`transition: inherit` 之类关键字复用父级声明。
  - 逻辑属性优先（`margin-inline-start`），但问一句“RTL 下该翻转吗”，不该翻转就用物理属性；同时考虑深色/高对比度、不同视口与输入方式。
  - 层叠：先声明 `@layer reset, base, theme, components, utilities;`，层内用 `:where()` 压低无关特异性。
  - 选择器：`:has()` 取代 JS 管理的父级类；`:nth-child(1 of [open])` 取“符合条件的第 n 个”；`:is()/:where()` 合并带回退的伪类写法（如 `[popover]:where(:popover-open, .\:popover-open)`），但伪元素不能放进去。
  - 避免过度匹配：用 `:not()` 表达排除意图（`li:not(:last-child)`、`button:hover:not(:disabled)`），特化覆盖（`button.primary`）则没问题；排除深层嵌套子树用 `@scope (.card) to (.content)`；“就近优先”的主题类用 `@scope` 而非同特异性嵌套。
  - 不用 `*` 全局 reset（组件和低层无法覆盖），对具体元素类型做 reset。
  - 令牌：`:root` 定义分层变量（字面→语义→通用 UI→组件），层级随规模递减，小项目一层足够；复用既有命名约定；非平凡值不要内联。
  - 形状：`corner-shape: squircle` 作渐进增强；椭圆 `border-radius: 10px / 20px`。
- **取代的老写法**：BEM 命名管特异性；`li:last-child { border: none }` 式覆盖；`*{margin:0}` 全局重置。
- **降级/兼容**：`@layer`/`:where()`/`:has()`【广泛可用】；`@scope`【新近可用】；`corner-shape`【实验性·默认不用，仅作增强】；`revert-layer` 可在无法避免覆盖时撤销值，但被回退的值也必须处于某层中。
- **坑点**：`:has()` 不可嵌套、不含伪元素；`.card :not(.content *)` 在嵌套卡片中失效；`.dark .invert` 与 `.light .invert` 同特异性时总取后者。

### 设计令牌响应式变化（`@container style()`）
- **场景信号**：「按密度/主题切换间距」「高阶令牌不想靠 class 或 JS props」。
- **现代做法**：在容器上设自定义属性（如 `--density: compact`，无需注册），后代用 `@container style(--density: compact) { .card { padding: 8px } }`；容器不必设 `container-type`/`container-name`（命名可更精确）。
- **取代的老写法**：`data-*` 属性/类名约定编码令牌。
- **最小示例**：
```css
.bugs { --density: compact; }
@container style(--density: compact) { .card { padding: 8px; } }
```
- **降级/兼容**：【新近可用】（2026-05 起各主流浏览器已支持）。核心功能仍建议用 `:where([data-density="compact"]) .card` 选择器方案；若要渐进增强，先用 `:where()` 方案并把值抽成自定义属性，后面再写同特异性的样式查询覆盖。纯 CSS 特性检测：`:root{--sq:check}`，`@container style(--sq){ .toggle{display:revert} }`；JS 检测需在样式查询里把某自定义属性改值后读 `getComputedStyle`（`CSSContainerRule` 早已存在，不可靠）。
- **坑点**：样式查询不能给被查询的容器自身设样式，只能影响后代；选择器后备方案不支持嵌套覆盖（同特异性，后写者胜）。

### 按兄弟序号与总数计算样式（`sibling-index()` / `sibling-count()`）
- **场景信号**：「色相渐变色块」「扇形展开卡片」「圆形环绕排列」「增删元素自动重排」。
- **现代做法**：序号从 1 开始。色相 `hsl(calc(360deg / sibling-count() * sibling-index()), 70%, 50%)`；扇形：`--center: calc((sibling-count()+1)/2)`，`rotate(calc(10deg * (sibling-index() - var(--center))))`；圆形：`--angle` 配合 `cos()`/`sin()` 与 `--radius` 做 `translate`，元素先 `position:absolute; place-self:center`。
- **取代的老写法**：`:nth-child` 循环；JS 写内联样式。
- **降级/兼容**：【新近可用】。后备：`if (!CSS.supports('top: calc(sibling-index() * 1px)'))` 时脚本给每项设 `--sibling-index`（1 起）与 `--sibling-count`；CSS 里先用 `--index: var(--sibling-index)`，再在 `@supports (top: calc(sibling-index() * 1px))` 中改为 `sibling-index()`。
- **坑点**：覆盖原生函数必须包在 `@supports` 里，否则旧浏览器下变量失效；注入的序号必须 1 起。

### 容器单位流式缩放（`cqi` / `cqb` + `clamp()`）
- **场景信号**：「组件字号随自身宽度缩放」「不要随视口，要随容器」。
- **现代做法**：祖先设 `container-type: inline-size`（`size` 需显式尺寸）；后代直接用 `font-size: clamp(1rem, 5cqi, 2.5rem)`，容器单位无需 `@container` 规则；最大值不超过最小值的 2.5 倍。
- **取代的老写法**：纯 `vw` 字号；每个断点写一套字号。
- **降级/兼容**：【广泛可用】。后备：先写 `clamp(1rem, 5vw, 2.5rem)`，再在 `@supports (font-size: 1cqi)` 中覆盖。
- **坑点**：不能让放大缩放时容器变小，需满足文本可放大到 200%（WCAG 1.4.4）；`clamp()` 上限过大会破坏该要求。

### 独立变换属性（`translate` / `rotate` / `scale`）
- **场景信号**：「hover 只改缩放但不打断浮动动画」「多个动画各管一个变换」。
- **现代做法**：用 `translate`、`rotate`、`scale` 单独设置、过渡与动画；固定应用顺序为 translate → rotate → scale → transform，想改顺序就用 `transform` 函数；它们与 `transform` 叠加而非覆盖（`scale:2; transform:scale(3)` 共 6 倍）。会变化的属性必须在基础态写恒等值（`translate: 0px; rotate: 0deg; scale: 1`），避免只在 hover 时才新建层叠上下文/包含块导致 z-index 或锚点定位跳变。
- **取代的老写法**：为改一个变换而整串重写 `transform`。
- **最小示例**：
```css
.card { scale: 1; transition: scale .3s; animation: float 3s infinite; }
.card:hover { scale: 1.05; }
@keyframes float { 50% { translate: 0 -10px; } }
```
- **降级/兼容**：【广泛可用】。后备：`@supports not (translate: 0px)` 中重写完整 `transform` 串；支持时只声明变化项。
- **坑点**：忘写恒等基础值会让层叠上下文在状态切换时突变。

### 精细溢出裁剪（`overflow: clip` + `overflow-clip-margin`）
- **场景信号**：「子元素阴影被父级切掉」「内层圆角要与外层同心」「只裁切不要滚动」。
- **现代做法**：非替换元素必须 `overflow: clip`，`overflow-clip-margin` 才生效（`hidden/auto/scroll` 下被忽略）；取值为盒边关键字（`content-box`/`padding-box` 默认/`border-box`）和/或长度偏移（如 `content-box 15px`）。内边距容器带圆角时用 `content-box` 让子内容沿内容盒同心裁切；阴影外溢用长度偏移。替换元素（`<img>` 等）默认即 `clip` + `content-box`。
- **取代的老写法**：多包一层容器加 padding 与负 margin 来放出阴影。
- **最小示例**：
```css
.parent { overflow: hidden; }
@supports (overflow-clip-margin: 15px) {
  .parent { overflow: clip; overflow-clip-margin: 15px; }
}
```
- **降级/兼容**：`overflow: clip`【广泛可用】；`overflow-clip-margin`【实验性·默认不用，仅 Firefox 148+】。后备：基础用 `overflow: hidden`，阴影/角标不能被截时用 `visible`，再在 `@supports` 中升级。
- **坑点**：`clip` 彻底禁止滚动（含 JS 滚动），不要用于需要程序滚动或作为 `position: sticky` 上下文的容器。
