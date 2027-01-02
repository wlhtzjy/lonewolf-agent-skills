# Web Components、HTML 基础与现代 JavaScript / Temporal 参考·HTML 基础规范与现代 JavaScript 内置能力

覆盖：HTML 基础规范与原生交互 · 现代 JavaScript 内置能力

---

### HTML 基础规范与原生交互（`<dialog>` / `popover` / `<details name>` / `inert` / `fetchpriority`）
- **场景信号**：“写个页面骨架”“做模态框/弹出菜单/手风琴”“LCP 优化”“后台内容在弹层打开时不可操作”“自动填充/密码管理器”。
- **现代做法**：
  - 语义基础：`<!DOCTYPE html>`；`<html lang>`（片段语言不同时在元素上也设 `lang`）；viewport 设 `width=device-width, initial-scale=1.0` 且不禁缩放；每页/视图一个 `<h1>`（模态框可另有一个），标题层级不跳级；地标 `header/nav/main/aside/footer`，`banner`/`main`/`contentinfo` 每页至多一个；搜索区域用 `<search>`，无需 `role="search"`。
  - 动作用 `<button>`（表单内非提交的加 `type="button"`），仅 URL 跳转用 `<a>`；列表用 `ul/ol/dl`；所有交互元素要有可访问名称；原生语义够用时不加 ARIA、不改语义；布尔属性写 `disabled` 而非 `disabled="disabled"`。
  - 装饰性 SVG 加 `aria-hidden="true"`，装饰 `<img>` 用 `alt=""`；信息性 SVG（logo、图表、图标按钮）需名称，复杂图另附文字替代。`role="presentation"`/`aria-hidden` 不得用在可聚焦元素或其祖先上。
  - 引用与代码：`<blockquote cite>`；`<figure>`+`<figcaption>` 仅用于可独立引用的单元；`<cite>` 表作品标题而非作者；代码块 `<pre><code>`，若可滚动，给 `<pre>` 加 `tabindex="0"`、`role="region"` 和名称（`aria-labelledby`/`aria-label`）。
  - 性能：LCP 图加 `fetchpriority="high"`，CSS 背景 LCP 图用 `<link rel="preload" as="image" fetchpriority="high">`；首屏外图片/iframe 用 `loading="lazy"`，首屏图禁用；所有 `<img>` 写 `width`/`height` 防布局偏移；多尺寸用 `srcset`+`sizes`，格式切换/艺术指导用 `<picture>`（`<source>` 也可带宽高）；非关键资源用 `fetchpriority="low"`，高优先级别滥用。
  - 弹层：模态用 `<dialog>.showModal()`（自动焦点陷阱、`::backdrop`、Esc 关闭），`closedby="any"` 实现点击背景关闭；必须有可见关闭控件（语音控制用户需要）；`<form method="dialog">` 无需 JS 关闭，按钮 `value` 进入 `dialog.returnValue`，监听 `close` 事件读取。非模态菜单/提示用 `popover` + `popovertarget`。选择口诀：必须响应的打断用 dialog，瞬时信息用 popover，行内展开用 details。
  - 披露：`<details>`/`<summary>`，`<summary>` 必须是第一个子元素；互斥手风琴给多个 `<details>` 同一 `name`，外包带名称的 `<section>`；样式用 `details[open]`、`details::details-content`。
  - 焦点边界：整块不可用区域用全局 `inert`（可配 `opacity:.5` 提示）；焦点元素不能被遮挡；当前焦点元素被移除/隐藏时把焦点移到相邻或回到触发器；因用户操作进入新内容（开弹层/切视图）时把焦点移到内容起点，后台或 live region 更新不移焦。
  - 表单：`form="id"` 让输入脱离 form 树；`<datalist>`+`list` 做轻量建议；`autocomplete` 用具体 token（`name`、`given-name`、`family-name`、`email`、`street-address`、`cc-number`、`address-level2`），区分 `current-password` 与 `new-password`；`type`/`inputmode`/`autocomplete` 三者分别控键盘、校验、自动填充，应一致搭配。
  - 媒体：`<video>` 写宽高、`poster`、`<track kind="captions">`；背景视频 `muted`、不带 `controls`（不可聚焦）、用 `aria-hidden`/`role="none"` 并给用户播放控制；不得自动播放有声音频，除非有独立的暂停/音量控制。
  - 动态样式：JS 通过 `style.setProperty('--x', v)` 把数据传给 CSS 自定义属性；静态样式不用内联；用 `addEventListener` 而非内联 `onclick`；状态不能只靠颜色传达。
