# UI 组件现代做法·对话框、悬浮预览卡、功能导览与 Toast

覆盖：对话框 · 悬浮预览卡 · 功能导览提示 · 持久 Toast 通知

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 对话框（`<dialog>` / `command="show-modal"` / `closedby`）
- **场景信号**：“弹窗”“确认删除”“模态框”“灯箱”“查找栏/侧边面板”。
- **现代做法**：
  - 选型（按序命中即用，拿不准用规则1）：①打断并阻塞页面→模态 `<dialog>`，声明式 `command="show-modal" commandfor="id"` 或脚本 `showModal()`；②用户继续操作页面（查找栏、检查器）→`<dialog popover="auto|manual">` 或 `dialog.show()`（不进顶层时），必须带可见关闭按钮，不要 `showModal()`；③菜单/下拉/提示/hovercard/toast 不是对话框→普通元素 + `popover`。
  - 原生模态已提供：页面惰性、焦点包含、顶层、`::backdrop`、Esc 与返回手势、焦点回到触发者。**不要**加 `role="dialog"`、`aria-modal`、焦点陷阱、手动 `inert`、Esc 处理，也不要用 `show()`/`open` 属性开模态，不要自己写焦点归还。
  - 防止背景滚动，两条都要写：`dialog:modal { overscroll-behavior: contain }` 和 `dialog::backdrop { overflow: hidden; overscroll-behavior: contain }`（backdrop 默认不是滚动容器，会忽略 overscroll）。**不要**对 html/body 用 `overflow:hidden` 或 `position:fixed`。
  - 命名：`aria-labelledby` 指向标题，无可见标题用 `aria-label`；模态内主标题用 h1，标题层级一致；`autofocus` 放在主控件/首个字段，破坏性确认里放在安全操作（取消/保留）上。关闭控件用原生 `button`。
  - 关闭方式：`<form method="dialog">` 按钮或 `command="close"`；`closedby`——`closerequest`（仅 Esc，模态默认）、`any`（点外部也关）、`none`（仅开发者关闭，如有未保存修改）。取消按钮要走“未保存检查”就用 `command="request-close"`/`requestClose()`（先触发 `cancel`，忽略 `closedby`）。
  - 钩子：在 `close` 里读 `dialog.returnValue` 判断按了哪个按钮，读完立刻重置 `''`（Esc 不设值，各浏览器是否清除旧值不一致），空串=未选择即关闭。`cancel` 可拦截 Esc 与 request-close，但无用户激活的重复 Esc 不能指望 `preventDefault()`。
  - `cancel` 被阻止时要告诉用户为何没关：显示可见消息，并由接收焦点的控件（如“放弃”）用 `aria-describedby` 引用；预留消息空间（`visibility` 而非 `display/hidden`），破坏性按钮加在不会让既有按钮位移的位置，避免二次点击误丢数据。
  - 样式：`dialog:modal` 选模态专属；**不要**无条件给 `dialog` 设 `display`（覆盖关闭态），用 `dialog[open]`。非模态对话框要显示在内容少的位置，避免完全遮挡获焦元素（WCAG 2.4.11）。
- **取代的老写法**：`div[role=dialog]` + 手写焦点陷阱 + body 锁滚；`.show()` 配遮罩层。
- **最小示例**：
```html
<button type="button" command="show-modal" commandfor="c">删除</button>
<dialog id="c" aria-labelledby="t"><h1 id="t">删除此项？</h1>
  <form method="dialog"><button value="cancel" autofocus>取消</button><button value="delete">删除</button></form>
</dialog>
```
- **降级/兼容**：`closedby`【新近可用】（Safari 无）——无则仍可 Esc/返回手势关闭，仅丢失点外部关闭；`closedby="none"` 同样被忽略，所以未保存保护必须写在 `cancel` 处理里。需要点外部关闭时：`!('closedBy' in HTMLDialogElement.prototype)` 则对 `dialog[closedby="any"]` 手动监听——用指针坐标与 `getBoundingClientRect()` 判断（不能看 `event.target`，对话框自身 padding 也是 target），要求 pointerdown 与 pointerup 都在外部才关闭（避免文本选择拖到遮罩误关）。`overscroll-behavior`【新近可用】（Safari 无）按增强处理，别用 `@supports` 检测（非滚动容器会误报支持），也别回退到 body 锁滚。invoker commands【新近可用】——缺失时 `if (!('commandForElement' in HTMLButtonElement.prototype))` 加载对应 polyfill，绝不无条件加载。
- **坑点**：`display` 无条件覆盖会让关闭的对话框一直可见；`returnValue` 不重置会串值。

