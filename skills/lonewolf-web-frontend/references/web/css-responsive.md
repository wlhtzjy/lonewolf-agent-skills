# CSS 现代写法参考（布局、响应式、选择器、条件与动画）·@function、响应式总则与容器/样式查询

覆盖：用 CSS 函数消除重复 · 响应式设计总则 · 选择器与 at-rule 条件的组合 · 尺寸感知组件 · 校验失败时给整个表单组着色 · 按使用场景切换组件变体

---

### 用 CSS 函数消除重复（`@function`）
- **场景信号**：「渐变/网格模板在多处重复」「想要带参数的 CSS 复用」。
- **现代做法**：`@function --name(--a <color>, --angle: 98deg) returns <image> { result: … }`；参数与函数名以 `--` 开头，冒号给默认值，可用 `<类型>` 或 `type(<number> | <percentage>)` 约束；函数内可用 `@media`/容器查询，结果按层叠取**最后匹配**的 `result`，所以默认值要写在最前；不依赖用户输入/环境的函数优先交给预处理器。
- **取代的老写法**：复制粘贴渐变和模板；为此引入 JS。
- **最小示例**：
```css
@function --grid-template(--n <number>) {
  result: 1fr;
  @media (min-width: 800px) { result: repeat(var(--n), 1fr); }
}
main { grid-template-columns: 1fr; grid-template-columns: --grid-template(2); }
```
- **降级/兼容**：【实验性·默认不用，Chromium 139+ 独有】。不支持时整条声明无效，所以必须先写普通值后备；必须跨浏览器时用 Sass 等预处理器。
- **坑点**：`result` 不会“首次返回”；不要对简单键值对过度封装。

### 响应式设计总则（容器查询、动态视口、流式字号）
- **场景信号**：「移动端地址栏导致 100vh 抖动」「图片加载时页面跳动」「字号随屏幕缩放」。
- **现代做法**：组件级自适应用 `@container`；整屏高宽用 `dvh`/`dvw` 代替 `vh`/`vw`；媒体元素设 `aspect-ratio` 预留空间防 CLS；字号用 `clamp(2rem, 1rem + 5vw, 4rem)`，混合 rem 与视口单位，最大值不超过最小值 2.5 倍，才能在浏览器缩放到 500% 时仍能放大文字到 200%（WCAG 1.4.4）。
- **取代的老写法**：单独 `font-size: 5vw`；`100vh` 全屏；断点堆砌。
- **降级/兼容**：【广泛可用】。
- **坑点**：视口单位不随用户缩放增长，只有最小值超过视口项后文本才会变大，故需 font-relative 的下限。

### 选择器与 at-rule 条件的组合（自定义属性 + 样式查询）
- **场景信号**：「`prefers-color-scheme: dark` 与 `.dark` 类要同时触发同一套样式」「媒体查询 + 选择器的规则被迫写两遍」。
- **现代做法**：1) 在 `:root` 把组合条件的结果存进自定义属性（默认 `--color-scheme: light`；`@media (prefers-color-scheme: dark)` 与 `:has(> head > meta[name="color-scheme"][content="dark"])` 内改为 `dark`，`light` 同理）；2) 业务规则只用 `@container style(--color-scheme: dark)` / `@container not style(--color-scheme: dark)`；3) 可选的 `.if-dark`/`.if-light` 工具类用 `not style(...)` 门控，写 `display:none !important`。
- **取代的老写法**：为每个条件分支复制整套规则。
- **降级/兼容**：【新近可用】。关键分支必须全状态可用时，放弃该技巧，保留重复规则；非关键分支则把默认样式写在 `@container` 之外，仅用样式查询做覆盖。
- **坑点**：自定义属性必须设在被匹配规则的**祖先**上；`!important` 工具类因不知道显示时的 `display` 值，只能用“不满足就隐藏”的反向写法。

### 尺寸感知组件（`@container` 尺寸查询）
- **场景信号**：「同一张卡片放侧栏和主区要不同布局」「空间够才显示详情」。
- **现代做法**：先给被测量的祖先 `container-type: inline-size`（必须，否则查询不生效）；默认写窄布局（竖排），`@container (min-width: 400px)` 切横排，`@container (min-width: 600px)` 显示额外详情。
- **取代的老写法**：为每个页面位置写媒体查询。
- **降级/兼容**：【广泛可用】。后备：默认安全的竖排布局，用 `@media (min-width: 600px)` 做近似增强，并在 `@supports (container-type: inline-size)` 内把媒体查询的覆盖复位，交给容器查询。
- **坑点**：`container-type: size` 需显式宽高；容器自身不能被自己的查询设样式。