- **取代的老写法**：`div`/`span` 冒充按钮与标题；自写焦点陷阱；`tabindex>0`；`title` 做提示；`autocomplete="off"` 用于凭据/地址/支付/联系字段；内联事件。
- **最小示例**：
```html
<dialog id="d"><form method="dialog">
  <button value="cancel">取消</button><button value="ok">确认</button>
</form></dialog>
<script>d.addEventListener('close', () => console.log(d.returnValue));</script>
```
- **降级/兼容**：`<dialog>`、`inert`、`loading`、`srcset`【广泛可用】；`popover`、`closedby`、`<details name>`、`::details-content` 版本较新，使用前特性检测，不支持时 popover 退回脚本切换 + `hidden`，`closedby` 退回手写背景点击关闭。
- **坑点**：
  - 不要对带 `popover` 属性的元素调 `showModal()`；但 `<dialog popover="auto">` 是合法的组合。
  - 模态需焦点陷阱时不用 `show()`。
  - 不要在 `<summary>` 内嵌入链接/按钮；`list-style:none` 去掉三角后必须补方向提示；需要标题语义时改用 `<h2><button aria-expanded aria-controls>` 结构。
  - 自定义状态指示图标不要再写文字替代（`<summary>` 已表达状态，重复播报）。
  - `datalist` 无法样式化且读屏表现不一。
  - 用 CSS（`order`、`flex-flow: row-reverse`）改变视觉顺序时，DOM 顺序必须同步，否则焦点顺序错乱。
  - `focus({preventScroll:true})` 可能让焦点元素滚出视野，需实测。
  - `<pre>` 不配 `<code>` 只保留格式，不表达“这是代码”。

### 现代 JavaScript 内置能力（`structuredClone` / `toSorted` / `Object.groupBy` / `AbortSignal.any` / `URLSearchParams` / `replaceChildren` …）
- **场景信号**：“深拷贝对象”“排序但不改原数组”“按字段分组”“请求超时+手动取消”“解析/拼接查询串”“字节转字符串”“清空容器”“派发自定义事件”“包装错误保留原因”。
- **现代做法**：
  - 深拷贝：内存中复制结构化状态用 `structuredClone(v)`（保留循环引用、共享引用、`Date`、`RegExp`、`Map`、`Set`、`ArrayBuffer`、类型化数组、`BigInt`、`Error`、`undefined` 值、`NaN`/`Infinity`/`-0`、稀疏空位）；转移所有权用 `{transfer:[buf]}`。
  - 非变异数组：`toSorted`/`toReversed`/`toSpliced`/`with(i,v)`（支持负索引）、`findLast`/`findLastIndex`。
  - 分组：字符串/符号键用 `Object.groupBy(items, fn)`；对象或非字符串键用 `Map.groupBy`。读取用 `groups[key] ?? []` 或 `Object.hasOwn`。
  - 外置 resolve/reject：`const {promise, resolve, reject} = Promise.withResolvers()`；执行体自包含时仍用 `new Promise`。
  - 超时/取消：`fetch(url, {signal: AbortSignal.timeout(ms)})`；用户取消+超时合并 `AbortSignal.any([ctrl.signal, AbortSignal.timeout(ms)])`；`catch` 里同时判断 `'TimeoutError'` 与 `'AbortError'`。
  - 错误链：`new Error(msg, {cause: err})`；自定义 Error 子类的构造器要接收 `(message, options)` 并 `super(message, options)`。
  - 查询串：`new URLSearchParams(search)`；完整 URL 用 `new URL(u, base).searchParams`；增改用 `set/append`，转对象 `Object.fromEntries`。
  - 字节文本：`new TextDecoder().decode(bytes)` / `new TextEncoder().encode(str)`；流式分块复用同一 decoder，`decode(chunk,{stream:true})`，结束再无参 `decode()` 冲刷；严格校验传 `{fatal:true}`（抛 `TypeError`）。
  - 清空/替换子节点：`el.replaceChildren(...nodes)`，无参即清空。
  - 事件：`new Event` / `new CustomEvent(type,{detail,bubbles,cancelable,composed})`；跨 shadow 边界必须 `composed:true`。
