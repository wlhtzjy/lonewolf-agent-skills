# 表单与输入控件参考·品牌化控件、可定制下拉、滑块、开关与自适应尺寸

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：品牌色表单控件 · 品牌化下拉 · 下拉动画 · 网格布局下拉 · 富媒体下拉 · 范围滑块 · 开关 · 表单控件按内容自适应尺寸

---

### 品牌色表单控件（`accent-color`）
- **场景信号**：「复选框/单选/滑块/进度条要用品牌色」「不想重写自定义控件」。
- **现代做法**：在 `body` 或表单容器上设 `accent-color: var(--brand-color)`；同时声明 `color-scheme: light dark`；深色模式下换更亮的品牌色；品牌色与背景对比度至少 `3:1`。
- **取代的老写法**：为了换色把复选/单选/滑块全部自绘。
- **最小示例**：
```css
:root { color-scheme: light dark; }
body  { accent-color: var(--brand-color); }
```
- **降级/兼容**：【新近可用】（Chrome/Edge 93、Firefox 92、Safari 26.2）。要求高一致性时用 `@supports not (accent-color: var(--brand-color))` 包裹兜底：原生 input 用 visually-hidden 配方隐藏，标签内文字包进 `<span>`，用 `input + span::before/::after` 画自绘复选框（含 `:focus-visible` 轮廓、`:checked` 底色与 ✓）；range 与 progress 需分别写 `::-webkit-*` 和 `::-moz-*` 规则；WebKit 的 range 填充靠渐变 + CSS 变量 `--progress`，在 `!CSS.supports('accent-color','auto')` 时于 `input` 事件里更新。
- **坑点**：
  - 仅作用于 `checkbox`、`radio`、`range`、`progress`，其他控件无效。
  - Safari 与 Android Chrome 存在已知缺陷：对比度不足的颜色（浅色模式用浅色、深色模式用深色）可能不翻转对勾色，导致控件几乎不可见。
  - 不能盲信浏览器自动保证对比度。

---

### 品牌化下拉（`appearance: base-select`）
- **场景信号**：「下拉框要完全匹配设计系统」「自定义 select 样式但别丢键盘可访问性」。
- **现代做法**：
  1. 对 `select` 和 `select::picker(select)` 都设 `appearance: base-select`。
  2. 可在 `<select>` 内写 `<button><selectedcontent></selectedcontent></button>` 替换默认触发器。
  3. 列表用 `::picker(select)` 设样式（渲染在顶层，无需 `z-index`）。
  4. 箭头用 `select::picker-icon`，选中勾用 `option::checkmark`；选项自身设 padding/hover。
  5. 必须保留 `name`、可见 `<label>` 与选项 `value`；文字与背景对比度≥`3:1`。
  6. 因为取消了"按最长选项撑宽"，需要设固定宽度或 flex/grid 约束防布局抖动。
- **取代的老写法**：用 JS 重造整个下拉；`appearance: none` 加背景图箭头。
- **最小示例**：
```css
.brand-select, .brand-select::picker(select) { appearance: base-select; }
.brand-select option::checkmark { color: #8b4513; }
```
- **降级/兼容**：【新近可用】（Chrome/Edge 135、Safari 27；Firefox 不支持）。不支持时退化为系统原生下拉，无需 polyfill；可用 `CSS.supports("appearance","base-select")` 检测。旧浏览器会剥掉 `<option>` 内标签只留文本，`<button>`/`<selectedcontent>` 被忽略，所以选项的纯文本必须独立可读。
- **坑点**：若依赖 iOS 的系统滚轮选择器，不要启用 `base-select`——它会放弃原生移动端选择 UI，换成网页绘制的顶层菜单。

---

### 下拉动画（`@starting-style` + `allow-discrete`）
- **场景信号**：「下拉列表淡入/缩放展开」「箭头旋转」。
- **现代做法**：
  - 先启用 `base-select`；对 `::picker(select)` 写默认态 `opacity: 0; height: 0`，`:open::picker(select)` 写打开态 `opacity: 1; height: auto`；用 `@starting-style` 提供入场起点。
  - `transition` 列表中加入 `display`、`overlay`，并**单独**写 `transition-behavior: allow-discrete`，让它在 `display: none` ↔ 可见间保持顶层渲染。
  - 要在 `height: auto` 间过渡，需 `:root { interpolate-size: allow-keywords }`；箭头用 `:open::picker-icon { transform: rotate(180deg) }`；列表宽度用 `anchor-size(width)` 对齐触发器。
  - 全部动画包进 `@media (prefers-reduced-motion: reduce)` 并置 `transition: none`。
  - 选中态用多重指示（加粗 + 背景），不能只靠颜色；装饰 SVG 加 `aria-hidden="true"`；在 `::picker` 上同时设 `background` 与 `color`，避免深色页面下选项不可读。
