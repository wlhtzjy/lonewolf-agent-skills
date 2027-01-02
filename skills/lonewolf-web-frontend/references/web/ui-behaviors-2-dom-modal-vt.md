# UI 交互行为（二）：动效、滚动、过渡与手势·moveBefore、模态关闭与防滚动、视图过渡、可搜索隐藏与可排序表格

覆盖：无状态丢失地移动 DOM · 保持顶层 UI 不关闭地重挂载 · 模态框的平台关闭请求 · 阻止模态框下页面滚动 · 同文档共享元素过渡 · 组件作用域视图过渡 · 可搜索的隐藏内容 · 可排序表格

---

### 无状态丢失地移动 DOM（`moveBefore()`）
- **场景信号**：「把 iframe 换个容器不要重载」「拖拽重排时输入框别丢焦点」「重排后动画不要重头播」。
- **现代做法**：改用 `newParent.moveBefore(node, referenceOrNull)`（参数同 `insertBefore`，`null` 表示追加到末尾），它是原子移动，不经过“移除再插入”。自定义元素移动时 `connectedCallback`/`disconnectedCallback` 不触发，需要响应位置变化时实现 `connectedMoveCallback()`。
- **取代的老写法**：`appendChild()`/`insertBefore()` 搬运带状态节点（iframe 重载、CSS 动画重启、焦点丢失）。
- **最小示例**：
```js
if ('moveBefore' in Element.prototype) parent.moveBefore(node, null);
else parent.insertBefore(node, null);
```
- **降级/兼容**：【新近可用】（Safari 不支持）。必须特性检测，回退传统移动，此时状态会重置。
- **坑点**：移动不能让焦点掉到 `<body>`；尽量由用户触发；有顺序含义的内容改 DOM 顺序会破坏屏幕阅读器阅读序列；移动有重要含义（如视频移到“收藏”区）时用 live region 通知。

---

### 保持顶层 UI 不关闭地重挂载（`moveBefore()` + `<dialog>`/`[popover]`）
- **场景信号**：「把已打开的弹窗/popover/全屏元素挪到另一个容器」「重排组件时弹层不能关」。
- **现代做法**：对打开中的 `<dialog>`、popover、全屏元素用 `newParent.moveBefore(el, null)`，不会关闭。
- **取代的老写法**：`appendChild()` 搬运（会让顶层元素被关闭）。
- **降级/兼容**：【新近可用】（Safari 不支持）。回退路径：先记录 `hasAttribute('open') || matches(':popover-open')`，用 `insertBefore` 移动后，再手动 `showModal()` 或 `showPopover()` 恢复。全屏元素回退后无法自动恢复。
- **坑点**：回退重开的 `<dialog>` 会重新走打开流程（焦点、`close` 事件等会重新发生）；恢复时按元素类型选 `showModal`/`showPopover`。

---

### 模态框的平台关闭请求（`<dialog closedby>`）
- **场景信号**：「Esc/手机返回键/返回手势关闭弹窗」「点遮罩关闭」。
- **现代做法**：用 `showModal()` 或声明式 `command="show-modal"` 打开 `<dialog>`，模态态默认就等价于 `closedby="closerequest"`，无需额外代码。需要点击遮罩“轻关闭”时设 `closedby="any"`。关闭按钮用 `command="close" commandfor="<id>"`。
- **取代的老写法**：手写 `keydown` 监听 Esc；自己拦截返回键。
- **降级/兼容**：`closedby`【新近可用】（Safari 不支持）。Esc 关闭本来就有，无需回退；返回键/手势和轻关闭当作渐进增强，不要自行模拟。
- **坑点**：非模态打开（`show()`）不响应关闭请求；必须始终有可见的关闭按钮；对话框内含用 Esc 的组件（菜单、combobox）要在其聚焦时自行捕获 Esc，避免误关弹窗。

---

### 阻止模态框下页面滚动（`overscroll-behavior`）
- **场景信号**：「弹窗打开后背景还在滚」「锁定 body 滚动」。
- **现代做法**：纯 CSS 两条：`dialog:modal { overscroll-behavior: contain; }`，以及 `dialog::backdrop { overflow: hidden; overscroll-behavior: contain; }`。`::backdrop` 默认 `overflow: visible`，不是滚动容器，不设 `overflow: hidden`（或 `auto`）则 `overscroll-behavior` 无效。
- **取代的老写法**：给 `<html>`/`<body>` 设 `overflow: hidden` 或 `position: fixed`（会去掉滚动条造成布局抖动、滚动位置跳回、破坏 `position: sticky`）。
- **最小示例**：
```css
dialog:modal { overscroll-behavior: contain; }
dialog::backdrop { overflow: hidden; overscroll-behavior: contain; }
```
- **降级/兼容**：对“不可滚动的滚动容器”生效【新近可用】（Safari 不支持）。**无法特性检测**——`@supports`/`CSS.supports` 对语法一律返回真，别用它判断。按渐进增强处理：不支持的引擎里，对话框内容溢出时仍能防链式滚动，`showModal()` 仍使背景 inert。
- **坑点**：`overflow: clip`/`visible` 不建立滚动容器，对 `overscroll-behavior` 无效。

