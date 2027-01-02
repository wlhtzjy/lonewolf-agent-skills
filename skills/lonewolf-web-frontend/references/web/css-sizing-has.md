# CSS 现代写法参考（布局、响应式、选择器、条件与动画）·内在尺寸、@supports 与 :has()

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：向内在尺寸做动画 · 对内在尺寸做数学运算 · 按 at-rule 是否受支持有条件地应用样式 · 用 :has() 按子元素状态给容器换样式 · 按内容有无切换组件布局

---

### 向内在尺寸做动画（`interpolate-size` / `calc-size()`）
- **场景信号**：「展开/收起面板从 0 到自然高度」「手风琴动画」「hover 时宽度随内容撑开」「别再用 max-height 技巧」。
- **现代做法**：
  - 在 `:root` 写 `interpolate-size: allow-keywords`（默认只允许数值插值，不写则不会动）。
  - 目标元素给 `transition: block-size .4s`，状态切换时把 `block-size` 改成 `auto`/`min-content`/`max-content`/`fit-content`（flex-basis 可用 `content`）。
  - 需要对内在尺寸做加减时用 `calc-size(basis, size + 20px)`；`calc-size()` 自带插值开关，无需再声明 `interpolate-size`。
  - 向内在尺寸收起到 0 时同时做无障碍同步：关闭态加 `visibility: hidden`，并把 `visibility` 放进 transition；触发按钮同步 `aria-expanded`；若收起后需彻底移除，监听 `getAnimations()` 中 `CSSTransition` 的 `finished` 后再设 `hidden`。
  - 必须加 `@media (prefers-reduced-motion: reduce)` 关闭或改为淡入。
- **取代的老写法**：`max-height: 999px` 过渡；JS 测量 `scrollHeight` 再写内联高度。
- **最小示例**：
```css
:root { interpolate-size: allow-keywords; }
.panel { block-size: 0; overflow: hidden; visibility: hidden;
  transition: block-size .3s, visibility .3s; }
.panel.open { block-size: auto; visibility: visible; }
@media (prefers-reduced-motion: reduce) { .panel { transition: none; } }
```
- **降级/兼容**：【新近可用·仅 Chromium 系 129+】Firefox/Safari 不支持。不支持时直接瞬跳，可接受；不要为此写 JS 测量动画。`calc-size()` 不被识别时整条声明作废，所以必须先写一条普通关键字声明作后备。
- **坑点**：两个不同关键字之间不能互相过渡（`min-content`→`max-content` 无效），一端必须是长度或百分比；`calc-size()` 内不能混用多种内在关键字；动画尺寸属性会触发布局，仅用于确有必要的元素。

### 对内在尺寸做数学运算（`calc-size()`）
- **场景信号**：「宽度=内容宽度+2rem」「内容宽但不超过某上限」「按 fit-content 再加约束」。
- **现代做法**：
  - 只有需要对内在尺寸做运算/约束时才用 `calc-size()`；单纯 0→auto 动画用 `interpolate-size`。
  - 第一参数是基准：`auto`/`min-content`/`max-content`/`fit-content`/`any`/嵌套 `calc-size()`/具体长度；`content` 只在 `flex-basis` 中有效。
  - 第二参数用关键字 `size` 引用基准值，可套 `clamp()`/`min()`/`max()`/`round()`；`size` 不能出现在第一参数里；省略 `size` 则结果与基准无关。
  - 先写后备关键字，再写 `calc-size()`；优先用逻辑属性 `inline-size`/`block-size`。
- **取代的老写法**：JS 读取内容宽度再算；`max-content` 加固定 padding 的硬编码。
- **最小示例**：
```css
.box {
  inline-size: fit-content;
  inline-size: calc-size(fit-content, min(size + var(--extra), var(--max)));
}
```
- **降级/兼容**：【新近可用·仅 Chromium 系 129+】检测：`@supports (inline-size: calc-size(auto, size + 0px))`，JS 用 `CSS.supports('inline-size','calc-size(auto, size + 0px)')`。
- **坑点**：计算式里的百分比相对**容器**而非 `size`（`size + 10%` 加的是父级宽度的 10%）；折叠到 0 的内容仍可被读屏和 Tab 聚焦，需配合 `visibility`；大面积尺寸动画对前庭障碍用户有干扰，减弱动效时改为瞬时变尺寸+淡入。

