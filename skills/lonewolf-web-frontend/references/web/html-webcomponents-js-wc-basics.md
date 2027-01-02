# Web Components、HTML 基础与现代 JavaScript / Temporal 参考·Web Components 选型、自定义元素、表单关联与无障碍

覆盖：无障碍 Web Components · 自定义元素 · 表单关联自定义元素 · Web Components 选型总览

---

### 无障碍 Web Components（`ElementInternals` ARIA / `delegatesFocus` / `ariaLabelledByElements`）
- **场景信号**：“自定义开关/标签页组件读屏读不出来”“shadow 里的 aria-labelledby 没生效”“自定义控件 Tab 进不去”。
- **现代做法**：
  - shadow 模板内优先用原生 `<button>`、`<nav>`、`<ul>`，仅语义缺口才补 ARIA。
  - 运行环境自带的默认 role/状态，用 `this.attachInternals()` 后设 `internals.role`、`internals.ariaChecked` 等，不往运行环境写 ARIA 属性（外部仍可用属性覆盖）。
  - 运行环境本身是交互控件：在 `connectedCallback` 里 `if (!this.hasAttribute('tabindex')) this.tabIndex = 0`；纯展示组件不加 tabindex。
  - 组件包裹内部可聚焦控件：`attachShadow({mode:'open', delegatesFocus:true})`，聚焦运行环境即转给首个可聚焦子元素。
  - 跨 shadow 边界的 ARIA 关系：用元素引用属性 `ariaLabelledByElements` / `ariaDescribedByElements`，它们只能“向外”解析（shadow 内元素指向外层/插槽内容）。
  - 无法表达时：把标签放进同一棵树，或改用 `aria-label` 文本。
  - 动态移焦目标设 `tabindex="-1"` 再 `.focus()`。
- **取代的老写法**：给运行环境硬写 `role`/`aria-*` 属性；跨 shadow 用 id 引用；构造器里设 `tabIndex`。
- **最小示例**：
```js
class ToggleSwitch extends HTMLElement {
  #i = this.attachInternals();
  constructor() { super(); this.#i.role = 'switch'; this.#i.ariaChecked = 'false'; }
  connectedCallback() { if (!this.hasAttribute('tabindex')) this.tabIndex = 0; }
  toggle() { this.#i.ariaChecked = String(this.#i.ariaChecked !== 'true'); }
}
```
- **降级/兼容**：ElementInternals ARIA 反射【广泛可用】；`ariaLabelledByElements` 等元素引用属性【新近可用】。无 internals ARIA 时改 `this.setAttribute('role', ...)`；无元素引用属性时同树内用 id，跨边界用 `aria-label`。
- **坑点**：
  - id 型 ARIA 引用跨 shadow 静默失效，不报错。
  - 元素引用属性不能“向内”指（运行环境不能被自己 shadow 内容命名）。
  - `delegatesFocus:true` 与“运行环境自带 role/状态”不要同用，否则焦点落到内部、跳过运行环境状态。
  - 构造器里设 `tabIndex` 在 `document.createElement` 时会抛错。

