# UI 组件现代做法·手风琴、卡片与轮播

覆盖：手风琴 · 卡片 · 轮播

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 手风琴（`details` / `name` / `::details-content`）
- **场景信号**：“FAQ 折叠面板”“点击展开/收起”“一次只展开一项”“全部展开按钮”。
- **现代做法**：
  - 相邻 `<details><summary>` 即手风琴；独立板块外层用带名称的 `section`（`aria-labelledby` 指向标题），没有可见标题就用 `aria-label`。小手风琴别逐个套 landmark/region。
  - 互斥：给同组 `details` 写相同 `name`（页面内别复用该名字）。但尽量避免互斥——用户常要对照多项，且内容位移会伤害放大镜用户。
  - 必须常开一项：对 `[open] > summary` 的 click `preventDefault()`，并在 `toggle`（捕获）里同步 `aria-disabled`；disabled 的 summary 仍保持可聚焦，只去掉 hover/pointer 样式（用 `:where(:not([aria-disabled="true"]))` 避免抬高优先级）。
  - 全部展开/收起：一个 `button[command="--toggle-all"][commandfor=容器id]` + `aria-expanded`；只有所有项都打开才算 expanded；`toggle` 事件里反推按钮状态。
  - 自绘箭头：`summary { list-style: none }`，用 `::before` + mask 图标，靠 `rotate` 切换（RTL 反向），图标紧贴文字前面而不是推到最右。
  - 滑动动画：`details::details-content { interpolate-size: allow-keywords; overflow: clip; contain: layout }`，未打开时 `block-size: 0`，transition 含 `block-size, content-visibility, display` 并 `allow-discrete`。
  - 要排除页内查找：未打开时 `::details-content { display: none }`，并在 `[open]::details-content` 的 `@starting-style` 里写 `block-size: 0`。
  - 每项需要独立标题（长 FAQ/参考页）才用自定义手风琴：`<h3><button command="--toggle" aria-expanded>`，内容用 `hidden="until-found"`，并监听 `beforematch` 把触发器 `aria-expanded` 置 true；`aria-controls` 无收益可省。
- **取代的老写法**：div+JS 切换 class 的折叠；手写箭头键/roving tabindex；max-height 动画。
- **最小示例**：
```html
<section aria-labelledby="h"><h2 id="h">常见问题</h2>
  <details name="q"><summary>如何退款？</summary>…</details>
  <details name="q"><summary>多久到账？</summary>…</details>
</section>
```
- **降级/兼容**：`details[name]`【新近可用】，不支持时多项同时开仍可用；若必须互斥，检测 `Object.hasOwn(HTMLDetailsElement.prototype,"name")` 为假时在 `toggle` 捕获里手动关闭同名项。`::details-content`【新近可用】；`interpolate-size`【实验性·默认不用】（仅 Chromium），无则瞬间开合，不需降级。invoker commands【新近可用】，不支持则用 click 监听跑同一循环。`hidden="until-found"`【实验性·默认不用】（Safari 无），退化为普通 hidden，仍可用但搜不到。
- **坑点**：
  - 不要把标题放进 `summary`：JAWS/TalkBack 把 summary 当按钮并丢掉内部标题。
  - 不要给手风琴加方向键/Home/End：方向键要留给内容滚动。
  - `::details-content` 关闭态是 `content-visibility: hidden` 而非 `display:none`，所以可被查找、可动画。
  - 展开动画里内容有外边距时要 `contain: layout`，否则抖动。

### 卡片（`article` / 拉伸链接 / `subgrid`）
- **场景信号**：“商品/文章卡片”“整张卡片可点击”“选择式卡片（套餐）”“卡片网格对齐”。
- **现代做法**：
  - 根元素用 `<article>`。整卡单一去向且无其它交互元素时，才可用一个 `<a>` 包住 `<article>`（可访问名=全部文字，内容要短）。独立操作保持独立的原生链接/按钮。
  - 区域最多四块，按此源码顺序，且是卡片直接子元素、不加 `.card__body` 之类包装：媒体（`img/picture/video/svg`，只有任意 hero 才加 `.media`）→ 标题区（单独标题；有副标题用 `hgroup`，有署名/徽章用 `header`；主链接放在标题里）→ 内容（单个 `p/ul/dl` 直接用，多个元素才包一个 `div`）→ `<footer>` 操作。不得用 CSS `order` 违背源码顺序。
  - “阅读更多”可与标题链接同 URL，但用视觉隐藏文本补全可访问名（`Read more<span> about …</span>`），且名称以可见文本开头；不要再加其它重复标题 URL 的页脚链接。
  - 定宽比媒体：`aspect-ratio` + `object-fit: cover` 写在 `img/video` 自身。
  - 响应式依据卡片自身宽度：卡片设 `container-type: inline-size`，写 `@container`；窄时纵向按源码堆叠，宽时仅对有媒体的卡片 `.card:has(> img)` 才拆出侧栏列，无媒体卡片任何宽度都保持单列、不留空列。
  - 网格内对齐：每张卡片跨 4 条共享行轨道（媒体/标题/内容/页脚）用 `subgrid`，按元素选择器放置，缺失区域留空轨道。
  - 整卡可点但含其它交互：仅给**一个**标题链接加 `.card-link`，用 `::after { content:""; position:absolute; inset:0 }` 拉伸，卡片 `:has(a.card-link)` 设 `position: relative`；其它 `a:not(.card-link), button, input` 设 `position: relative; z-index: 1`。不要给整个容器加 z-index。悬停/焦点样式画在卡片上（`:has(a.card-link:focus-visible)`），链接自身 `outline: none`。点击是动作而非导航则用 `<button>`。
  - 选择卡片：`<label class="card">` 直接含 checkbox/radio；用 `:has(> :checked)` 改边框**颜色**（默认透明边框占位），不改 border-width/padding/font-weight，避免布局跳动。控件若视觉隐藏，须保持可聚焦/在无障碍树里（不用 `display:none`），并补一个不影响布局的非颜色指示（对勾或更粗 outline）。下拉里的卡片式选项用 `select` + `appearance: base-select`，别用 div 重造。
