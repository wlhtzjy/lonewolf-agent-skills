# 视觉设计（滚动条、颜色、文字排版、遮罩与 HTML-in-Canvas）·文字装饰、换行、对齐、字体回退与排版通则

覆盖：文字装饰线 · 等宽文字行海报排版 · 文字换行与可读性 · 精确文字对齐 · 字体回退视觉稳定 · 混合字体视觉一致 · 排版通则

---

### 文字装饰线（`text-decoration`、`text-underline-offset`、`text-decoration-inset`、`border-shape`）
- **场景信号**：「链接下划线粗细/间距/颜色自定义」「悬停时下划线从左画出」「波浪线」「渐变描边标签」「箭头形标签」。
- **现代做法**：
  - 用原生属性而非 border/渐变背景/伪元素模拟：`text-decoration: underline solid currentColor max(1px, 0.08em)`，间距 `text-underline-offset: 0.2em`；选择器包 `:where()` 使默认值零特异性。
  - 参考值：正文粗细 0.06–0.1em，标题/强调 0.1–0.15em；偏移 0.15–0.25em，点线/波浪线需更大偏移；样式：链接 `solid`、术语缩写 `dotted`、错误标注 `wavy`。
  - 淡色线悬停/聚焦时加深：用 `color-mix` 降低透明度，`:is(:hover, :focus-visible)` 恢复 `currentColor`。
  - 断墨：`text-decoration-skip-ink` 默认 `auto`（拉丁文不必写）；中日文或混排想统一用 `all`；极粗或装饰线用 `none`。
  - `text-decoration-skip-spaces` 仅在需要覆盖前后空白（`none`）或逐词断开（`all`）时才写，普通行内文字无前后空白，写了也无效。
  - `text-decoration-inset` 正值内缩、负值外延，单值两端同移，双值分别设置；百分比相对装饰框内联尺寸。悬停绘制式下划线：`text-decoration-inset: 0 100%` 过渡到 `0 0`，且只放进 `@media (prefers-reduced-motion: no-preference)` 里，保证减弱动效时下划线始终可见；触发选择器含 `:focus-visible`。
  - 自定义形状线（如波浪）：`::after` + `border-shape: shape(...)`，用 `clip-path: inset(-1em 100% -1em 0)` → `inset(-1em 0 -1em 0)` 做绘制动画。
  - 渐变描边文字框：`border: <宽> solid transparent` + 渐变 `border-box` 背景 + `background-clip: border-area`。
  - 非矩形边框：`border-shape: polygon(...)`；仅四角形状变化（斜切、内凹、缺口）用 `border-radius` + `corner-shape`（`round|scoop|bevel|notch|square|squircle`）。
  - 链接用真实 `<a href>`，不用 `javascript:void(0)` 加脚本；非链接文字加下划线要避免被误认为链接。
- **取代的老写法**：`border-bottom` 或渐变背景冒充下划线；伪元素宽度动画做悬停下划线；`<a href="javascript:void(0)">`。
- **最小示例**：
```css
:where(.decorated){text-decoration:underline solid currentColor max(1px,.08em);text-underline-offset:.2em}
@media (prefers-reduced-motion:no-preference){
  .reveal{text-decoration-inset:0 100%;transition:text-decoration-inset .25s ease-out}
  .reveal:is(:hover,:focus-visible){text-decoration-inset:0 0}}
```
- **降级/兼容**：
  - 断墨 `all`【新近可用】、`skip-spaces`、`inset`：不支持时声明被忽略，退化为常规下划线，无需检测。
  - `background-clip: border-area`【实验性·默认不用】（Firefox 无）：背景为已知纯色时，用「表面色 `padding-box` 层 + 渐变 `border-box` 层」的双层背景作默认写法，再在 `@supports (background-clip: border-area)` 里改写；背景需保持透明时，用带渐变的 `::before` 加 `mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0)` 与 `mask-composite: exclude` 挖出环形，放在 `@supports not` 里。
  - `border-shape`【实验性·默认不用】（仅 Chromium）：形状有语义时（标签、箭头、气泡）必须还原——保留透明边框保持盒子尺寸，用 `::before` 填充描边色并以 `clip-path: polygon(evenodd, 外轮廓…, 内缩 stroke 的内轮廓…)` 挖成环；真正的 `border-shape` 放进 `@supports (border-shape: circle(50%))`。纯装饰形状可退回圆角矩形。伪元素波浪线的降级是 `border-block-end` 直线，绘制动画依旧有效。
  - `corner-shape` 不支持时退化为普通圆角。