- **取代的老写法**：JS 动画库驱动自绘下拉。
- **最小示例**：
```css
select::picker(select) { opacity: 0; height: 0;
  transition: display, overlay, opacity .3s, height .3s; transition-behavior: allow-discrete; }
select:open::picker(select) { opacity: 1; height: auto; }
@starting-style { select:open::picker(select) { opacity: 0; height: 0; } }
```
- **降级/兼容**：【新近可用】，同上一节（Firefox 不支持，退化为系统下拉）。
- **坑点**：
  - **不要**把 `allow-discrete` 写进 `transition` 简写，旧浏览器会整条声明作废。
  - 不要对 `::picker(select)` 设 `overflow: hidden`，否则高缩放或矮视口下够不到选项。
  - 不要自己写滚动锁定。

---

### 网格布局下拉（`::picker(select)` + `display: grid`）
- **场景信号**：「颜色选择器/emoji 选择器/商品规格做成网格卡片」。
- **现代做法**：
  - 对 `select:open::picker(select)` 设 `display: grid`（或 flex）+ `grid-template-columns` + `gap`；**必须带 `:open`**，否则关闭时 picker 也会显示出来。
  - 选项设为卡片；选中态 `option:checked` 用多重指示（边框加粗、淡底色、勾标记），且至少一种指示对背景对比度≥`3:1`；可用 `oklab(from var(--primary) l a b / 8%)` 做淡底。
  - 勾标记 `::checkmark` 默认是每个选项的第一个子元素（相当于 `content: "✓" / ""` 的 `::before`），未选中时 `visibility: hidden`；可 `display: none` 隐藏，或在 `:checked` 时绝对定位到角落并画圆底；圆内光学居中用物理方向的 `padding-left/right/bottom` 微调，**不要**用 `padding-inline-start`/`padding-block-end`（随书写模式变化，勾的形状不变）。
  - 要在选中项展示富内容：必须在 `<button>` 内放 `<selectedcontent>`，脱离按钮会变成 picker 里的普通内容。
  - 键盘：原生只支持线性上下；可拦截 `keydown` 的左右键，用 `getBoundingClientRect()` 的实际几何找最近选项（不要解析 `grid-template-columns` 之类 CSS 字符串）；但上下键仍须顺序遍历全部选项（可按列排布或用 `<optgroup>` 分列），因为 picker 角色（`menu`/`listbox`）不能改，也不允许含 `role="grid"`，读屏用户拿不到网格语义。若必须网格语义，改用 popover + 锚点定位 + `role="grid"` 自建。焦点指示对比度≥`3:1`。
- **降级/兼容**：【新近可用】，Firefox 退化为系统下拉；选项文本需独立可读。
- **坑点**：不要过度设计方向键逻辑，利用已知的布局不变量简化即可。

---

### 富媒体下拉（`<selectedcontent>` + 选项内图文）
- **场景信号**：「下拉选项要带图标、头像、副标题」「角色/套餐选择器」。
- **现代做法**：
  - `base-select` + `<button><selectedcontent>` 自动镜像选中项内容，无需 JS；选项内可放 `svg`/`img`/`div`/`span`；`display: flex` 排版选项；若描述占地，用 `.custom-select selectedcontent .option-desc { display: none }` 在触发器里隐藏。
  - 默认勾可用 `option::checkmark { display: none }` 去掉，但必须保留别的选中指示（背景色 + 标题加粗等），且与 hover/focus 指示明显不同。
  - 必须有可见 `<label>`；选项必须含可见文字，不能只靠图片或颜色。
  - 旧浏览器会把富选项拍平成一串文本（如"Frontend Developer React, Vue, CSS"），所以要让整段文本独立成句：在标题后加视觉隐藏的 "." 与说明语（如"职责包括："），使其变成"Frontend Developer. Responsibilities include: React, Vue, CSS"。
- **取代的老写法**：为了带图标自己写 listbox 组件；给 `option` 加 `aria-label` 覆盖文本。
- **降级/兼容**：【新近可用】，同上。
- **坑点**：
  - **不要**给 option 加 `aria-label`（会遗漏可见文本，后续改文案易失配）。
  - **不要**在 `<option>` 里放可交互元素或语义（读屏听不到）。
  - **不要**给 picker 设 `z-index`。
  - 装饰图标要 `aria-hidden="true"`。

---

