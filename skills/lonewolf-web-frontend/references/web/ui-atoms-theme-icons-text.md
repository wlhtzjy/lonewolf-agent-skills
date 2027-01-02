# UI 原子组件参考·组件级明暗、图标体系与单行文本溢出

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：组件级明暗主题 · 图标体系 · 单行文本溢出

---

### 组件级明暗主题（`color-scheme` / `light-dark()`）
- **场景信号**：“代码块在亮色页面里始终深色”“预览区/媒体播放器/地图强制亮色”“嵌入内容不支持暗色”。
- **现代做法**：
  - 页面根部先 `color-scheme: light dark`，颜色令牌用 `light-dark()`；组件上直接 `color-scheme: dark`（或 `light`）覆盖子树。需要强制到底用 `color-scheme: only dark`（部分浏览器会自动再适配）。
  - 判断是否真的需要：内置控件/滚动条、`light-dark()` 颜色、后代是否都应随它切换——三者有一个答案是“跟随页面”就别设。普通主按钮（蓝底白字）不算。
  - 组件必须有背景色，否则会混出不可读的文字/背景配对。
  - 该组件可使用与全局暗色不同的配色对（如更浅的深色）。
- **取代的老写法**：为每个组件手写 `prefers-color-scheme` 媒体查询或整套 `.dark` 变量重复定义。
- **最小示例**：
```css
:root { --surface: light-dark(white,#222); --text: light-dark(#111,white);
  color-scheme: light dark; color: var(--text); }
pre, .dark { color-scheme: dark; background: var(--surface); color: var(--text); }
```
- **降级/兼容**：`color-scheme`【广泛可用】，但属渐进增强；`light-dark()`【新近可用】（Chrome 123、Firefox 120、Safari 17.5）。降级：在 `:root` 内用 `prefers-color-scheme: dark` 切换自定义属性（只在根上切，不在组件上切），再用 `@supports (color: light-dark(white, black))` 升级为 `light-dark()`。
- **坑点**：
  - `light-dark()` 在计算值阶段就解析，**可继承的颜色属性**（`color`、`accent-color`、`fill`、`stroke`、`caret-color`、`text-shadow`）只会把已解析的单色传给后代。所以设了 `color-scheme` 的元素要**重新声明**这些继承颜色属性（哪怕同一令牌）；且这类元素上不要对颜色属性用 `inherit`。
  - 设计令牌（如 `--surface`）不要用 `@property` 注册成 `<color>`，否则丢失双值；反过来，想“快照”祖先已解析颜色时才注册为 `<color>`；做颜色动画则用单独注册的属性。
  - `light-dark()` 只支持颜色。
  - iframe：Chrome/Firefox 会让内嵌页的 `prefers-color-scheme` 跟随嵌入处的 `color-scheme`，Safari 不会；自己控制两端时用 URL 参数（`?theme=dark`）或 `postMessage` 传主题，并在内页设 `<html>` 类或 `color-scheme`，不要依赖媒体查询。

---

