# Web Components、HTML 基础与现代 JavaScript / Temporal 参考·声明式 Shadow DOM、插槽与组件样式

覆盖：自定义元素预渲染 · Shadow DOM、模板与插槽 · Web Components 样式

---

### 自定义元素预渲染（`<template shadowrootmode>` / Declarative Shadow DOM）
- **场景信号**：“组件要服务端渲染”“流式输出 shadow 内容”“避免自定义元素首屏无样式闪烁”。
- **现代做法**：
  - 在运行环境第一个子节点位置写 `<template shadowrootmode="open">`，解析器直接挂载 shadow root 并移除 template；light DOM 子节点按槽位投射。
  - 组件 CSS 放在该 template 内部（`<style>` 或 `<link>`），首帧即带样式。
  - 水合：构造器中先判断 `this.shadowRoot` 已存在则复用，不存在才 `attachShadow`；就地绑定监听器，不重渲染（会丢弃服务端 DOM 并闪烁）。监听器绑定放构造器或做幂等保护，不要裸放在会重跑的 `connectedCallback`。
  - 始终用 `open`；若需要把 shadow root 序列化回 HTML：挂载时 `serializable:true`，序列化用 `getHTML({serializableShadowRoots:true})`。
  - `:not(:defined)` 规则只写在页面样式表里，用于必须等 JS 的部分（如客户端渲染的实例），结构样式不需要。
- **取代的老写法**：客户端脚本里再 `innerHTML` 重绘 shadow；组件样式放脚本加载的外部表。
- **最小示例**：
```html
<my-card><template shadowrootmode="open">
  <style>.c{padding:1rem}</style><div class="c"><slot></slot></div>
</template>服务端内容</my-card>
```
- **降级/兼容**：【广泛可用】。检测 `Object.hasOwn(HTMLTemplateElement.prototype, 'shadowRootMode')`；不支持时模板保持惰性，需在升级阶段用同一份标记手动 `attachShadow` 并填充。
- **坑点**：`closed` 模式让水合脚本拿不到 `this.shadowRoot`；shadow 尚不存在时页面样式的 `:host` 选择器不适用。

### Shadow DOM、模板与插槽（`attachShadow` / `<slot>` / `adoptedStyleSheets`）
- **场景信号**：“组件样式不要泄漏”“把使用者内容放进组件”“大量实例性能”。
- **现代做法**：
  - `attachShadow({mode:'open', delegatesFocus:true})`：包裹可聚焦控件时设 `delegatesFocus`（聚焦运行环境转给首个可聚焦子元素、`:focus` 匹配运行环境，表单关联元素上点击 `<label>` 也转到内部控件）；几乎总用 `open`。
  - 模板在模块作用域只建一次 `<template>`，每个实例 `template.content.cloneNode(true)` 追加（必须深克隆）；比每次 `innerHTML` 解析快。
  - 保持结构扁平，避免嵌套过深的 div 与多层 shadow，二者都增加样式解析和布局成本。
  - 样式加载三选一：模板内 `<style>`（简单、每实例重复）；`<link rel="stylesheet">`（可缓存但多一次请求、可能闪烁）；`adoptedStyleSheets`（共享一个 `CSSStyleSheet`，大批量实例最快）。
  - 判断投射子节点何时到达，监听 `slotchange` 并用 `assignedElements()`。
- **取代的老写法**：每次构造都 `innerHTML` 拼模板字符串；每实例复制一份 `<style>`。
- **最小示例**：
```js
const sheet = new CSSStyleSheet(); sheet.replaceSync(':host{display:block}');
class X extends HTMLElement { constructor(){ super();
  this.attachShadow({mode:'open'}).adoptedStyleSheets = [sheet]; } }
```
- **降级/兼容**：Shadow DOM、模板【广泛可用】；`adoptedStyleSheets` 需特性检测，不可用时退回模板内 `<style>`。
- **坑点**：
  - 空白文本节点也会被分配到默认插槽，默认插槽很少真正“为空”。
  - 投射节点保持原 DOM 顺序，`::slotted(*:first-child)` 指的是运行环境的第一个 DOM 子节点，而非该槽的第一个。
  - 构造样式表不支持 `@import`。

### Web Components 样式（`:host` / `::part` / `::slotted` / `:state()` / 容器查询）
- **场景信号**：“让使用者能改组件主题”“暗色模式”“组件内按钮字体不对”“组件随容器宽度自适应”。
- **现代做法**：
  - 主题化首选可继承的 CSS 自定义属性：组件内写 `background: var(--card-bg, white)`；不要在 `:host` 上给公开属性设默认值（否则只有直接作用于运行环境的规则才能覆盖）。想让回退值只写一处，在 `:host` 定义私有别名 `--_card-bg: var(--card-bg, white)`，内部只引用私有别名。
  - 需要不受限的样式出口：给内部关键元素标 `part="submit"`，外部 `my-card::part(submit){...}`；嵌套组件用 `exportparts="submit: card-submit"` 向上转发。只暴露少量高层 part（按钮、输入、标签），别每个 div 都暴露。取舍：自定义属性提供受约束的安全值，part 提供无限制样式。
  - `::slotted(sel)` 只匹配槽的顶层节点，到不了其后代，且优先级低于使用者的 light DOM 规则；用于轻量修饰。
  - 包裹原生控件（如 `<my-button>` 内含 `<button>`）：内部控件写 `font: inherit; color: inherit`（表单控件默认不继承字体，这是最常见遗漏）；`:host` 上的 background/border/padding 只作用于运行环境盒，不会落到内部控件，需通过 `::part` 或自定义属性转发。
  - `display: contents` + `all: inherit` 能向内部原生控件泛化透传样式，但 `all: inherit` 会抹掉 UA 默认值（应限定属性或用 `revert`），且 `display: contents` 元素的 `getBoundingClientRect()`/`getClientRects()` 返回零，运行环境上的锚点定位会坏。
  - 组件自有状态：`:host(:state(busy)) button{...}`（内部）与 `tag:state(name)`（外部），外部只读。
  - 组件内可用 `@layer`（作用域限于该 shadow root，与页面同名层无关）排序自己的样式；响应式用容器查询而非视口查询：`:host{display:block; container-type:inline-size}` 后 `@container (min-width:30rem){...}`。
- **取代的老写法**：`:host-context()` 做主题；用视口媒体查询做组件响应式；给运行环境写样式期望到达内部控件。
- **最小示例**：
```css
:host { display:block; container-type:inline-size; --_bg: var(--card-bg, white); }
.card { background: var(--_bg); }
button { font: inherit; color: inherit; }
@container (min-width: 30rem) { .card { display:grid; grid-template-columns:1fr 2fr; } }
```
- **降级/兼容**：`::part`、`@layer`、容器查询【广泛可用】；`:host-context()` 【实验性·默认不用】（仅 Chromium 系支持，Firefox/Safari 不支持，标准方向不看好），改用继承的自定义属性；`:state()` 使用前特性检测。
- **坑点**：
  - 自定义元素默认 `display:inline`，尺寸容器（`container-type:inline-size`）对 `inline`/`contents` 无效，必须先给 `:host` 设 `display:block` 等布局盒。
  - `::slotted(...) !important` 会盖掉使用者本该拥有的样式，仅用于结构性修正。