### 按 at-rule 是否受支持有条件地应用样式（`@supports at-rule()`）
- **场景信号**：「浏览器支持 @property 才加这段」「检测是否支持 @function/style query/@starting-style」。
- **现代做法**：
  - 支持目标允许时用 `@supports at-rule(@property) {…}`，可与嵌套配合包裹单条声明；只能按名称检测，不能检测描述符或前置条件（`at-rule(@container style(...))` 无效）。
  - 不要只为包住被检测 at-rule 本身而写（浏览器本来就忽略不认识的规则）。
  - 替代检测：能用属性/值/选择器检测就不用 at-rule（如 `@supports (color: --foo())` 检测 `@function`）；容器查询类型用 `@supports (container-type: scroll-state | size | anchored)`。
  - 样式查询没有对应 `container-type`（`container-type: style` 无效）；改用恒真查询 `@container style(--a: 1) or (not (style(--a: 1))) {…}`。
  - `@property` 通用检测：注册 `--supports-atproperty { syntax:"*"; inherits:false }`，在 `:root` 设为空格，其它元素用 `var(--supports-atproperty, 后备值)`；仅适用于「空白可作为有效替代」的情形，且不能用于根元素自身的声明。
  - JS 兜底：检测接口是否存在（如 `globalThis.CSSFunctionRule`），或用 `new CSSStyleSheet().replaceSync()` 解析后检查 `cssRules` 结构；结果只往根元素加 class，样式分支留在 CSS。
- **取代的老写法**：UA 嗅探；用 `CSS.registerProperty` 检测 `@property`（支持范围略宽，不准）。
- **最小示例**：
```css
.foo { background: var(--accent);
  @supports at-rule(@property) { animation: sliding 1s linear infinite; } }
```
- **降级/兼容**：【实验性·默认不用】`at-rule()` 仅 Chromium 148+/Firefox 157，Safari 不支持。只在被检测的 at-rule 比它本身支持更窄时使用；检测该特性自身可用 `@supports at-rule(@media)`。
- **坑点**：容器查询的前置条件即使无法识别也会被解析，不能靠 CSSOM 结构判断其类型是否受支持。

### 用 :has() 按子元素状态给容器换样式（`:has()` + 状态伪类）
- **场景信号**：「勾选开关后整张卡片变暗」「内部输入聚焦时卡片抬升」「别再给父级切 is-active 类」。
- **现代做法**：
  - 容器上写 `.card:has(.toggle:checked)`，只在其内重定义自定义属性（`--card-bg` 等），基础态把变量定义在容器上。
  - 可与 `:focus-within`、`:valid`/`:invalid`、`:not()` 组合表达否定态。
  - 选择器锚定在最具体的组件容器上，不要写 `body:has(...)` 这类大范围查询。
- **取代的老写法**：JS 监听 change 给父元素切修饰类。
- **最小示例**：
```css
.theme-card { --bg:#fff; background:var(--bg); transition:background-color .3s; }
.theme-card:has(.theme-toggle:checked) { --bg:#222; }
```
- **降级/兼容**：【广泛可用】。关键功能才需后备：`@supports not selector(:has(*))` 内写 `.is-active` 同款覆盖，并用 `if (!CSS.supports('selector(:has(*))'))` 的脚本监听 `change` 切换该类；纯装饰可无后备。
- **坑点**：`:has()` 不能嵌套，也不能在其内放伪元素。

### 按内容有无切换组件布局（`:has()` 检测后代）
- **场景信号**：「有图片的卡片左右排、没图的上下排」「按是否含某子元素换布局」。
- **现代做法**：基础样式写无该内容的默认布局；`.card:has(img)` 写有内容的覆盖；需要时用 `.card:not(:has(img))` 明确表达“无”。
- **取代的老写法**：模板层注入 `.card--has-image` / `.card--text-only` 修饰类。
- **最小示例**：
```css
.article-card { display:flex; flex-direction:column; }
.article-card:has(img) { flex-direction:row; align-items:center; }
```
- **降级/兼容**：【广泛可用】。关键布局的后备：优先让服务端/模板在渲染时加 `.has-image`，放在 `@supports not selector(:has(*))` 中；无法服务端渲染则用 `CSS.supports` 判断后脚本补类（动态注入内容后需重跑）。
- **坑点**：同上，别用 `body:has()` 做局部样式。