### 图标体系（CSS 掩码图标引擎 / `<use>` / 内联 SVG）
- **场景信号**：“给按钮加图标并随状态切换”“图标跟随文字颜色”“只有图标的按钮”“SVG sprite 怎么用”“图标要主题化”。
- **现代做法**：
  - 选型：CSS 要决定显示哪个图标（默认/状态/主题）→ CSS 图标引擎（单色用 mask，多色用 background-image）；复用符号且只需着色 → `<use>`（符号内预留 `var(--icon-accent, currentColor)` 之类钩子）；需要任意样式/动画 → 内联 SVG；**不要**用 `<img>` + CSS filter 改色。
  - 少量核心图标内嵌（data URI/内联），大集合用 sprite 或单文件；上千个图标同屏要实测。
  - 引擎三件套：①`@property --icon-start / --icon-end { syntax:"*"; inherits:false }`；②`@container style(--icon-start)` 内给 `::before` 渲染（首句 `--icon-start: inherit` 转发值），`content: "" / var(--icon-style-alt, "")`，`mask: var(--icon-start) no-repeat center / contain`，`background-color: var(--icon-style-color, currentColor)`；③尺寸/颜色/间距/垂直偏移读取可继承的 `--icon-style-*`（带兜底 1em、currentColor、.3em、-.02em）。尾随图标同理用 `--icon-end`、`::after`、`margin-inline-start`。
  - `vertical-align: calc(0.5cap - size/2 + voffset)` 而非 `middle`；`flex: none` 防止 flex 里被压没；`pointer-events: none`；`forced-color-adjust: none` 防强制颜色模式下图标消失。
  - 间距只在有其他内容时加：`:where(:not(.icon, :empty))::before`。
  - 组件默认与状态都写在样式表：`.btn { --icon-start: var(--icon-trash) }`、`[aria-expanded=true] { --icon-start: var(--icon-caret-down) }`；内联 style 只作逃生口。
  - 纯图标控件：元素加 `.icon`，`.icon:empty { --icon-start: var(--icon) }`；名称用 `aria-label` 或 `--icon-style-alt`；独立信息性图标用 `role="img"` + `aria-label`；装饰 SVG 加 `aria-hidden="true"`。
  - 图标对比度对背景 ≥3:1（明暗两套都要）。
- **取代的老写法**：图标字体；为状态切换显示/隐藏两个元素；`<img>`+filter 改色；每个图标一个 class。
- **最小示例**：
```css
@property --icon-start { syntax: "*"; inherits: false; }
@container style(--icon-start) {
  ::before { --icon-start: inherit; content: "" / var(--icon-style-alt, "");
    display: inline-block; inline-size: 1em; block-size: 1em; flex: none;
    background-color: currentColor; mask: var(--icon-start) no-repeat center / contain; }
}
.del { --icon-start: var(--icon-trash); }
```
- **降级/兼容**：`@property`【新近可用】；容器样式查询【新近可用】（Firefox 151、Safari 18）。无样式查询时用类钩子：`:where(.icon-start, .icon:empty)::before { content: image-set(linear-gradient(transparent 0 100%), var(--icon-start)) / var(--icon-style-alt,"") }`，变量未设时 content 无效即自动消失；无 `@property` 时在样式查询内对 `*` 重置 `--icon-start: initial` 防止后代继承。
- **坑点**：
  - 外部 SVG 用根相对 URL 或 data URI：自定义属性里的相对 URL 可能相对“使用处”样式表解析。注册为 `<image>` 并放 `initial-value` 只在 Firefox 正确；必须相对时，语法以 `<url>` 开头（如 `"<url> | <image> | none"`）并把真实 URL 声明在 `:root`；图标过十来个时用 `CSS.registerProperty` 批量注册（全局，不适用于 shadow root）。
  - Safari 有渲染缺陷（图标需交互后才出现）：在 `@supports` 限定 Safari 的条件下、`@layer` 中给 `::before, ::after` 加一个空 `@keyframes` 的 `animation: name 0s`；另有直接覆盖 `--icon-start`（如 hover 换图标）不生效的问题：仅对 Safari 把 `--icon-start` 重新注册为 `inherits: true`，并在层内的样式查询里对 `*` 重置 `initial`。
  - `<use>`：`viewBox` 要放在 `<symbol>`/被引用 svg 上；样式不跨边界，仅继承属性与自定义属性可穿透；外部引用仅同源且跨域静默失败；内联 sprite 的 id 要加命名空间。CSS 属性 `d` 在 Safari 不支持。

---

