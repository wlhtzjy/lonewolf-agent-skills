# 界面交互行为速查（一）·按钮命令、声明式对话框、兴趣触发与轻触关闭

覆盖：自定义按钮命令 · 声明式对话框与弹出层控制 · 兴趣触发动作预览 · 兴趣触发提示 · 对话框轻触关闭

---

### 自定义按钮命令（`command` / `commandfor`）
- **场景信号**：「按钮控制别的元素，但不想给每个按钮绑 click」「自定义动作如旋转/放大/重置」。
- **现代做法**：
  - 按钮写 `commandfor="目标id"` 与 `command="--动作名"`（自定义命令**必须**以 `--` 开头）。
  - 在**目标元素**上监听 `command` 事件，用 `event.command`、`event.source`（触发按钮）；可用命令名到处理函数的映射表。
  - 手动维护 ARIA：展开类用 `aria-expanded`；切换类用 `aria-pressed`；打开 menu/listbox/tree/grid/dialog 用 `aria-haspopup`（值为角色）；按钮激活后要禁用时用 `aria-disabled="true"` 而非 `disabled`（避免丢焦点）。
- **取代的老写法**：每个按钮各自 `addEventListener('click')` 再 `getElementById`；`data-action` 手写委托。
- **最小示例**：
```html
<button commandfor="box" command="--spin">Spin</button>
<div id="box"></div>
<script>box.addEventListener('command', e => {
  if (e.command === '--spin') e.source?.setAttribute('aria-pressed', e.target.classList.toggle('spun'));
});</script>
```
- **降级/兼容**：【新近可用】。检测 `'commandForElement' in HTMLButtonElement.prototype`，缺失才动态 `import` 对应 polyfill（它完整支持 `--` 命令且派发同样的 `command` 事件，但不管理 ARIA）。不想引 polyfill 时手写：缺 `globalThis.CommandEvent` 就自定义一个带 `source/command` 的 Event 子类，`document` 上 `click` 委托（`defaultPrevented` 则跳过；用 `composedPath` 找 `button[commandfor]`；用 `button.getRootNode().getElementById` 解析目标），再向目标派发 `command` 事件。
- **坑点**：`command` 事件**不冒泡**，必须直接挂目标上（多个目标可在祖先上用 `{capture:true}`）；`commandfor` 只能指向同一树（同文档或同 shadow root）；目标可能在 shadow root 内时用 `event.composedPath()[0]` 取代 `event.target`；自定义命令没有任何内置语义与状态。

### 声明式对话框与弹出层控制（`command="show-modal|toggle-popover|…"`）
- **场景信号**：「点按钮打开/关闭对话框或弹出层，别写 JS」。
- **现代做法**：
  - popover：`<button commandfor="p" command="toggle-popover">` 对应 `<div id="p" popover>`；分开控制用 `show-popover` / `hide-popover`（`show-popover` 再点不会关闭）。
  - 模态框：`command="show-modal"` 打开，内部按钮 `command="close"` 关闭。
  - 在 popover 内部点隐藏按钮会丢焦点，需用脚本把焦点还给触发按钮。
  - 在 `<form>` 内（含 `<form method="dialog">`）的命令按钮必须显式 `type="button"` 才会执行命令；`type="submit"` 只提交不执行；不写 `type` 在表单里什么都不做。不要在 `<form method="dialog">` 里放 `command="close"` 按钮，二选一。
- **取代的老写法**：`onclick` + `showModal()/showPopover()`；手动同步 `aria-expanded`。
- **最小示例**：
```html
<button commandfor="dlg" command="show-modal">打开</button>
<dialog id="dlg"><button type="button" commandfor="dlg" command="close">取消</button></dialog>
```
- **降级/兼容**：命令【新近可用】，popover【新近可用】。检测 `'commandForElement' in HTMLButtonElement.prototype`（不要检测 window/document），缺失才动态 `import` invokers polyfill（打包器直接导入包名，否则 CDN 的 ESM 链接）。该 polyfill 不会像原生那样处理按钮 ARIA 状态，需在 `command` 监听里手动同步。popover polyfill 的检测、`:popover-open` 写法、`@supports not selector(:popover-open)` 预隐藏同上节。
- **坑点**：同一按钮对同一 popover 不可同时写 `popovertarget` 与 `commandfor`（会双重切换）；`command` 事件不冒泡须直接挂目标上。