- **取代的老写法**：`onclick` 的 div 卡片；整卡包 `<a>` 内再嵌按钮；wrapper 套 wrapper。
- **降级/兼容**：`:has()`【广泛可用】、`subgrid`【广泛可用】；base-select【实验性·默认不用】需另备降级。
- **坑点**：给多个链接都加拉伸会让最后一个吞掉整卡；`<a>` 包卡片内嵌交互元素属非法嵌套。

### 轮播（`scroll-snap` + 手写按钮）
- **场景信号**：“图片轮播”“左右滑动的产品列表”“带圆点的幻灯片”“无限循环轮播”。
- **现代做法**：
  - 滚动本身用原生：轨道 `overflow-x: auto; scroll-snap-type: x mandatory`（mandatory 才能让“滚动停稳后播报”可靠），子项 `scroll-snap-align: center`；只对滚动轴设 `overscroll-behavior-x: contain`（不要用简写，会让另一轴也被截住导致页面无法滚动）。竖向轮播换块轴。
  - 控件一律用 HTML `<button>`（上/下一张、每张一个标记按钮）；**暂不用** `::scroll-button()`/`::scroll-marker`。
  - 语义：容器 `aria-roledescription="carousel"` + 名称；每张 `role="group" aria-roledescription="slide" aria-label="2 of 4"`（序号是原始序列位置，循环停靠时不重编号）；轨道 `tabindex="0"`；视觉隐藏的 `role="status" aria-live="polite"` 在**滚动停稳后**播报 “Slide N of M”，初始加载与补偿滚动保持静默。
  - 目标尺寸≥24×24 CSS px（用 padding/伪元素/透明边框放大点击区，`background-clip: padding-box`，别靠大间距）；非文本对比 3:1；当前标记不能只靠颜色（加轮廓或更大尺寸）；`touch-action: manipulation`；`scroll-behavior: smooth` 只放在 no-preference 内。
  - 上/下一张按钮：找当前张（按滚动位置，沿滚动轴），用 `track.scrollBy()` 滚到相邻张的吸附位（视觉顺序）；不要按固定视口宽度滚、不要自己维护会漂移的 index、`scrollIntoView` 要限制不滚动页面。按钮放在轨道前（DOM 序）。按钮 disabled 导致丢焦点时，把焦点转给对侧按钮。
  - 激活标记实时更新：`scroll` 监听用 rAF 节流算最近张并设 `aria-current="true"`，点击时立即用“待定目标”更新；有待定目标时跳过监听（Safari 脚本平滑滚动期间每帧重算会卡顿）；其余状态（按钮禁用、停靠、播报）在 `scrollend` 单一处理器里完成；连点时基于待定目标累加；忽略晚到的 `scrollend`，以及与刚请求的目标位置相同的“陈旧”停稳。
  - 循环（≥3 张，不克隆不移动 DOM）：用 CSS `order` 把端点张“停靠”到当前张旁。轨道上维护 `--current`（不要在 CSS 给默认值，未定义时 order 回落 0，无 JS 也从第一张开始）。首张 `order: clamp(0, var(--current) - (sibling-count() - 3), 1)`，末张 `order: calc(-1 * clamp(0, 2 - var(--current), 1))`；只给首末张设 order。改变停靠时：先测当前张偏移 → 改 `--current` → 同一任务内即时 `scrollBy` 差值补偿；期间 `scroll-snap-type: none`，并锁住滚动轴 overflow（`hidden`），**延后两帧**再恢复（iOS Safari 否则闪一帧；立即恢复会破坏循环）。点击非当前张的标记前先把 `--current` 设为 `initial`（回到 DOM 序再滚，否则会反向绕近路），此步不加 overflow 锁（Safari 在锁定轨道上不启动后续滚动）；途中收到的上/下一张点击先缓存，停靠完成后重放。有 `prefers-reduced-motion` 时补偿滚动仍是即时的。
- **取代的老写法**：靠 `transform: translateX` 的 JS 滑动轮播；克隆首尾节点做无限循环；定时器自动播放。
- **降级/兼容**：scroll snap【广泛可用】；`scrollend`【新近可用】，无则 debounce 的 `scroll`；`scrollsnapchange`【实验性·默认不用】，别依赖，用停稳跟踪；`overscroll-behavior`【新近可用】（Safari 无）是纯增强；`sibling-count()`【新近可用】——不支持时在 `!CSS.supports("order: sibling-count()")` 下由脚本设 `--children-count`，CSS 写 `var(--children-count, sibling-count())`（内容动态则 MutationObserver 更新），不要把停靠规则包进 `@supports`。滚动驱动的切片特效【新近可用】仅作增强并放在 no-preference 内。
- **坑点**：滚动进行中重排/重滚会取消该滚动；初始同步不要触发播报；脚本放进 `<script type="module">` 以确保文档已解析。