---

### 同文档共享元素过渡（`document.startViewTransition()` / `view-transition-name`）
- **场景信号**：「列表缩略图点开变成详情大图」「SPA 视图切换的连续感」。
- **现代做法**：
  - DOM 更新包进 `document.startViewTransition(() => update())`。
  - 配对元素用同一个 `view-transition-name`；**同一时刻同名元素不能超过 1 个**，出现 2 个及以上则直接更新、无过渡。
  - 列表多项不能共用名字：要么给每个列表项唯一名字、点击时把被点的名字动态赋给详情元素；要么详情元素固定名字、点击时给被选中的列表项加 `.selected`（带该名），返回后在 `transition.finished` 里清除类名，否则下次导航报错。
  - 文字过渡把宽度设为 `fit-content` 防拉伸；宽高比变化的元素把 `::view-transition-old(x)`/`::view-transition-new(x)` 设 `height: 100%`，可配 `object-fit`/`object-position`。
  - 过渡结束（`finished`）后或无支持时，把焦点移到新视图标题（`tabindex="-1"`）。
- **取代的老写法**：手算位置/尺寸做 FLIP；各视图直接硬切。
- **最小示例**：
```js
if (!document.startViewTransition) { update(); }
else document.startViewTransition(() => update());
```
- **降级/兼容**：【新近可用】。不支持时直接 `update()`，且回调外的收尾（焦点、清类名）要在两条路径都执行。减少动效下 `::view-transition-group(*)`/`old(*)`/`new(*)` 设 `animation: none !important`。
- **坑点**：只给用户正在追踪的主要元素命名，别滥用；过渡基于快照，正在运行的动画会表现为暂停；过渡不管理焦点，焦点留在被隐藏元素上会丢失上下文。

---

### 组件作用域视图过渡（`element.startViewTransition()`）
- **场景信号**：「只让某个卡片/列表做过渡，页面其余部分仍可交互」「多个组件同时过渡」「过渡盖住了固定头部/popover」。
- **现代做法**：
  - 在组件根上调 `scopeEl.startViewTransition(cb)`，而不是 `document`；只有该子树被捕获，`::view-transition` 叠加层贴在该元素上，外部 fixed 元素与 `[popover]` 不被遮挡，页面可点击，多个组件可并发。
  - 子元素用 `view-transition-name: match-element`（按 DOM 节点身份自动命名）或显式名字（只需在该作用域内唯一）。重排时必须**移动现有节点**，不能 `innerHTML` 重建。
  - 作用域元素自动参与自身过渡（UA 样式给了 `view-transition-name: root` 与 `view-transition-group: contain`），若其 `overflow` 为 `hidden/scroll/clip`，`::view-transition-group-children(root)` 自动 `overflow: clip`。
  - 作用域内某个被捕获元素自己裁剪溢出并含嵌套被捕获元素时，用嵌套过渡组：该元素设 `view-transition-group: contain` + `view-transition-class`，并对 `::view-transition-group-children(.类)` 设 `overflow: clip`。
  - 外层过渡不想捕获组件内部时：组件根设 `view-transition-scope: all`，并用带名字的 wrapper 包裹组件，让外层只动画 wrapper。重复出现的组件容器建议常设 `view-transition-scope: all`。
  - 移除聚焦元素时，在更新回调里把焦点转到相邻项/控件。
  - 同一元素快速重复触发会跳过前一次并 reject `ready`，写 `transition.ready.catch(() => {})`。
- **取代的老写法**：用整页 `document.startViewTransition()` 做局部组件动画（阻塞指针、不可并发、遮挡顶层元素）。
- **最小示例**：
```js
const t = scopeEl.startViewTransition(() => updateDOM());
t.ready.catch(() => {});
```
- **降级/兼容**：元素级【实验性·默认不用】（仅 Chromium 系较新版本，Firefox/Safari 不支持）；整页视图过渡本身【新近可用】。检测 `'startViewTransition' in Element.prototype`（别用 `document` 上的检测），不支持就直接执行更新、不做动画。不推荐回退到 `document.startViewTransition()`，除非接受其代价并补上容器裁剪效果。
- **坑点**：不要对会裁剪溢出或改变自身几何的作用域元素设 `view-transition-name: none`（会关掉自动裁剪）；减少动效同样 `animation: none !important`。

---