- **坑点**：
  - `border-shape` 只替换边框，背景仍是矩形，不能靠它填充形状。
  - `clip-path` 会连焦点环与 `box-shadow` 一起裁掉：被裁元素的焦点态改用颜色/背景变化表现，不依赖 `outline`。
  - `text-underline-offset` 只对下划线有效。

### 等宽文字行海报排版（`text-fit`）
- **场景信号**：「每行文字撑满容器宽度的海报式标题」「大小不一但等宽的多行标语」。
- **现代做法**：
  - 标题上用 `text-fit: grow per-line-all <百分比>`（如 `300%`）；必须用 `per-line-all`，`per-line` 会跳过最后一行和以强制换行结尾的行，每行一块时等于什么都不缩放。
  - 强制换行的行：每行包 `<span style="display:block; white-space:nowrap">`。
  - `grow` 与 `shrink` 不能同时用；基础 `font-size` 设为下限并用 `grow`（无特别理由时更安全）；始终用百分比限制增减幅度。
  - 容器必须有确定的内联尺寸，`fit-content`/`max-content` 宽度或内容定尺寸的 flex/grid 项上不生效。
  - 间距：全部强制行时，每行 `text-box: trim-both cap alphabetic`，行距用 flex/grid 的 `gap`（均匀，不随字号变化）；含自由换行行时不要用 `text-box`（只修剪首尾行），由 `line-height`（≤1）统一管理。自由行可加 `text-wrap: balance|pretty`。
  - 设计：各行字号差异要大（强制短行突出关键词，其余自由换行）；西文配 `text-transform: uppercase` 避免上下伸部造成空隙与重叠。
- **取代的老写法**：JS 逐行测量并改 `font-size`；`vw` 估算。
- **降级/兼容**：【实验性·默认不用】（仅 Chromium 150，Firefox/Safari 无）。
  - 强制行降级：`@supports not (text-fit: grow)` 里让每行 `width: fit-content`，`font-size: min(var(--text-fit-scale, 1) * 1em, 300%)`；脚本里 `CSS.supports('text-fit', 'grow per-line-all')` 为假时，先清除旧比例，再批量读取 `lockup.clientWidth / line.offsetWidth` 并统一写入 `--text-fit-scale`，用 `ResizeObserver` 在尺寸与字体加载变化时重算。
  - 自由行无忠实降级：退化为平衡标题 + 流体字号如 `clamp(2rem, 1rem + 5cqi, 5rem)`；关键场景可条件加载 JS 库（如 `fitty`）。
- **坑点**：
  - 计算后的 `font-size` 不变，所以 `em` 间距不随缩放。
  - 放大后字重观感变粗，目前无法按字号反向调细。
  - 降级脚本必须「先全部读、后全部写」，交错读写会每行触发一次重排。

### 文字换行与可读性（`text-wrap: balance` / `pretty`）
- **场景信号**：「标题最后一行只剩一个字」「段落末行孤字」「标题左右不均衡」。
- **现代做法**：
  - 标题、`<th>`、引语等短块用 `text-wrap: balance`；段落、`<blockquote>`、`<li>` 等长文本用 `text-wrap: pretty`；其余保持默认。
  - 选择器要点名，不要 `*`。
  - `balance` 有行数上限（Chromium 约 6 行，Firefox 约 10 行），超出即回到普通换行；性能开销高（二分算法）。
  - `pretty` 开销中等，主要评估末几行（Chromium 约末 4 行，其他引擎可能评估整段），对 3 行以上段落才明显。
- **取代的老写法**：手插 `<br>`、`&nbsp;` 绑定末词、JS 平衡库。
- **最小示例**：
```css
h1,h2,h3{text-wrap:balance} p,li,blockquote{text-wrap:pretty}
```
- **降级/兼容**：`balance`【新近可用】；`pretty`【实验性·默认不用】（Firefox 无）。两者不支持时忽略，退回默认换行，内容仍可读，无需降级代码。
- **坑点**：
  - `balance` 不改变容器宽度，只改行内断点；有背景、边框、阴影的元素上会出现尾部空白，避免使用。

### 精确文字对齐（`text-box`、`text-box-trim`、`text-box-edge`）
- **场景信号**：「按钮文字和图标垂直对不齐」「徽章内边距上下看起来不一样」「标题顶部要和图片顶部齐平」。
- **现代做法**：
  - 对文字元素设 `text-box: trim-both cap alphabetic`，把盒子修剪到大写字母高度与字母基线，消除字体内置行距的“幽灵空间”。
  - 只修剪一侧也必须写出两条边：`text-box: trim-start cap alphabetic`。
  - 适用：徽章/标签、flex/grid 中文字与图标居中、标题与相邻图片顶对齐；不要用于长段正文，也不要全局铺开。
  - 与 `line-height` 配合：修剪只去掉首行前与末行后的留白，行间距仍由 `line-height` 决定。
  - 某些字体或小写对齐场景可改用 `ex`（x 高度）。
