# 视觉设计（滚动条、颜色、文字排版、遮罩与 HTML-in-Canvas）·阴影/混合/渐变与遮罩镂空

覆盖：视觉效果：阴影、混合、渐变插值与 CSS 图案 · 复杂自由形状遮罩 · 形状镂空与缺口 · 纹理遮罩 · 内容截断渐隐与付费墙模糊

---

### 视觉效果：阴影、混合、渐变插值与 CSS 图案（`color-mix()`、渐变、`drop-shadow()`）
- **场景信号**：「做条纹/棋盘/圆点/饼图」「更自然的投影」「渐变中间发灰」。
- **现代做法**：
  - 深度：叠加多层阴影得到柔和景深；非矩形或透明 PNG 用 `filter: drop-shadow()` 而非 `box-shadow`；光照叠加用 `mix-blend-mode` / `background-blend-mode`，并以 `isolation: isolate` 限制范围。
  - 插值空间：渐变与 `color-mix()` 显式写 `in oklab`（默认首选，尤其混中性色）；两个饱和异色间的渐变想保持彩度用 `in oklch`（更易出色域）；不要用 `in srgb`，除非有特殊理由（如取色器）。透明度渐隐和中性色混合避免 `oklch`（Chromium 缺陷导致偏红粉）。
  - 图案用渐变硬停点实现，位置写 `0` 即可自动修正：
    - 竖条纹：`linear-gradient(to right, c1 50%, c2 0) 0 / 2em`
    - 斜条纹：`repeating-linear-gradient(-45deg, c1 0 1em, c2 0 2em)`
    - 棋盘：`repeating-conic-gradient(c1 0 25%, c2 0 50%) 0 / 2em 2em`
    - 圆点：两层 `radial-gradient(circle, c1 r, transparent calc(r + 1px))`，第二层偏移 `(d, d)`，`background-size` 为 `2d`；对角间距为 `d` 乘以 √2
    - 饼图：`conic-gradient(c1 var(--p), transparent 0) c2`，配 `border-radius: 50%` 与 `aspect-ratio: 1`
  - 无障碍：渐变图表不暴露给辅助技术，必须配可见百分比文字、可访问标签，或多段数据用 `<table>`/`<dl>`；渐变/图案上的文字与图标要对每个色标都达标（文字 4.5:1，大字与图标 3:1）。
- **取代的老写法**：为简单图案引入 SVG/位图；`in srgb` 默认插值。
- **降级/兼容**：渐变插值空间在 2024 前的浏览器不支持。降级写法：`:root` 里 `--in-oklab:;`，用 `@supports (background: linear-gradient(in oklab, white, black))` 把它设成 `in oklab`，使用处写 `linear-gradient(to bottom var(--in-oklab), a, b)`。`color-mix()` 不需要这个技巧，支持它就支持其 `in <空间>` 参数。
- **坑点**：用此变量技巧时，渐变前导部分必须始终非空（如保留 `to bottom`），否则旧浏览器里是语法错误。

### 复杂自由形状遮罩（`mask-image`、`mask-type`）
- **场景信号**：「把图片裁成笔刷/有机形状」「带柔边的异形裁切」。
- **现代做法**：
  - 用 `mask-image` 加透明 PNG/SVG/渐变，不透明处显示、透明处隐藏，支持半透明柔边，比 `clip-path` 更适合有机形状；同时设 `mask-size: cover`、`mask-repeat: no-repeat`。
  - 引用页面内联 SVG `<mask>`：`maskContentUnits="objectBoundingBox"` 让坐标按 0–1 比例随元素缩放；`mask-image: url(#id)`。
  - 内联 SVG `<mask>` 默认按亮度（白显示、黑隐藏、灰半透明）；要按 alpha，写 `mask-type: alpha`（CSS 或 `<mask>` 属性）。
- **取代的老写法**：用 `clip-path` 硬凑自由曲线；预先烘焙裁好的位图。
- **最小示例**：
```css
.shaped{-webkit-mask:url(mask.svg) center/cover no-repeat;mask:url(mask.svg) center/cover no-repeat}
```
- **降级/兼容**：【广泛可用】。同时写 `-webkit-` 前缀。不支持时元素显示为普通矩形，保证内容仍可读；可选 `@supports (not (mask-image: url(x))) and (not (-webkit-mask-image: url(x)))` 里退到 `clip-path: inset(5% round 15px)`。
- **坑点**：遮罩会裁掉文字，含正文的元素不要直接加异形遮罩（见下一节）。

