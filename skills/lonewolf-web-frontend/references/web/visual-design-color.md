# 视觉设计（滚动条、颜色、文字排版、遮罩与 HTML-in-Canvas）·滚动条、原生 UI 主题、颜色对比与深色模式

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：高对比度偏好下的滚动条 · 自定义滚动条颜色与粗细 · 浏览器原生 UI 主题化 · 无障碍颜色与强制颜色模式 · 按背景自动选文字色 · 深色模式

---

### 高对比度偏好下的滚动条（`@media (prefers-contrast: more)`、`scrollbar-color`）
- **场景信号**：「用户开了系统高对比度，滚动条要更清晰」「主题滚动条太淡」。
- **现代做法**：
  - 把滑块/轨道色存为自定义属性（如 `--scrollbar-thumb`、`--scrollbar-track`），主规则用 `scrollbar-color: var(--scrollbar-thumb) var(--scrollbar-track)`。
  - 在 `@media (prefers-contrast: more)` 里只改这两个变量，用近黑 vs 近白的强反差。
  - 默认配色本身也要满足滑块/轨道 ≥3:1 的非文本对比。
- **取代的老写法**：为高对比度另写一套 `::-webkit-scrollbar` 规则；用 JS 嗅探对比度。
- **最小示例**：
```css
.scroller{--scrollbar-thumb:#707070;--scrollbar-track:#f1f1f1;
  scrollbar-color:var(--scrollbar-thumb) var(--scrollbar-track)}
@media (prefers-contrast:more){.scroller{--scrollbar-thumb:#000;--scrollbar-track:#fff}}
```
- **降级/兼容**：【新近可用】`scrollbar-color`（Safari 26.2 起）。目标含更老浏览器时，在 `@supports not (scrollbar-color: auto)` 内补 `::-webkit-scrollbar` / `-thumb` / `-track`，并必须给出基础 `width`/`height`（细条约 8px，默认约 12px），否则颜色不渲染；若容器设了 `scrollbar-width: thin`，同一块里重置为 `auto`。颜色走自定义属性，无需重复书写。
- **坑点**：
  - 不要对 `scrollbar-color` 做 transition/animation，WebKit 会闪烁。
  - 计算后的 `scrollbar-width` 非 `auto`，或 `scrollbar-color` 非 `auto`（含继承），都会让该元素的 `::-webkit-scrollbar` 失效。
  - 覆盖式滚动条（macOS 默认）轨道可能透明，滑块要同时对轨道和容器背景都有足够对比。

### 自定义滚动条颜色与粗细（`scrollbar-color`、`scrollbar-width`）
- **场景信号**：「把滚动条改成品牌色」「滚动条细一点」「隐藏滚动条但仍可滚」。
- **现代做法**：
  - 在可滚动容器上设 `scrollbar-color: <滑块> <轨道>`；`scrollbar-width` 取 `auto | thin | none`。
  - 滑块对轨道（及透明轨道时的容器背景）≥3:1。
  - 颜色用两个独立变量，便于降级复用。
- **取代的老写法**：只靠 `::-webkit-scrollbar` 一套私有写法。
- **降级/兼容**：【新近可用】`scrollbar-width`（2024-12 起全浏览器）、`scrollbar-color`（2025-12 起）。降级方案同上一节的 `@supports not` 块。
- **坑点**：`scrollbar-width: none` 会去掉可见滚动入口，必须另有可达的滚动方式；`thin` 的滑块点击目标对部分用户过小，慎用。

### 浏览器原生 UI 主题化（`accent-color`、`color-scheme`、`:user-invalid`、`field-sizing`）
- **场景信号**：「自定义复选框/选择框/输入框样式」「选中文字颜色」「表单校验样式」。
- **现代做法**：先穷尽 CSS 钩子，再考虑重造控件（重造会丢失语义、键盘、输入法、辅助技术支持）。
  - 选中文本用 `::selection`；品牌强调色用 `accent-color`；明暗适配用 `color-scheme`。
  - 校验样式用 `:user-invalid` / `:user-valid`（用户交互后才匹配），不用 `:invalid`/`:valid`；宽选 `input` 时排除滑块：`input:not([type="range"]):user-valid`。
  - 文本框把 `<input>`/`<textarea>` 当普通容器；占位符用 `::placeholder` / `:placeholder-shown`；`field-sizing: content` 让输入框随内容伸缩。
  - 下拉选择用 `<select>` + `appearance: base-select` + `::picker(select)`；行内单选/多选用 `<label>` 包 checkbox/radio，样式挂 `label:has(:checked)`；自绘开关/勾选用 `appearance: none` + `::before/::after`。
  - 文件按钮用 `::file-selector-button`；按钮一律用 `<button>`，不用 `<input type=button|submit|reset>`；滑块用 `appearance: none` 加各引擎的 thumb/track 伪元素。