### 范围滑块（`input[type=range]`）
- **场景信号**：「自定义滑块轨道/滑块颜色」「左侧填充高亮」「跨浏览器滑块样式」。
- **现代做法**：
  - 始终用带 `<label>` 的原生 `<input type="range">`，设好 `min`/`max`/`step`/`value`；需要单位或格式化文本时放在普通 DOM 里并更新 `aria-valuetext`；不要在滑块伪元素上用 `::before/::after`（互操作性差）；跟随滑块的提示用锚点定位。
  - 仅换色用 `accent-color`；需控制轨道/滑块/尺寸/填充时才自绘：`appearance: none; margin: 0; border: 0`，把尺寸、颜色、半径、方向暴露为输入框上的自定义属性。
  - WebKit：`::-webkit-slider-runnable-track` 用 `linear-gradient(var(--slider-direction), fill var(--slider-progress), track var(--slider-progress))` 画进度；`::-webkit-slider-thumb` 需 `margin-block-start: calc((轨道 - 滑块)/2)` 居中；Firefox：`::-moz-range-track`、`::-moz-range-progress`（原生进度）、`::-moz-range-thumb`（自动居中）。
  - 进度值：`--slider-progress: calc(progress(var(--control-value), var(--attr-min), var(--attr-max)) * 100%)`，`--attr-min/max/value` 可用带类型的 `attr(min type(<number>), 0)` 读取；`input` 事件里把 `slider.value` 同步到 `--control-value`；RTL 下 `&:dir(rtl)` 把渐变方向改成 `to left`。
  - 输入框高度保留约 `2.5rem` 的交互区；轨道与背景对比度≥`3:1`；自绘后必须补可见焦点环（`outline: 2px solid` + `outline-offset: 4px`，对比度≥`3:1`，不能只靠颜色）。
- **取代的老写法**：`div` + 指针事件手写滑块；对 range 的伪元素加生成内容。
- **降级/兼容**：`accent-color` 【新近可用】，不支持则忽略；`progress()` 【新近可用】——用 `@supports not (opacity: progress(1, 0, 100))` 回退为 `calc((value - min)/(max - min) * 100%)`；带类型的 `attr()` 【实验性·默认不用】（Safari 不支持）——回退为 JS 同步 `--attr-min`/`--attr-max`/`--control-value`。
- **坑点**：**不要**把 `-webkit-` 与 `-moz-` 伪元素合并成一个逗号选择器，遇到未知厂商伪元素整条规则会被丢弃，必须分开写。`accent-color` 对滑块各部位的影响由浏览器决定，不是完整的滑块样式 API。

---

### 开关（`<input type="checkbox" switch>`）
- **场景信号**：「做开/关切换」「设置页的 toggle」。
- **现代做法**：在标准复选框上加布尔属性 `switch`，配 `<label>`（包裹或 `for`/`id` 均可）；JS 监听 `change`/`input` 读 `.checked`（不是 `.value`）；选中时仍按复选框值提交表单；高亮色用 `accent-color`；`:focus-visible` 给出对比度≥`3:1` 的轮廓（如 `outline: 3px solid`，`outline-offset: 4px`）。
- **取代的老写法**：`div role="switch"` + 自行处理键盘与状态。
- **最小示例**：
```html
<label>启用通知 <input id="n" type="checkbox" switch></label>
```
- **降级/兼容**：【实验性·默认不用】——目前仅 Safari 17.4+ 支持，Chrome/Edge/Firefox 不支持（不支持时显示为普通复选框，功能仍可用）。如必须统一外观，仅在 `!('switch' in HTMLInputElement.prototype)` 时动态 `import` 开关 polyfill（它会补 `role="switch"`、`appearance: none`、同步 `accent-color`、拖拽），不要无条件加载。
- **坑点**：样式全部作用在 input 上，不依赖标签结构；读 `.value` 会得到复选框的提交值而不是开关状态。

---

### 表单控件按内容自适应尺寸（`field-sizing: content`）
- **场景信号**：「输入框随内容变宽」「textarea 自动增高」「select 宽度跟随当前选项」。
- **现代做法**：
  - `input`：`field-sizing: content; width: auto; min-inline-size: 15ch; max-inline-size: 50ch`（下限防空时塌缩成不可点，上限防撑破布局）。
  - `textarea`：`field-sizing: content; height: auto; width: 50ch`（或 `100%`，固定宽度避免长 placeholder 被替换时水平抖动）；`min-block-size: 3lh; max-block-size: 10lh`（到上限出现滚动条）。
  - `select`：`field-sizing: content; max-inline-size: 50ch`。
- **取代的老写法**：监听 `input` 事件读 `scrollHeight` 手动调高度。
- **降级/兼容**：【新近可用】（Chrome/Edge 123、Safari 26.2、Firefox 152）。多数项目直接接受不支持时的固定尺寸 + 内部滚动即可。确需老浏览器自增高 textarea 时：用 `CSS.supports('field-sizing','content')` 检测，包一层 `display: grid` 容器，容器 `::after` 以 `content: attr(data-replicated-value) " "`（尾部空格保证末尾空行渲染）镜像文本，与 textarea 同占 `grid-area: 1 / 1`、同字体与内边距，`::after` 设 `visibility: hidden; white-space: pre-wrap`，textarea 设 `resize: none; overflow: hidden`，`input` 事件里同步 `dataset.replicatedValue`；放在 `@supports not (field-sizing: content)` 内。
- **坑点**：
  - 显式 `width`/`height` 会覆盖 `field-sizing`；全局 `width: 100%` 的控件必须在此处重置为 `auto`/`fit-content`，textarea 若全局固定高度需重置 `height: auto`。
  - grid/flex 容器默认会拉伸子项，若控件缩不回去，给它加 `align-self: start` / `justify-self: start`。