- **取代的老写法**：魔法数字负 margin、对每个字体手调 padding。
- **最小示例**：
```css
.badge{padding:10px;text-box:trim-both cap alphabetic}
```
- **降级/兼容**：【实验性·默认不用】（Firefox 无）。不支持时忽略，仅精度略差，无需降级代码。
- **坑点**：`text-box` 不继承，必须直接设在承载文字的元素上（如 `.button-text`，而不是外层 flex 容器）；多行文本只修剪首行和末行。

### 字体回退视觉稳定（`font-size-adjust: from-font`）
- **场景信号**：「网页字体加载后页面抖动」「回退字体看起来比正式字体小/大」。
- **现代做法**：在文字容器上写 `font-size-adjust: from-font`，让回退字体按首选字体的 x 高度比例缩放；全大写标题用 `cap-height from-font`，等宽字体用 `ch-width`；已知比例（如 Verdana 约 0.545）可直接写数值。验证时在开发工具里临时屏蔽网页字体，确认布局不变。
- **取代的老写法**：为每种回退字体手算 `size-adjust`/`ascent-override`/`descent-override`。
- **最小示例**：
```css
.text{font-family:"MyWebFont",Arial,sans-serif;font-size-adjust:from-font}
```
- **降级/兼容**：【新近可用】。不支持时按默认比例渲染，字体切换可能抖动；可退回 `@font-face` 的 `size-adjust`、`ascent-override`、`descent-override` 手工微调（计算更繁琐）。
- **坑点**：`from-font` 取的是首选（第一个可用）字体的比例，回退字体才被缩放。

### 混合字体视觉一致（`font-size-adjust`）
- **场景信号**：「行内代码字体比正文大/小」「主题切换字体后观感不一致」。
- **现代做法**：
  - 嵌套在同一容器里的不同字体：容器设 `font-size-adjust: from-font`，让子元素字体匹配主字体比例。
  - 字体不在父子关系里（如多主题）：给次要主题直接写数值，值为主字体的 x高度/字号（如 `0.51`）。
- **最小示例**：
```css
.theme.alternate{font-family:Times;font-size-adjust:.51}
```
- **降级/兼容**：【新近可用】。必须提供 `@supports not (font-size-adjust: from-font)` 兜底：对备用与嵌套字体族手动设置 `font-size`、`line-height`，并优先选择 x 高度相近的字体。
- **坑点**：数值覆盖用于“基准字体不是祖先”的场景，不要和 `from-font` 混淆。

### 排版通则（`line-height`、`clamp()`、`hyphens`、`overflow-wrap`）
- **场景信号**：「正文排版规范」「响应式字号」「长链接撑破布局」「文字间距放大后被裁切」。
- **现代做法**：
  - `line-height` 用无单位数（如 `1.5`）；字号用 `rem`/`em`，不用 `px`。
  - 含文字的按钮、徽章、标签页、卡片不设固定 `height`/`block-size`，用 `min-block-size`；需承受 WCAG 1.4.12 文字间距（行高 1.5、段后 2em、字距 0.12em、词距 0.16em）而不丢内容。
  - 长 URL 用 `overflow-wrap: break-word`（或 `anywhere`）。
  - 行长：段落 `max-width: 60ch` 约等于 80 个字符（`ch` 是“0”的宽度，比多数字符宽）。
  - 避免 `text-align: justify`；必须用时配 `hyphens: auto`，且要有 `lang` 属性（如 `<html lang="en">`）。`text-align` 用 `start` 以兼容 RTL。
  - 主体阅读内容不用花体；强调用加粗而非全大写；语义强调用 `<em>`/`<strong>`，并克制使用。
  - 支持放大到 200% 不丢内容，320 CSS px 宽度可回流无横向滚动：避免对正文用 `white-space: nowrap` 和固定宽度。
  - 响应式字号：`clamp(2rem, 1rem + 5vw, 4rem)`，最小值与最大值用字体相对单位，最大值不超过最小值的 2.5 倍，保证浏览器缩放仍可放大到 200%（WCAG 1.4.4）；不要单独用 `vw`。
  - `text-wrap: balance`/`pretty` 要有针对性使用，不用 `*`。
- **取代的老写法**：`px` 字号、固定高度按钮、纯 `vw` 字号。
- **降级/兼容**：均为【广泛可用】的基础属性，无需降级。
- **坑点**：`vw` 不随用户缩放增长，所以 `clamp()` 的下限用 `rem` 才能让缩放生效。