- **取代的老写法**：JS 驱动的校验类名、div 模拟下拉/复选框、`:invalid` 在页面加载就标红必填项。
- **降级/兼容**：多数是渐进增强，旧浏览器自动退回默认外观，无需 polyfill。
- **坑点**：
  - 不要对正文设 `user-select: none`（破坏复制、翻译、读屏），只限于拖拽手柄、工具条等装饰性文字。
  - `<textarea>` 想禁横向缩放用 `resize: vertical`；不要 `resize: none`，除非另有 `field-sizing: content` 或自定义缩放按钮。
  - 文字对比：常规字 ≥4.5:1，大字（18pt 或 14pt 粗体）≥3:1，非文本相邻色 ≥3:1。

### 无障碍颜色与强制颜色模式（`forced-colors`、`prefers-contrast`、`color-mix()`）
- **场景信号**：「状态不能只靠颜色」「适配 Windows 高对比度」「动态生成浅色/深色变体」。
- **现代做法**：
  - 成功/错误等状态必须配图标或文字，不能只用颜色。
  - 对比度：正文 4.5:1；大字（≥24px，或粗体 ≥18.66px）与图标 3:1；控件边界与状态（输入框边框、勾选、开关滑块、自定义焦点环）3:1。极简风格难以达标时，用柔和渐变或内外阴影软化边界。
  - `prefers-contrast: more` 只用来加强已达标的低对比点缀（淡边框、次要文字），不能拿它修补默认就不达标的配色。
  - 强制颜色模式（`@media (forced-colors: active)`）下浏览器会改写作者颜色，去掉 `box-shadow`/`text-shadow`/渐变，可能去掉 `border-image`，`url()` 背景图不可靠；边界、分隔、状态改用 `outline`/`border` 加系统色关键字（`CanvasText`、`LinkText`、`ButtonText`、`Highlight`、`GrayText`）。
  - `forced-color-adjust: none` 仅用于颜色即信息的元素（语法高亮、取色块）；含文字时同时指定前景与背景，因为透明背景会透出可能深浅不定的系统 `Canvas` 色。
  - 生成色调：先找现成设计 token；必须动态生成时用 `color-mix(in oklab, 色, white/black N%)`。
- **取代的老写法**：只改 oklch/lab 的 L 通道生成浅色（如 `oklab(from var(--primary) 0.9 a b)`）——浏览器尚无色域映射，结果不可预测。
- **最小示例**：
```css
.tint{background:color-mix(in oklab,var(--primary),white 30%)}
```
- **降级/兼容**：【广泛可用】`color-mix()`；可与亮度调整结合（如 `color-mix(in oklab, oklch(from var(--primary) 0.9 c h), white 30%)`），亮度调整幅度不超过 30%。
- **坑点**：与中性色混合时不要用 `in oklch`：Chromium 把低色度（chroma < 0.02）的色相当作无效，解析成 0deg（偏洋红/粉红），出现意外偏色。

### 按背景自动选文字色（`contrast-color()`）
- **场景信号**：「徽章/按钮背景由用户自定义，文字要始终看得清」「主题色可变」。
- **现代做法**：`color: contrast-color(var(--bg))`，参数就是背景色或其自定义属性；背景变量集中定义，各主题与用户自定义色都共用同一变量，文字色自动跟随。结果为黑或白，目标 ≥4.5:1。
- **取代的老写法**：为每个状态、每个主题手写文字色；JS 计算亮度。
- **最小示例**：
```css
.badge{--badge-bg:#e02424;background:var(--badge-bg);color:contrast-color(var(--badge-bg))}
```
- **降级/兼容**：【新近可用】（Chrome/Edge 147、Firefox 146、Safari 26）。背景固定时直接写死对比色；背景可变时按序选择：
  1. 推荐纯 CSS：相对颜色语法在 XYZ-D65 空间按相对亮度 y 判定，`--y: max(0, sign(0.17913 - y)); color: color(from var(--color) xyz-d65 calc(var(--y)*0.9505) var(--y) calc(var(--y)*1.089))`（0.17913 为 WCAG 阈值，0.9505/1.089 为 D65 白点分量）。
  2. `-webkit-text-stroke`，配 `paint-order: stroke fill` 避免字形变细。
  3. 半透明黑色伪元素垫底（文字需单独元素并抬高层级）。
  4. `text-shadow` 轻量增强（可能显脏）。
  5. SVG 滤镜（亮度矩阵 + `feMorphology` + 阈值），文字需包在 `<span>` 里，`color` 设为背景色再套滤镜。