### 校验失败时给整个表单组着色（`:has(:user-invalid)`）
- **场景信号**：「某字段无效时整个卡片边框变红、标题加图标」「不要一进页面就报错」。
- **现代做法**：`.card-section:has(:user-invalid)` 改边框/背景，图标用 `content: "⚠️" / "Error"`（带替代文本）；锚定到字段组而非 `body`。父级着色只是强调，每个字段仍需自己的可见错误文字。
- **取代的老写法**：JS 在失焦时给父级切 `.has-error`；`:invalid`（首次渲染即命中）。
- **降级/兼容**：`:user-invalid`【广泛可用】，`:has()`【广泛可用】。旧环境后备：`CSS.supports('selector(:user-invalid)')` 为假时脚本维护交互状态（用 `WeakMap` 记录“已交互+已失焦”，在 `input`/`change`/`blur`/`invalid`（捕获）/`reset` 中调用 `validity.valid`，切 `.user-invalid-fallback`）；`:has()` 不支持时再给 `.card-section` 切 `.has-error-fallback`，判断用 `:is(:user-invalid, .user-invalid-fallback)`（浏览器可能支持前者而不支持 `:has()`）。
- **坑点（无障碍）**：
  - 原生 `:user-invalid` 不会同步 ARIA；用脚本把 `aria-invalid` 初始设为 `"false"`（Firefox/Safari 会在加载时就把空必填项暴露为无效，Chromium 需显式 `"true"` 才暴露），失效时设 `"true"`，不覆盖服务端设置的值。
  - 错误文案的 `id` 放在字段 `data-error`，仅在显示期间由脚本写入 `aria-describedby`，不要在标记里直接引用（即便隐藏也会被朗读）。
  - 失焦/变更时的错误用页面唯一一个 `aria-live="polite"` 区域延迟约 500ms 播报；不要给每个错误元素设 live region；提交失败后把焦点移到第一个无效字段。
  - `invalid` 事件不冒泡，需用捕获阶段；`reset` 后需延后一拍重新同步；视觉隐藏用 `.visually-hidden`（`clip-path: inset(50%)` + 1px 尺寸），不要 `display:none`。

### 按使用场景切换组件变体（样式查询语义标记）
- **场景信号**：「出现在推广区的按钮自动变实心、卡片显示角标」「组件不想知道父级叫什么」。
- **现代做法**：在上下文元素上设语义标记（`.featured { --surface: featured }`，也可 `main { --surface: featured }`）；组件用 `@container style(--surface: featured)` 切换渲染/布局/变体；不设 `container-type`。样式查询能穿透 Shadow DOM，且生产方与响应方互不引用。
- **取代的老写法**：`.featured .button` 之类让选择器同时编码两端关系。
- **选型**：固定一次性关系→后代选择器；按可用空间→尺寸查询；语义状态且两端会独立演化→样式查询；整体密度/主题等令牌级变化→参见“设计令牌响应式变化”小节（`references/web/css-layout.md`）。
- **降级/兼容**：【新近可用】。先写基于 `:where(.featured) .button` 的选择器默认样式，再在样式查询里写同特异性覆盖（后者靠源码顺序胜出）。
- **坑点**：样式查询不能匹配设定属性的元素自身，只匹配后代；选择器后备会把组件耦合到 class 名与 DOM 位置，样式查询普及后应移除。

### 刷新能力与脚本可用性媒体特性

- `@media (update: none|slow|fast)`：打印、墨水屏等慢/无刷新设备（slow/none）关动画与过渡，减动效不只靠 prefers-reduced-motion，还看刷新率维度。
- `@media (scripting: none|initial-only|enabled)`：按 JS 可用性调样式——无 JS 时展开被脚本控制的隐藏内容；initial-only 对应仅首渲有脚本（SSR 后不交互）场景。渐进增强的样式层开关。

兼容断言截至 2026-12-24，以当期官方文档为准。

### 国际化设计清单

- `hreflang`（a/link 专用，标目标页语言）与 `lang`（标本段语言）分工；页内语言切换的每段逐段标 lang，读屏发音与断词靠它。
- 长单词语言别做窄栏；开 `hyphens: auto` 必须配正确 lang。
- line-height 给变音符号留量，标题紧行高在多语言下先验。
- webfont 核查字符覆盖（目标语言字形缺失会回退成另一字体，版式先崩）。
- 图片里不放文字，否则每语言重做图；文字用 CSS 叠加。