### 自定义元素（`customElements.define` / `:defined` / `:state()`）
- **场景信号**：“写一个 `<my-xxx>` 组件”“组件属性要同时支持 HTML 属性和 JS 属性”“加载前闪烁”“loading/expanded 状态给 CSS 用”。
- **现代做法**：
  - 构造器第一句 `super()`，不依赖完整 DOM；一次性初始化放 `connectedCallback`，子节点用 `slotchange` 监听，属性用 `attributeChangedCallback`。
  - `connectedCallback` 可能多次触发（元素被移动即重跑），初始化必须幂等；全局监听/定时器/observer 在 `disconnectedCallback` 清理（但元素可能重新插入）。
  - 用 `Node.moveBefore()` 移动时触发的是 `connectedMoveCallback`（不走断开/连接对）；初始化或清理代价大时定义它以保留状态、焦点、iframe/媒体播放。
  - `observedAttributes` 与生命周期钩子在 `define()` 时快照，之后追加无效；只列真正需要响应的属性。
  - 属性值恒为字符串：数字读时转换、写时 `String()`；布尔属性用 `hasAttribute`/`toggleAttribute`，绝不写 `"false"`。
  - 简单字符串属性可以以 DOM 为唯一真值；复杂组件把真值放 JS 字段，仅在 CSS/外部需要时向外反射。setter 写属性会回触 `attributeChangedCallback`，用 `oldVal !== newVal` 防环。
  - 更新时只改变化的节点，不要用 `innerHTML` 重建 shadow 树（有焦点的元素被替换会使焦点掉到 `<body>`）。
  - 纯样式用的运行时状态用自定义状态：`internals.states.add('busy')`，CSS 用 `:state(busy)`；外部只能读不能伪造；集合可组合（busy+error）。
  - 升级前的闪烁：`my-el:not(:defined){visibility:hidden; animation: fb .2s 2s forwards}`，`@keyframes fb{to{visibility:visible}}`，超时后自动显示（失败时内容仍可达）；`visibility:hidden` 同时移出 Tab 序和无障碍树，单用 `opacity:0` 不行。守卫只作用于需要的元素，不要罩整个 body。
- **取代的老写法**：为样式状态反射合成的 `data-status` 属性；`opacity:0` 单独隐藏未升级元素；`innerHTML` 整体重绘。
- **最小示例**：
```js
class AsyncBtn extends HTMLElement {
  #i = this.attachInternals();
  async run(fn) {
    if (this.#i.states.has('busy')) return;
    this.#i.states.add('busy'); this.#i.ariaBusy = 'true';
    try { await fn(); } finally { this.#i.states.delete('busy'); this.#i.ariaBusy = 'false'; }
  }
}
```
- **降级/兼容**：自定义元素与 `:defined`【广泛可用】；`:state()`/`internals.states` 视目标浏览器检测后使用，不支持时退回反射 `data-*` 属性；`moveBefore`/`connectedMoveCallback` 属较新特性，需特性检测。
- **坑点**：
  - 升级时属性和子节点可能早已存在，别假定元素起初为空；长子列表解析时 `connectedCallback` 可能先于全部子节点。
  - 自定义状态只对 CSS 可见，读屏看不到：有语义的状态（busy/错误/展开）同时通过 `ElementInternals` ARIA 暴露，文本呈现不靠颜色，操作结果以状态消息播报。
  - 自定义状态不序列化，刷新/重建/SSR 后丢失；需标记声明或持久化的用属性，在 `connectedCallback` 恢复。
  - 私有字段 `#x` 不被子类继承；需子类可达用 `_` 前缀或 Symbol。
  - 不要用类字段覆盖全局属性（`role`、`ariaLabel`、`style`、`class`、`id`、`slot`、`part`、`title`、`lang`、`dir`），否则内置行为失效。
  - `disabled` 只在表单控件上是全局的，其他元素需自行实现并设 `internals.ariaDisabled`。
  - `:host` 设了 `display` 时补 `:host([hidden]){display:none}`，否则 `hidden` 失效。
  - 命名：标签小写 kebab-case 且至少含一个连字符，属性/方法 lowerCamelCase，属性名小写并与同名 property 同步。