- **取代的老写法**：`JSON.parse(JSON.stringify())`、`_.cloneDeep`；`[...a].sort()`；`reduce` 分桶；手写 `AbortController`+`setTimeout`；手工 `split('&')`；`String.fromCharCode(...bytes)`；`innerHTML=''`；`document.createEvent`/`initEvent`。
- **最小示例**：
```js
const byRegion = Object.groupBy(items, i => i.region);
const sorted = items.toSorted((a, b) => b.n - a.n);
const signal = AbortSignal.any([userCtrl.signal, AbortSignal.timeout(5000)]);
list.replaceChildren(...rows);
```
- **降级/兼容**：以上内置能力大多较新，使用前对目标环境做特性检测（如 `typeof structuredClone`、`Array.prototype.toSorted`、`Object.groupBy`、`Promise.withResolvers`、`AbortSignal.any`），缺失时保留对应旧写法作为兜底；`structuredClone` 是运行环境全局，隔离的 Node `vm.createContext({})` 沙箱中可能不存在，需显式注入。
- **坑点**：
  - `structuredClone` 不等价于 JSON 往返：不会把 `Date` 变 ISO 字符串、不调用 `toJSON`、不丢 `undefined`/函数；遇函数、Symbol、DOM 节点、`window.location`、`localStorage`、`dataset`、`getComputedStyle` 结果、`Event`、`URLSearchParams`、`FormData`、`Headers`、`Promise`、`WeakMap`/`WeakSet`、任何 `Proxy`（含 Vue `reactive`、MobX）抛 `DataCloneError`；自带可枚举函数属性的对象（含 `.toJSON`、库单例）同样抛错；类原型、方法、非枚举属性、`#private` 丢失，getter 取值一次变为普通数据属性。需要 JSON 线上规范化（Date→字符串、replacer/reviver、去掉 undefined、NaN→null）时不要替换。
  - 复制型数组方法：对字符串、`Set`、`NodeList` 等非数组可迭代对象直接调用会抛 `TypeError`，需先 `[...x]`/`Array.from`；复制方法产出稠密数组，稀疏空位变 `undefined`；类型化数组的 `toSorted` 按数值排序且返回类型化数组（普通数组默认按字符串排序），且无 `toSpliced`；`findLast`/`findLastIndex` 回调拿到的是原始正向 index，未命中返回 `-1`，与 `length-1-(-1)` 的旧算法不同。
  - `Object.groupBy` 返回无原型对象，调用 `groups.hasOwnProperty` 会抛 `TypeError`，且 `instanceof Object` 为 false；它只创建至少出现一次的键，需要预置空键、同时转换元素或做计数/求和时保留 `reduce`；它用 `String(key)` 强转键（对象变成 `'[object Object]'`），所以对象键必须用 `Map.groupBy`。
  - `Promise.withResolvers` 之后的同步抛错不会自动 reject（执行体里会），需要自己 `try/catch` 调 `reject`。
  - `AbortSignal.timeout` 的错误名是 `'TimeoutError'`（不是 `'AbortError'`）；缺参抛 `TypeError`、负值抛错；Node 中它用 unref 定时器，不会单独保持事件循环存活；会随活动重置的空闲/滑动超时仍需手写 `AbortController` + 定时器。
  - `cause` 不要原样暴露给不受信任的客户端（可能含 SQL、路径、凭据），服务端记录完整链、对外只给净化后的内容；构造后再赋 `err.cause=` 会变成可枚举属性而非规范的不可枚举属性；若调用方/测试依赖外层 `.message` 子串，保留 `${err.message}` 拼接并同时传 `cause`。
  - `URLSearchParams`：`+` 被解码为空格（字面加号要预先编码为 `%2B`）；`?debug` 与 `?debug=` 都得到 `''`；重复键 `get` 取首个、`Object.fromEntries` 取最后、`getAll` 取全部；`=` 在值中被保留（Base64 填充不会被截断）；非法百分号编码不抛错（`%ZZ` 原样、坏 UTF-8 变 `\uFFFD`）；方括号键保持扁平字面键；只剥一个前导 `?`；不要把完整 URL 直接传入；`location.hash` 需先 `slice(1)`，哈希路由要取 `?` 之后的片段；不能用来解析以分号分隔的 `document.cookie`。
  - `TextDecoder`：`String.fromCharCode` 把字节当 UTF-16 单元，会产生乱码并在约 65 KB 以上溢出调用栈；`'latin1'`/`'iso-8859-1'` 实际映射为 `windows-1252`（0x80–0x9F 解成 `€` 等字符）；BOM 默认被剥离，保留需 `{ignoreBOM:true}`；构造传给 `btoa()` 的原始 1 字节/字符二进制串时不要用 `TextDecoder`（输出含多字节字符会令 `btoa` 抛 `InvalidCharacterError`）。
  - `replaceChildren`：`el.replaceChildren('')` 会插入一个空文本节点（`childNodes.length===1`），与无参不同；清空 `<template>` 要对 `.content` 调用；它返回 `undefined`，不能链式赋值；传字符串按纯文本处理而不解析 HTML；需要保留文本/注释节点时不能用它代替只删元素的循环；传入活的 `HTMLCollection`/`NodeList`（如 `source.children`）会把源节点搬走，需复制；叶子 `Node`（`Text`、`Comment`）没有此方法；它的变更会合并成一条 `MutationObserver` 记录，并在全部移除后统一触发 `disconnectedCallback`。
  - 事件 `bubbles`/`cancelable` 默认均为 false，需要冒泡或可 `preventDefault` 要显式开启；特定事件（鼠标、键盘）用对应构造器，字典字段类型错误会抛 `TypeError`。