### 兴趣触发动作预览（`interestfor` / `interest` & `loseinterest` 事件）
- **场景信号**：「悬停/聚焦某个按钮时预览其效果（滤镜、主题等），还没提交」。
- **现代做法**：
  - 在按钮或链接上写 `interestfor="目标id"`（一个源只能指一个目标，一个目标可有多个源）；在目标上监听 `interest` / `loseinterest`（`InterestEvent`，`event.source` 是触发源），前者应用预览（如 `dataset.preview = source.dataset.effect`），后者撤销。
  - 样式用 `:interest-source` / `:interest-target`；延迟用 `interest-delay-start`、`interest-delay-end`（或简写 `interest-delay`），如 `0.2s / 0.1s`；已有一个预览打开且用户可能快速扫过多个触发源时，把起始延迟设为 `0s`。
- **取代的老写法**：`mouseenter/mouseleave` + `focus/blur` 成对手写；`:hover` 单独驱动。
- **最小示例**：
```html
<button interestfor="t" data-effect="A">效果 A</button><div id="t"></div>
<script>t.addEventListener('interest', e => t.dataset.preview = e.source.dataset.effect);
t.addEventListener('loseinterest', () => delete t.dataset.preview);</script>
```
- **降级/兼容**：【实验性·默认不用】（仅 Chromium）。需条件加载 `interestfor` polyfill（优先打包而非 CDN）：检测 `"interestForElement" in HTMLButtonElement.prototype`，缺失才加载。polyfill 下伪类写成 `:is(:interest-source, .interest-source)`、`:is(:interest-target, .interest-target)`；延迟需通过自定义属性中转：`--interest-delay-start: .2s; interest-delay-start: var(--interest-delay-start)`（结束延迟同理）。
- **坑点**：预览只能呈现别处也能获得的次要信息，不得作为获取信息的唯一方式（辅助技术用户可能无法感知）；**不要**用 live region 播报预览的应用/撤销（指针扫过或 Tab 经过就会触发，只会成噪音）。

### 兴趣触发提示（`popover="hint"` + `interestfor` 的 tooltip / toggletip）
- **场景信号**：「图标按钮悬停显示说明」「术语释义」「表单字段补充说明」「问号/i 图标点开说明」。
- **现代做法**：
  - 选型：tooltip=对控件本身的简短澄清（错过代价小）；toggletip=用户可能想看但不必每次都看、或超过一个短语的说明（给一个显式可见的 "i/?" 按钮，触屏与读屏都能找到）；多数人行动时必需的信息（密码规则、要复制的值）直接内联。
  - 提示元素 `<div popover="hint" id="tip">`（打开时只收起其他 hint，不影响 auto/manual；自带轻触关闭与嵌套处理）；触发器是带 `interestfor="tip"` 的 `<button>` 或 `<a>`，且要有可见的"这里有更多信息"的提示标识。
  - 定位：悬停打开时触发器自动成为隐式锚点，无需 `anchor-name`/`position-anchor`：`position-area: block-start; position-try-fallbacks: flip-block; inset: auto; margin: 0`（覆盖 UA 居中）。
  - 无障碍（浏览器与读屏尚未一致暴露，需显式补 ARIA）：提示文字与触发器可访问名称相同 → 什么都不加；触发器无可见名称（纯图标且无 `aria-label`）→ `aria-labelledby` 指向提示；提示还会被激活触发（toggletip 或只为提示存在的按钮，用 `popovertarget` + `popovertargetaction="show"`）→ 提示 `role="tooltip"` + 触发器 `aria-expanded` 随 `toggle` 事件同步，提示紧跟触发器之后；触发器激活时另有动作（链接、有自身动作的按钮）→ 提示 `role="tooltip"` + 触发器 `aria-describedby`，**绝不**加 `aria-expanded`。已用 `aria-expanded` 表示别的含义的控件（如菜单按钮）不要再挂这类提示。
  - 用一个小脚本统一接线而不是手写属性：DOM 解析后立即运行（不要等 polyfill，它只在 `load` 时接线且不给纯文本 hint 加 `role="tooltip"`），暴露可重复调用的函数以处理后插入内容；遍历 `[interestfor]` 且目标为 `popover="hint"`，规范化空白后与触发器可访问名称（`aria-labelledby` 目标 → `aria-label` → 文本含图片 `alt` → `title`）比较，相同不处理，否则给提示补 `role="tooltip"`（无角色时），再按上面规则补 `aria-labelledby` / `aria-expanded` / `aria-describedby`（作者已有的 ARIA 优先，不覆盖）；用 `document` 上**捕获**阶段的 `toggle` 监听同步脚本接管的触发器的 `aria-expanded`。
  - toggletip：`<button type="button" interestfor="x" popovertarget="x" popovertargetaction="show" aria-label="关于运费的更多信息">?</button>` + 紧随其后的 `<div id="x" popover="hint">`。用 `show` 而非默认 `toggle`（悬停多半已打开，点击会反而关掉）；保持 `hint`（悬停不会关掉已开的菜单）。
  - WCAG 1.4.13：可关闭（Esc，popover 原生支持）、可悬停（指针可移入提示内容）、持久（直到触发移除/用户关闭/内容失效）。