### 单行文本溢出（省略、渐隐、按需展示全文）
- **场景信号**：“标签/文件名/表格单元格一行放不下”“超长标题省略号，悬停显示全文”“保留文件扩展名”。
- **现代做法**：
  - 原则：完整文本始终留在 DOM（无障碍名称、查找、复制都靠它），只改渲染，绝不在脚本里截字符串。
  - 省略：`white-space: nowrap; overflow: hidden; text-overflow: ellipsis`（用 `hidden` 不用 `clip`，因为后续渐隐与检测依赖其成为滚动容器）。flex/grid 中，截断元素是子项本身则够用；是后代时给子项 `min-inline-size: 0`。表格要 `table-layout: fixed` 并给表格宽度。被裁剪溢出的祖先会剪掉焦点轮廓，条目用 `outline-offset: -2px`。
  - 保留结尾：外层 `display:flex`，可截断部分包进 `<span>`（overflow hidden + ellipsis），结尾（如 `.pdf`）作为其后的纯文本，不留空白。
  - 渐隐结尾：`mask` 同 `references/web/ui-atoms-scroll.md`「可滚动性暗示」的“只遮带”方法，带宽 `calc(var(--truncated) * var(--fade-size))`；`--truncated`（`<integer>`，不继承）由 `animation: truncated linear both; animation-timeline: scroll(self inline)` 的关键帧 `from,to { --truncated: 1 }` 置位——仅在文本溢出时时间线才活动。不要用单一渐变当 mask（会连焦点轮廓一起裁掉）。
  - 短版本替换：同时放长短两份，容器（需包一层 div 作容器，表格单元格本身不能作尺寸容器）用 `@container (inline-size < 6em)` 切换；短版本 `aria-hidden="true"` + `user-select:none`；长版本用视觉隐藏（1px 绝对定位 + `clip-path: inset(50%)`）而非 `display:none`。
  - 按需展示全文：在 `:hover` 与 `:focus-visible`（不能只有 hover）时触发，且仅 `prefers-reduced-motion: no-preference`；触屏无悬停，需另备途径（选中项展开、详情页、别处显示全文）。三种方式：①**框内滚动**（网格/表格/标签条等不能挪位的）：内层 `span` 设 `display:inline-block; margin-inline-start:100%; translate: calc(1px - 100%)`，过渡 2s `ease-in`（慢起快收），并用 `@container style(--truncated: 1)` 限定仅截断时生效，同时 `text-overflow: clip`（RTL 下 translate 取 `calc(100% - 1px)`）；渐隐时同步把 `--fade-size` 过渡到 0；需要匀速时由脚本把 `scrollWidth - clientWidth` 写入 `--scroll-width`，`transition-duration: calc(var(--scroll-width,200) * 10ms)`。②**元素展开**（chip/tag，可改变尺寸）：`min/max-inline-size` + `interpolate-size: allow-keywords`，悬停时 `max-inline-size: max-content`，过渡 .3s。③**tooltip**（含额外信息或文本极长）：tooltip 只重复标签则 `aria-hidden`，含额外信息则保留并把重复部分单独隐藏；不要只靠 `title`。
  - 检测是否被截断：CSS 用上述自身滚动时间线置位；JS 用 `ResizeObserver` 比较 `scrollWidth > clientWidth`（文本变化时需再手动检查，因为它只响应尺寸变化）。
- **取代的老写法**：JS 截串加“…”；仅 `title` 提示；用 scroll-state 的 `scrollable` 检测截断（规范排除 `overflow:hidden` 容器，可能失效）。
- **最小示例**：
```html
<span class="filename"><span>quarterly-report-final-v2</span>.pdf</span>
```
```css
.filename { display: flex; white-space: nowrap; }
.filename > span { overflow: hidden; text-overflow: ellipsis; }
```
- **降级/兼容**：滚动驱动动画【新近可用】；无支持则渐隐/提示/展开均不出现。降级：`ResizeObserver` 给元素加 `.truncated`，CSS 写 `.label.truncated { --truncated: 1 }`。容器样式查询【新近可用】：无则用 `.label.truncated > span` 选择器复制同样规则（该 class 设置不要用 `CSS.supports` 包住，因为 at-rule 无法特性检测）。`interpolate-size`【实验性·默认不用】（仅 Chromium）：回退为过渡到略大于最长文本的具体长度（如 `--expanded-max-inline-size: 20rem`，过大会让过渡看起来被截短）。容器查询、mask 【广泛可用】。
- **坑点**：声明 `animation` 会替换整条列表，检测动画要并入其他动画；关键帧里只放标志位，由派生值驱动带宽，否则 `--fade-size` 的过渡在部分浏览器不生效；回弹时文本瞬间复位，因此 transition 只写在悬停态。