### 表单关联自定义元素（`static formAssociated` / `setFormValue` / `setValidity`）
- **场景信号**：“自定义评分/日期/下拉控件要随表单提交”“自定义控件要参与校验”“别再塞隐藏 input”。
- **现代做法**：
  - 类中声明 `static formAssociated = true`（必须），构造器 `attachInternals()`。
  - 值变化时 `internals.setFormValue(v)`；多值传 `FormData`。
  - 校验用 `internals.setValidity(flags, message, anchor)`，anchor 是失败时获得焦点的内部元素；清除用 `setValidity({})`。在 `connectedCallback` 校验一次初始状态（此时 `required` 等属性已就绪）。
  - 实现 `formResetCallback`、`formDisabledCallback(disabled)`、`formStateRestoreCallback(state)`，让重置、`fieldset[disabled]`、前进后退自动恢复都像原生。
  - 事件用内置 `input`（用户操作导致值变化时）与 `change`（提交式变化，一串变化只触发一次），分别用 `InputEvent`/`Event` 构造。
  - 若元素自己处理交互或充当分组，用 `internals.role` 设角色并暴露状态；除非元素内含可见标签，否则不要用 internals 直接设无障碍名称（会盖掉外部 `<label for>` 设置的名称）。
- **取代的老写法**：隐藏 `<input>` 同步值。
- **最小示例**：
```js
class RatingInput extends HTMLElement {
  static formAssociated = true;
  #i = this.attachInternals();
  set value(v) { this.#i.setFormValue(v);
    v ? this.#i.setValidity({}) : this.#i.setValidity({valueMissing:true}, '请选择评分'); }
  formResetCallback() { this.value = ''; }
}
```
- **降级/兼容**：【广泛可用】。检测：`'attachInternals' in HTMLElement.prototype && 'setFormValue' in ElementInternals.prototype`；不支持时才回退“视觉隐藏的原生 `<input>` 同步值”（此时该模式才合理）。
- **坑点**：
  - `formDisabledCallback` 里禁用的是内部控件，不要给运行环境设 `disabled` 属性——否则外层 `<fieldset>` 重新启用后运行环境仍被卡死；运行环境本身已自动匹配 `:disabled`。
  - `:user-valid`/`:user-invalid` 在表单关联元素上各浏览器接线不一致，使用前需验证。
  - 不用 `formAssociated` 则表单相关的 internals 方法不可用。

### Web Components 选型总览（何时才该写自定义元素）
- **场景信号**：“要不要做成 web component”“做一个按钮/卡片/设计系统组件”“项目已有 React/Vue 还要不要自定义元素”。
- **现代做法**：
  - 只有需要封装状态、可脚本化 API、或原生元素表达不了的行为时才用自定义元素。仅换外观用 `<button>`/`<details>` + CSS；纯展示无行为用原生元素 + class（可配 `@layer`/`@scope`）；仅服务端样式作用域无交互时，作用域样式表或不升级的 DSD 就够。典型合格例：带锁存状态、向页面暴露样式钩子并派发自己 `change` 事件的收藏切换。
  - 必须包装原生控件时，包里面的真 `<button>`，不要重造焦点/激活/ARIA。
  - 项目已有组件模型（React/Vue/Svelte）：应用内 UI 默认用其组件；只有跨应用/框架共享的设计系统原语、嵌入框架管不到的标记、或必须输出纯 HTML（邮件、CMS、SSR 片段）时才用自定义元素，不要并行搭第二套组件系统。
  - 几乎静态标记：优先纯 HTML+CSS 或服务端模板/partial，共享标记用 `<template>` 或服务端 include，不必发 JS。
  - 静态站点岛屿：标记留在 light DOM（或 DSD），让小型自定义元素渐进增强，而非全靠 JS 重渲染。
  - 能把内置元素推进一步就别替换它；只有变通方案不可维护时才升级为自定义元素。拿不准就选更轻的方案，以后再升级。
- **取代的老写法**：为复用几行标记而写自定义元素；`<my-button>` 重造原生按钮。
- **降级/兼容**：硬性规则——标签必须含连字符的 kebab-case；`super()` 先于任何 `this` 访问；shadow 模板内用语义元素（插槽不改变所投射内容的角色）；ARIA id 引用不能跨 shadow 边界；一律 `mode:'open'`（`closed` 会让页面脚本、测试工具和遍历 shadow 树的无障碍检查器看不到内部）。
- **坑点**：避免“定制内置元素”（`extends HTMLButtonElement` + `is="…"`），Safari 已明确不会实现。