### 悬浮预览卡（`interestfor` + `popover="hint"`）
- **场景信号**：“鼠标悬停链接显示预览卡片”“文章/用户预览”。纯文本无交互提示用工具提示方案。
- **现代做法**：
  - 触发器 `<a href interestfor="卡片id">`，卡片 `<div id popover="hint">`（hint 不会关掉已打开的无关菜单）。卡片里不必再放重复的目标链接。只放**补充**信息（点击链接也能得到的预览），不放仅此一处才有的内容。
  - 定位：`position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline`（隐式锚点来自 interestfor）。
  - 延迟：默认约 0.5s；用 `interest-delay: 0.2s 0.1s`（start end）调整；已有预览打开时让后续触发器起始延迟为 0：`.container:has(> li > a:interest-source) [interestfor] { interest-delay-start: 0s }`（选尽量小的近邻容器避免 `:has()` 性能问题）。
  - 入场/出场动画：`@starting-style` 定义入场，transition 含 `opacity, transform, display, overlay`，`allow-discrete` 单独声明，整体放进 no-preference。
  - 无障碍（规范会自动接线但各平台未一致，必须用一段脚本显式补 ARIA，且在 DOM 解析后立即扫描一遍并可对新增内容重复调用，不能等 `focus`/`interest` 或 polyfill 的 load）：对每个目标为 hint 的触发器，规范化空白后比较“提示文本”与触发器可访问名；相同则什么都不加；否则给 hint 补 `role="tooltip"`（无角色时）。触发器无名称→`aria-labelledby` 指向 hint（已有则不动）；否则若触发器激活时也会打开它（有 `popovertarget`/`commandfor`）→`aria-expanded`=当前 `:popover-open` 状态（已有则不动）并记下脚本拥有的触发器；其余→`aria-describedby` 指向 hint，**永远不加** `aria-expanded`（链接会被读成“折叠”，但 Enter 是导航）。在 document 上用**一个捕获**的 `toggle` 监听同步脚本拥有的触发器的 `aria-expanded`（以 popover 为真相源，Esc/轻关闭/别的触发器都可能关它，多个触发器可共享一个 hint）。
  - 禁止：兴趣触发时移动焦点（`autofocus`/`focus()` 违反 WCAG 3.2.1）；给 hint 加 `aria-haspopup` 或 live region；覆盖作者已写的 ARIA；强行显示隐藏的 popover 来当 describedby 目标（隐藏的 popover 本就是合法目标）；把激活型 hint 挂到已用 `aria-expanded` 表示别的含义的控件（如菜单按钮）上。
  - 可选：跨文档 View Transition 让预览卡“变形”到目标页——两页都 `@view-transition { navigation: auto }`，只在 `[popover]:popover-open` 内赋 `view-transition-name`（避免重复命名），目标页用 `<link rel="expect" href="#main-content" blocking="render">` 等关键内容解析后再渲染首帧；默认 `::view-transition-group(*) { animation-duration: 0s }`，仅 `.morph` 类给 0.4s，`::view-transition-new(.morph):only-child` 设 0s。
- **降级/兼容**：Interest invokers【实验性·默认不用】（仅 Chromium）——检测 `"interestForElement" in HTMLButtonElement.prototype`，缺失才动态加载 interestfor polyfill（优先打包而非 CDN）；加载前先跑上面的 ARIA 脚本。polyfill 下伪类改为 `:is(:interest-source, .interest-source)`、`:is(:interest-target, .interest-target)`，延迟属性需经 CSS 变量：`--interest-delay-start: .2s; interest-delay-start: var(--interest-delay-start)`。`popover="hint"`【实验性·默认不用】——不支持的浏览器把 `"hint"` 当作 `manual`，键盘聚焦打开的卡片可能在鼠标悬停打开第二张时仍留着，需在失去兴趣时自行关闭；popover polyfill 不支持 hint。锚点定位无原生支持时按通用约定二选一。跨文档 view transition【实验性·默认不用】（Firefox 无），不支持时就是普通跳转。因触发器是正常 `<a href>`，没有任何支持时点击仍可导航。
- **坑点**：NVDA 浏览模式默认不读描述，所以 hint 只能放“错过也无妨”的内容；`toggle` 不冒泡必须捕获。