### 形状镂空与缺口（`mask-image` + SVG mask / 渐变）
- **场景信号**：「卡片侧边凹进去一块」「优惠券半圆缺口」「头像做成不规则形」。
- **现代做法**：按内容选策略——
  - 图片、图标、装饰：直接对元素套 SVG 遮罩（`objectBoundingBox`）。
  - 带文字的卡片：文字容器 `.card-body` 保持不加遮罩，旁边放一个空的装饰 `div`（`.card-accent`）加遮罩，二者同色背景拼成一体；投影写在父级用 `filter: drop-shadow()`，让整体轮廓带影。
  - 简单几何缺口：单个渐变做遮罩，如 `radial-gradient(circle at 50% 0%, transparent 20px, black 21px)`；顶部留足 padding 避开缺口。
  - SVG 遮罩里白色显示、黑色挖空；挖空路径越过边缘（如延伸到 `x=1.1`）以避免亚像素缝线。
- **取代的老写法**：对整张含文字的卡片套遮罩；伪元素叠色块假装缺口。
- **降级/兼容**：【广泛可用】，同时写 `-webkit-mask-image` 前缀。不支持时装饰块退化为同色矩形，整体仍是干净的矩形卡片，文字不受影响。
- **坑点**：遮罩会裁剪文字，含文字的元素不要直接遮罩；两块背景色必须一致才无缝。

### 纹理遮罩（`mask-image` 重复纹理、`mask-mode`）
- **场景信号**：「做磨损/做旧/颗粒/纸张质感」「让内容本身看起来有纹理」。
- **现代做法**：
  - 重复位图遮罩：`mask-image: url(...)` + `mask-repeat: repeat` + `mask-size: 300px`（控制纹理尺度），同时写 `-webkit-` 前缀。
  - 几何图案可用渐变做遮罩（如四层 `linear-gradient` 棋盘，`mask-size: 20px 20px` 加 `mask-position` 偏移）。
  - `mask-mode` 默认 `match-source`：内联 SVG `<mask>` 按亮度（白显黑隐灰半透），图片文件与渐变按 alpha（不透明显示、透明隐藏）；可用 `mask-mode: luminance|alpha` 显式覆盖。
- **取代的老写法**：在内容上叠一层纹理图片（只改变观感，不改变内容透明度）。
- **降级/兼容**：【广泛可用】。不支持时显示干净纯色；可在 `@supports (not (mask-image: url(x))) and (not (-webkit-mask-image: url(x)))` 中用背景图近似，但它不会改变内容透明度。
- **坑点**：遮罩后的内容在无纹理时也要保持可读。

### 内容截断渐隐与付费墙模糊（`mask-image` 渐变、`backdrop-filter`、`lh`）
- **场景信号**：「文章预览末尾渐隐」「付费内容能看到有字但读不清」。
- **现代做法**：
  - 渐隐用遮罩渐变而非半透明覆盖层：`mask-image: linear-gradient(to top, transparent, black 3lh)`；渐隐长度用行数单位 `lh`，不用百分比（百分比随内容增长，长摘录会大面积变淡）。
  - CSS 截断摘录：`max-block-size` + `overflow: clip`（不要变成滚动容器）；竖排书写模式渐变方向沿块方向（`vertical-rl` 用 `to left`，`vertical-lr` 用 `to right`），用 CSS 变量保存方向，不要重复整段渐变。
  - 内容“继续在别处”用渐隐；付费墙在渐隐之上再加模糊。
  - 模糊：在被渐隐元素的父级放 `::after`，带 `backdrop-filter: blur(var(--blur))`，自身再套渐变遮罩让模糊逐渐出现；伪元素在内联两侧和末端各向外延伸至少 2 倍模糊半径（`backdrop-filter` 只在元素内部绘制，不延伸会出现直线切边）。
  - 渐隐必须先于模糊开始（如渐隐 9lh、模糊 5lh）；模糊半径要小（如 0.1em），否则会透出清晰文字的鬼影。
  - 想让模糊半径沿末端逐级增大：叠 4–6 个覆盖层，各带更大半径（如 1/2/4/8px）与相互重叠的遮罩带；每级一个元素、一次合成，不要用 SVG 滤镜（`backdrop-filter: url()`）。
  - 行动按钮（如订阅）放在遮罩元素之后，不要放进去。
  - 滚动容器提示还有更多内容、仅需省略号的几行文字、单行溢出，各有专门方案，不要套用本做法。
- **取代的老写法**：白色渐变半透明覆盖层（限制背景与交互）。
- **降级/兼容**：遮罩、`lh` 单位【广泛可用】，无需降级，也不要加 `-webkit-mask-image`；`backdrop-filter`【新近可用】，不支持时只渐隐不模糊。
- **坑点**：
  - 遮罩/模糊只改变绘制，内容仍在 DOM、无障碍树、查找、复制中。渐隐区内不要留链接或控件（仍可聚焦但看不清）。
  - 在被遮罩元素内部的 `backdrop-filter` 不会模糊其自身文字，伪元素必须放在父级。
  - Safari 与 Firefox 的 `backdrop-filter` 不支持 SVG 滤镜引用，SVG 模糊在那里完全不生效。