- **取代的老写法**：`title` 属性；`mouseenter/focus` 手写显隐；手算定位的 tooltip 库；`aria-describedby` 满天飞。
- **最小示例**：
```html
<button interestfor="tip" aria-label="加粗">B</button>
<div popover="hint" id="tip">加粗</div>
<style>[popover]{ position-area:block-start; position-try-fallbacks:flip-block; inset:auto; margin:0; }</style>
```
- **降级/兼容**：`interestfor` 【实验性·默认不用】（仅 Chromium，polyfill 加载与 CSS 伪类/延迟写法同上节）；popover 【新近可用】（polyfill 同 `references/web/ui-behaviors-1-animation.md` 顶层元素一节）；`popover="hint"` 【实验性·默认不用】（Safari 无）；锚点定位【实验性·默认不用】（Firefox 无）。
  - `hint` 不支持时值退化成 `manual`：键盘聚焦打开的提示可能在指针悬停打开第二个后仍留着，需在失去兴趣时显式关闭。toggletip 会因点击打开而永不关闭，需在 `beforetoggle` 中（浏览器在该事件之后读取类型；改已打开 popover 的类型会把它关掉）把类型改成 `auto`。`beforetoggle` 不冒泡，用 `document` 捕获监听；检测法：新建 div 设 `popover = "hint"`，读回不是 `"hint"` 即不支持。
  - 锚点定位 polyfill（`@oddbird/css-anchor-positioning`）：检测 `CSS.supports("anchor-name: --a")`，缺失才加载；它不支持隐式锚点，必须给每个触发器唯一 `anchor-name` 并给提示配 `position-anchor`；不支持 `position-area` 配 `position-try-fallbacks`，改用 `inset: auto; top: anchor(bottom); left: anchor(left)`；被 polyfill 处理的规则**不要**包进 `@supports`（无原生支持的浏览器会判假并丢弃该块）。不引 polyfill 时：别无条件对 `[popover]` 设 `inset:auto; margin:0`（无锚点支持时会把它丢在 (0,0) 或压住触发器），要放进 `@supports (position-area: block-end)`，或提供 `@supports not` 的底部固定条等替代布局。
- **坑点**：`toggle` 事件不冒泡，监听必须捕获；以 `toggle` 为准同步 `aria-expanded`（Esc/轻触/其他触发器都能关闭，多个触发器可共享一个提示），不要从 `interest/loseinterest` 同步；隐藏的 popover 本就是合法的 `aria-describedby/labelledby` 目标，别强行展开或重复文字；不要加 `aria-haspopup` 或 live region；绝不在 `interest` 时把焦点移进提示（仅悬停/聚焦就触发，违反 WCAG 3.2.1）；部分读屏（如 NVDA 浏览模式）不读描述，作为描述暴露的提示只能承载"错过无妨"的内容。

### 对话框轻触关闭（`closedby="any"`）
- **场景信号**：「点遮罩/外面关闭模态框」「点背景关弹窗」。
- **现代做法**：`<dialog closedby="any" aria-labelledby="...">` 并用 `showModal()` 打开。取值：`any`=轻触+关闭请求（Esc）+开发者调用；`closerequest`=关闭请求+开发者调用（模态默认）；`none`=只有开发者调用。遮罩用 `dialog::backdrop { background: rgba(0,0,0,.5); backdrop-filter: blur(2px) }`。必须始终提供可见的关闭按钮，并给对话框可访问名称。关闭前要做的关键逻辑监听 `close`/`cancel`，不要靠 `click`。
- **取代的老写法**：给 dialog 绑 click 并手算点击是否在内容外。
- **最小示例**：
```html
<dialog id="d" closedby="any" aria-labelledby="t"><form method="dialog"><h2 id="t">反馈</h2><button>关闭</button></form></dialog>
<button onclick="d.showModal()">打开</button>
```
- **降级/兼容**：【新近可用·Safari 无】。检测 `'closedBy' in HTMLDialogElement.prototype`，缺失就必须兜底：在 dialog 上监听 `click`，只处理 `event.target === dialog`（点在遮罩或内边距时目标是 dialog 本身），再用 `getBoundingClientRect()` 判断坐标是否落在内容盒内，落在盒外才 `dialog.close()`。
- **坑点**：非模态（`show()`）没有遮罩，`closedby` 无意义；必须用 `showModal()` 才有顶层、焦点陷阱与 Esc 处理；对话框内若有用 Esc 的组件（菜单、组合框），聚焦时要自己捕获 Esc，避免误关整个对话框。