### 功能导览提示（`popover="manual"` + 锚点）
- **场景信号**：“新功能引导气泡”“首次使用的导览步骤”，需非模态、用户操作其它地方时不消失。
- **现代做法**：
  - `<dialog id popover="manual" aria-labelledby>`（或带 `role="dialog"` 的容器）以标题开头，含明确“Got it/Close/Next”按钮 `popovertarget` + `popovertargetaction="hide"`；各步骤之间没有显式关联，关掉一步不代表要立刻看下一步。
  - 目标元素 `anchor-name`，导览 `position-anchor` + `position-area: right center; inset: auto; margin: 1rem`。
  - 首次 onboarding 时：`showPopover()` 后把其余文档（如 `main`）设 `inert`（导览不能是它的子元素，否则也被惰性化），结束后移除；**必须**程序化把焦点移入弹层的按钮，避免焦点遗弃。
  - **不要在页面加载时抢焦点**：用户进入页面有自己的目标，新功能提示是补充信息。弹层在 DOM 中放在相关控件**之前**，关闭后焦点回到该控件。
  - 内容要能独立理解（别写 “New feature. Click here”，写 “New chat functionality. Start a chat to review items with fellow members”）。放大 200%、文本间距调整、320×256 视口都要可见（WCAG 1.4.4 / 1.4.12 / 1.4.10）。非模态弹层可能在控件获焦时完全遮挡它（2.4.11）：调整位置，或在不再相关时关闭。
- **取代的老写法**：用 `div` + 绝对定位 + 遮罩的 tooltip 库；`popover="auto"`（点别处即关）。
- **降级/兼容**：popover【新近可用】；锚点定位按通用约定（Option 2 用 `@supports (position-area: …)` 门控 `inset:auto/margin:0`，不支持时回到居中或固定底部条）。
- **坑点**：`popover: manual` 写在 CSS 里并无意义，必须是 HTML 属性；`inert` 与导览弹层不能是祖先关系。

### 持久 Toast 通知（`popover="manual"` + `ariaNotify()`）
- **场景信号**：“提交成功的提示条”“收到新邮件通知”“可堆叠的消息提示”。
- **现代做法**：
  - 适用：非关键的补充结果信息；需要立即处理的改用行内横幅/对话框。要少用，因为做对无障碍很复杂。
  - 优先**持久**（点关闭才消失）；仅高频低重要事件才自动消失——此时务必保证信息在别处也能获得，并且焦点在 toast 内控件上时暂停自动消失，直到焦点离开。
  - 必须 `popover="manual"`；用一个固定容器 `<div role="region" aria-label="Notifications">` 一致地承载（顶层 popover 忽略父级 z-index，需逐个定位或放在共同布局组里）；用 `ariaNotify()` 只播报可见文本（不含控件名），有除关闭外的操作时在末尾追加 “Actions available”；提供 `popovertargetaction="hide"` 的关闭按钮，键盘可聚焦但出现时**不抢焦点**；手动关闭当前聚焦的 toast 时，焦点移到栈里下一个，没有则回到之前的位置或触发控件。
  - 动画：`allow-discrete` 单独声明；reduced-motion 下无动画版本。放大 200%、文本间距、320×256 重排均需可见。
  - 不要：在会发生焦点重定向的场景弹 toast（可能打断播报）；在模态对话框里用 toast；模态打开期间在后台弹 toast（压到对话框关闭后）；放“toast 之外没有永久入口”的操作控件。
  - 可选增强：提供历史 toast 列表；允许自定义哪些通知；用可关闭的短提示音等第二通道提示放大镜用户。
- **取代的老写法**：`position: fixed` 的 div 堆叠 + `setTimeout` 自动消失；无地标、无播报。
- **降级/兼容**：`ariaNotify()`【新近可用】——缺失时在页面加载时就存在的容器里放 `aria-live="assertive"`，需要时再向里写消息，并在其前放一段视觉隐藏的上下文文字（如 “Screen reader announcements”），因为内容会留在 DOM 里，浏览时用户会读到。popover【新近可用】。锚点定位【实验性·默认不用】（按通用约定）。`sibling-index()` 缺失→用相邻选择器手动加 margin（`popover + popover { margin-top: 1rem }`）。`transition-behavior` 缺失→用 JS 加类做进出场动画。
- **坑点**：toast 在顶层，不受模态对话框的 inert 保护/影响，却也会被遗漏；别把它放进对话框里。