### 可搜索的隐藏内容（`<details>` / `hidden="until-found"`）
- **场景信号**：「折叠内容也要能被页内查找搜到」「手风琴/展开更多」「深链接/文本片段定位到折叠区」。
- **现代做法**：
  - 首选 `<details>`（默认可搜索、可访问）；互斥手风琴用相同 `name` 属性。
  - 需要完全自定义样式、控制按钮在别处、或不想支持再次收起时，用 `hidden="until-found"`。命中后浏览器自动移除该属性。
  - 有关联 UI 状态（`aria-expanded`、图标旋转、关闭其他面板）时，必须监听 `beforematch`（可直接挂在该元素或用委托挂在父容器，该事件冒泡），在其中同步状态，并把其他面板重新设为 `hidden="until-found"`。
- **取代的老写法**：`display: none` / `visibility: hidden` 折叠（搜不到、读屏不可达）。
- **最小示例**：
```html
<div class="panel" hidden="until-found"><p>可被页内查找命中的内容</p></div>
```
- **降级/兼容**：`<details>`【广泛可用】；`hidden="until-found"`【新近可用】（Safari 不支持）。不要因缺支持而弃用。检测 `'onbeforematch' in HTMLElement.prototype`，不支持时移除所有 `hidden="until-found"` 展开全部（同时更新相关 aria 引用）；互斥面板回退为线性展示全部内容，并用锚点链接直达各段。
- **坑点**：边框/内边距/背景写在内层子容器上，别写在带该属性的元素上（隐藏时会留下残影或位移）；不要给它加 `display`/`visibility` 样式（会破坏原生机制，内容永久不可搜）；不要放敏感数据；不是 `.sr-only` 的替代品。

---

### 可排序表格（`aria-sort` + invoker `command` + `moveBefore()`）
- **场景信号**：「点表头排序」「表格列排序且键盘/读屏可用」。
- **现代做法**：
  - 语义：可排序列在 `<th scope="col">` 里放 `<button type="button">`（不要让 `<th>` 本身可点，也不用 `<a>`/`role="button"`）；仅**当前排序列**的 `<th>` 带 `aria-sort="ascending|descending"`，其余移除，不写 `none`，不放到按钮上；保留 `<caption>`，数据行放 `<tbody>`，只重排 body 行。排序方向图标用 `aria-hidden` 装饰图标，样式由 `th[aria-sort]` 驱动。按钮最小 24px 目标，带 `:focus-visible` 轮廓。
  - 接线：按钮 `commandfor="表格id" command="--sort"`（自定义命令必须以 `--` 开头），表格上单个 `command` 监听，`event.source` 是被激活的按钮。首次升序，再点切换方向，换列重新升序，焦点留在按钮上。
  - 比较：文本用 `Intl.Collator(undefined, {numeric:true, sensitivity:'base'})`；数字/日期/货币按数值比较，从 `data-value` 或 `<time datetime>` 取原始值，列类型用 `data-type` 声明。`Array.prototype.sort` 稳定。大表先一次性读出各行值再排序。
  - 应用：移动现有 `<tr>`（`tbody.moveBefore(row, null)` 依序全部移到末尾即可），不要重建 `<tbody>`/`innerHTML`；不能用 CSS `order` 假装排序。
  - 动画可选：`tbody tr { view-transition-name: match-element }`，用 `table.startViewTransition()`；大表跳过；减少动效下动画设 `none`。
  - 通知：不要在表格上放 `aria-live`；用一个预先存在的 `role="status"` 元素，每次排序写一条（如“按 X 排序，升序，N 行”），视觉隐藏用 `clip-path: inset(50%)` + 1px 尺寸，不要 `display:none`。
  - 窄屏：表格外包 `overflow-x: auto` 容器，`role="region"`、`aria-labelledby` 指向 caption、`tabindex="0"`，表格设 `min-inline-size`。
- **取代的老写法**：给每个按钮挂 click；`localeCompare` 循环里比较；重渲染整个 tbody；按钮文案改成“升序排序”。
- **最小示例**：
```js
table.addEventListener('command', e => { if (e.command === '--sort') sortBy(e.source); });
```
- **降级/兼容**：invoker commands【新近可用】；`moveBefore()`【新近可用】；元素级视图过渡【实验性·默认不用】。仅当 `!('commandForElement' in HTMLButtonElement.prototype)` 时，才给每个 `button[command="--sort"]` 加 click 监听（支持时 click 也会触发 `command`，无条件加会排两次互相抵消）。不要用 `pointer-events: none` 回退（按钮仍可被键盘触发却无反应）。`moveBefore`/元素级过渡缺失时退回 `insertBefore` 与无动画，排序与播报不变。无 JS 时按钮无作用，需完整可读时由脚本添加按钮。
- **坑点**：`aria-sort` 只能留在一个表头；别因格式化字符串（`12,104`、`$1.2k`）按文本排序；不要在表头按钮里描述动作。