- **坑点**：
  - 只用于前景（文字、边框），不要拿来设 `background-color`。
  - SVG 滤镜若要支持受特定 WebKit 缺陷影响的 Safari，必须内联进 HTML 文档，不能走外部文件或 data URL 引用。

### 深色模式（`color-scheme`、`light-dark()`、`prefers-color-scheme`）
- **场景信号**：「加深色模式」「跟随系统明暗」「滚动条/表单控件在暗色下还是白的」。
- **现代做法**：
  1. `<head>` 放 `<meta name="color-scheme" content="light dark">`，减少首屏白闪（不保证完全消除）。
  2. 在 `:root`/`html` 上设 `color-scheme: light dark`；只设在 `body` 上，根滚动条与画布背景仍是浅色。
  3. 颜色 token 用 `light-dark(亮, 暗)`，原始亮/暗值分别存自定义属性方便重组与降级。
  4. 内置 UI 精调：`accent-color`、`scrollbar-color`、`::placeholder`、`::selection`、`::spelling-error`、`::grammar-error`、`::search-text`、`::target-text`、`::file-selector-button` 都可配 `light-dark()`。
  5. 图片切换：`light-dark(url(a), url(b))`，两个参数必须同类型；一边是颜色另一边是图片时，颜色用 `image(<color>)` 包裹。
  6. JS 读 `matchMedia("(prefers-color-scheme: dark)")` 必须同时监听 `change`。
  7. 局部反色（如代码块）在该元素上单独设 `color-scheme: dark`，并把继承型颜色属性（如 `accent-color`）重新赋值。
  8. 多数站点无需常驻切换开关，默认跟随系统即可。
- **取代的老写法**：为每个组件重复写 `@media (prefers-color-scheme: dark)`；JS 改一堆 class 切色。
- **最小示例**：
```css
:root{color-scheme:light dark;--brand:light-dark(oklch(45% .23 270),oklch(85% .15 210))}
```
- **降级/兼容**：
  - `color-scheme`【广泛可用】，旧浏览器忽略即可。
  - `light-dark()`【新近可用】：先用自定义属性存亮暗值，在 `:root` 内用 `@media (prefers-color-scheme: dark)` 切换变量，再用 `@supports (color: light-dark(white, black))` 覆盖为 `light-dark()`。
  - `light-dark()` 图片值【新近可用】（2026-09 起）：降级用 `image-set()` 开关——`:root` 定义 `--light-type:;`、`--dark-type:type("image/do-not-use")`，暗色媒体查询里对调，两张图分别带对应变量，再用 `@supports` 覆盖为 `light-dark()`；只下载被选中的图。
  - `image()` 尚无原生支持，用单色标渐变 `linear-gradient(blue)`（更广兼容写 `blue 0 100%`）代替。
  - `accent-color`【新近可用】，渐进增强。
- **坑点**：
  - 降级图片开关里激活项必须是空值，不能写 `type("")`，空串会被视为不支持从而丢掉所有候选。
  - `image-set()` 开关不跟随子树上的 `color-scheme`，手动切换主题或子树覆盖时必须同步翻转这两个变量。
  - Safari 的 `accent-color` 对勾/圆点指示色不一定自动选出足够对比，重要组合要在明暗两种模式下实测。
  - iframe：Chrome/Firefox 会让内嵌页的 `prefers-color-scheme` 跟随外层 `color-scheme`，Safari 不会（始终取系统值）。自己控制两端时，经 URL 参数或 `postMessage()` 传递主题，在内页给 `<html>` 设类或 `color-scheme`；只控制内页时，对嵌入方暴露显式主题参数。
  - 有意让亮色主题在系统为暗时略暗、暗色主题在系统为亮时反差更高，可用 `prefers-color-scheme` 分别定义不同色对。

### 广色域与动态范围适配

`@media (dynamic-range: high)` 时换 display-p3 色值（`color(display-p3 ...)`），普通屏保持 sRGB 基线；`@media (color-gamut: p3)` 判色域覆盖。广色域色只作增强层，sRGB 下必须仍达对比度门。兼容断言截至 2026-12-24。
