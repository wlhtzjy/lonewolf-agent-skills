# UI 组件现代做法·菜单栏、上下文菜单与弹出菜单

覆盖：应用菜单栏 · 上下文菜单 · 弹出菜单

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 应用菜单栏（`role="menubar"` / 预览式聚焦）
- **场景信号**：“文件/编辑/视图 菜单栏”“桌面应用式命令栏”“悬停切换相邻菜单”。网站导航或零散几个菜单按钮不适用（那是独立菜单）。
- **现代做法**：
  - 容器 `role="menubar"` + `aria-label`（不要放在 popover 上）；每个顶层触发器是其直接子元素，紧跟自己的 popover；触发器带 `role="menuitem"`。每个菜单本身按“弹出菜单”小节构建。
  - 视觉上做成无缝连续条；`aria-expanded="true"` 的触发器要有激活态样式。
  - 单一 Tab 停靠点：手写 roving tabindex（首个 0，其余 -1），**不要**把触发器放进 focusgroup（需要聚焦即预览、菜单间切换，focusgroup 不提供）。
  - 聚焦触发器 → `menu.showPopover({ source: trigger })` 预览，焦点留在触发器、不聚焦菜单项；blur 时关闭仅预览的菜单。忽略来自自身菜单内部的焦点回流和窗口切换（窗口 `blur` 置标志，`focus` 后下一 tick 清除，否则切回窗口会重开上次菜单）。
  - 键盘：左右在顶层触发器间循环并以“预览”落位（永不直接落入菜单内部）；`ArrowDown` 把预览转为打开并聚焦首项；Home/End 进入菜单首/末项；Enter/Space 交给原生 `toggle-popover`，脚本不得拦截；子菜单项无子菜单时按 ArrowRight 跳到下一个顶层预览；Tab 离开并关闭全部。
  - 鼠标：仅当已有菜单打开时，`pointerenter` 另一顶层触发器才切换（`focus({ focusVisible: false })`）；没有打开的菜单时悬停无反应。
  - 全局“焦点在外则关闭”的 `focusin` 监听要把 menubar 视为菜单系统内部，否则 Tab 到触发器会关掉刚预览的菜单。
  - 菜单栏内切换应瞬时：`[role="menubar"]:has(> [popover]:popover-open) > [popover] { transition: none }`。
- **取代的老写法**：给每个触发器各自 tabindex 的按钮行；hover 打开 + mouseleave 延时关闭的手写下拉。
- **降级/兼容**：focusgroup【实验性·默认不用】（仅 Chromium 150+）——标记里保留 `focusgroup="menu nomemory"`，`'focusGroup' in HTMLElement.prototype` 为假时给菜单容器补 `role="menu"`、按钮补 `role="menuitem"` 并手写上下/Home/End；原生存在时绝不安装。popover【新近可用】、invoker【新近可用】、`:has()`【广泛可用】（无则给 popover 加类名）。`ToggleEvent.source` 缺失时用脚本为触发器/菜单配唯一 `anchor-name`/`position-anchor`。`sign()`缺失时用 `clamp(…, var(--pointer-x)*1e6, …)` 取两端。
- **坑点**：Shift+Tab 回到哪个触发器有两种合理行为（首个/最后用过的），选一个并保持一致；验收时逐项用真键盘鼠标测：单 Tab 停靠、箭头预览、悬停切换、窗口切换不重开、Tab 离开全关。

### 上下文菜单（右键 + 可见按钮）
- **场景信号**：“右键菜单”“列表项的更多操作”“长按弹出操作”。
- **现代做法**：
  - 推荐“右键 + 始终可见的菜单按钮”两者并存；仅右键只有在“先选中，再在别处（如常驻工具栏）也能做同样操作”时才可接受；只有按钮则适用于不需要右键的场景。
  - 菜单内容按“弹出菜单”小节（popover + `focusgroup="menu nomemory"`）；每个项目一个独立菜单、ID 唯一，不跨项复用。
  - 菜单定位：`margin: 0; inset: auto; position-area: block-end span-inline-end; position-try-fallbacks: flip-inline, flip-block, flip-start`。
  - 方法 A（右键，光标锚定）：在项目内、可见按钮之前放一个 0×0 的 `position: fixed` 隐形锚点；`contextmenu` 里 `preventDefault()`；`pointerup` 里判断 `e.button === 2 || e.ctrlKey`，用物理 `left/top`（对应 `clientX/Y`）移动锚点，`popover.showPopover({ source: menuAnchor })`（必须传 source 才有隐式锚点），并把 popover 加入 `enterOnOpen`，在 `toggle` 里聚焦首个可用项。
  - 方法 B（按钮）：`<button command="toggle-popover" commandfor="…" aria-haspopup="menu" aria-expanded="false" aria-label="Actions for 项目名">`，popover 紧跟其后；列表里 `aria-label` 要含项目名使每个触发器可区分；`aria-expanded` 与 popover 状态同步。按钮压在可交互内容上时≥24×24px，否则 12px 半径内不得有其它交互元素；按钮要常驻可见（不要仅 hover/focus 才出现，语音控制和认知障碍用户会找不到）。
  - 区分触发方式：在 `beforetoggle` 里读 `event.source?.tagName` 写到属性，用 `[popover][source="button" i]` 改 `position-area`（按钮触发改 `block-end span-inline-start`）。
- **取代的老写法**：自制 `div` + `mousedown` 坐标 + 手写越界检测的菜单。
- **降级/兼容**：Anchor positioning【新近可用】（按本文通用约定处理；不支持则在 `openContextMenu` 里直接把点击坐标写成 `left/top`，按钮触发时取 `getBoundingClientRect()` 的下边/右边，注意这不处理越界）；`ToggleEvent.source`【新近可用】，缺失但有锚点定位时在各触发器上单独设 `position-area`；focusgroup【实验性·默认不用】——缺失时按需加载 focusgroup polyfill，用 `focusgroup`/`focusgroupstart` 属性而非 `focusGroup` 属性，polyfill 不感知后续显隐，隐藏项加 `focusgroup="none"`。
- **坑点**：iOS Safari 不一定支持长按触发右键事件，所以必须有可见按钮；右键检测别漏 Ctrl+点击（macOS）。

### 弹出菜单（`popover` + `focusgroup="menu nomemory"`）
- **场景信号**：“操作菜单/溢出菜单”“带子菜单的下拉”“可勾选菜单项”。
- **现代做法**：
  - 区分：命令=`<button type="button">`，去向=`<a href>`（可混用）；有方向键/Home/End/Esc 的才是“菜单”（加 focusgroup）；只是几条链接让用户 Tab 过的是导航，**不要** focusgroup、`role="menu"`、`menuitem`、`aria-haspopup="menu"`。内容不决定角色。
  - 结构：触发器 `<button aria-haspopup="menu" aria-expanded="false" commandfor="m" command="toggle-popover">`（不要用 `popovertarget`）；popover 紧跟其后（这样浏览器不加隐式 `aria-details`）；popover 内**嵌套**一层 `<div focusgroup="menu nomemory" aria-labelledby="触发器id">`（把 focusgroup 直接放在 popover 上，Chromium 会丢失键盘行为）；用 div 而非 `<menu>`；共享标记里不写 `role=menu/menuitem`（显式角色会阻止 focusgroup 推断）。子菜单是放在父 focusgroup 内、紧跟子触发器的 `popover="auto"`（绝不用 manual，嵌套才能让浏览器管理父开子关与外部点击）。
  - 无触发按钮的菜单（右键/快捷键/@提及）用 `showPopover({ source })`，source 是菜单所属元素；要在某点打开则用一个 0×0 `position: fixed` 占位锚点（紧挨菜单前，每次开启时设 `left/top`），用 `aria-label` 命名。
  - 定位：顶层 `[popover]:has(> [focusgroup~="menu"]) { position-area: block-end span-inline-end; position-try-fallbacks: flip-block, flip-inline, flip-block flip-inline; inset: auto }`；子菜单 `[focusgroup~="menu"] > [popover] { position-area: inline-end span-block-end; position-try-fallbacks: flip-inline, flip-block, --below }`，`@position-try --below { position-area: block-end span-inline-end; margin-inline-start: 1rem; min-inline-size: 0; max-inline-size: calc(100% - 1rem) }`——`--below` 必须放最后，且要让子菜单能缩到区域内（否则差几像素放不下就被静默跳过，盖住触发器）。
  - 动画（可选）：<150ms，仅 `opacity` + 小 `translate`，no-preference 内；关闭用基础规则，打开用 `:popover-open` 规则更快（约 .1s）并写 `@starting-style`（否则只有关闭有动画）；`display, overlay` + `allow-discrete`。焦点在 `toggle` 里移动，所以动画不延迟键盘用户。
  - 键盘与焦点：触发器是普通按钮，Tab 聚焦不打开；Enter/Space/click 原生切换，脚本不得拦截；**键盘**打开才进入首个可用项；`ArrowDown` 在触发器上若关闭则打开，并聚焦首项；指针点击关闭的触发器只打开、焦点留在触发器；点击已打开的触发器关闭（子菜单触发器已知差异：原生菜单只开不关，可接受）；指针经过菜单项→聚焦它（无焦点环）；上/下在可用项间移动，Home/End 首末；子菜单触发器聚焦（键盘或延迟后的指针）→预览（`showPopover({source: trigger})`，焦点留在触发器，`aria-expanded="true"`，移到兄弟项关闭预览）；预览态按 Enter/Space 关闭预览；ArrowRight 打开并聚焦子菜单首项；ArrowLeft/Esc 只关当前子菜单并把焦点还给其触发器，父菜单保持；顶层 Esc 关闭并还焦点；Enter/Space 激活命令并关闭全部；Tab 离开菜单系统且不得陷阱。
  - 实现要点：①只有一条打开路径——键盘打开调用 `trigger.click()`，用 `enterOnOpen` WeakSet 标记，`toggle` 里再进入；指针打开时 `toggle` 里把焦点给触发器（无焦点环，因为 `pointerdown` 阻止了聚焦，后续方向键仍要可用）；②焦点移动放在 `toggle` 而非 `command`（`command` 先于打开触发）；③HTML 只对栈中第一个 `popover="auto"` 还原焦点，子菜单关闭前自己先聚焦其触发器再 `hidePopover()`；④不要覆盖 `focusVisible`；⑤在子菜单里对 Esc/ArrowLeft 调 `stopPropagation()`，否则父级监听把它一起关了；⑥`aria-expanded` 只在 `toggle` 里设；⑦命令激活后隐藏根菜单并还焦点（指针激活不显示焦点环），勾选项等约 300ms 再关以便看见对勾；触发器仅在 `:focus-visible` 时显示激活样式；⑧document 级 `focusin` 在焦点落到菜单系统之外时关闭全部。
  - 指针“安全三角”：仅 `matchMedia('(hover: hover)')`；子菜单触发器 `pointerleave` 且子菜单已开时启动（跳过 `--below` 子菜单，它没有侧边缘）；在子菜单上设 `--pointer-x/--pointer-y`（相对子菜单盒的 px）和 `data-bridge`；CSS 给子菜单 `overflow: visible`，`::before` 向外延伸 `100vw/100vh`，用 `clip-path: polygon()` 画从离开点到近侧边两角的三角，留 `--bridge-slack: 5px` 余量，顶点**不跟随**指针（否则每次移动都成方向判定，一偏线就关）；桥上移动目标是子菜单本身，在那里监听：朝子菜单移动保持，静止约 300ms、水平远离、到达某项或子菜单关闭时移除；悬停聚焦要加守卫：若 `elementFromPoint` 不在该项内就别聚焦（离开触发器那一次移动是在桥建立前命中的兄弟项）。
  - 对齐：固定宽度的前导槽放图标/对勾（`::before { flex:none; inline-size: var(--menu-icon-size) }`），尾部提示 `margin-inline-start: auto`；**不要**对行用 `subgrid`（额外内联子元素会成独立网格项）；快捷键文本若仅重复已有按键则 `aria-hidden`。
  - 分隔符与勾选：组之间用 `<hr>`（原生 separator，不可聚焦），不要样式 div；布尔项 `<button role="menuitemcheckbox" aria-checked>`（共享标记里唯一显式写角色的地方）；单选 `role="menuitemradio"` 放进带 `aria-label` 的 `role="group"`；Enter 切换并关闭，Space 切换并保持打开，radio 两键都关；对勾用 `[aria-checked="true"]::before` 渲染，选择器优先级不得低于基础 `::before` 规则，否则空 content 胜出。
  - 提子菜单触发器不能兼作命令；默认动作放成子菜单首项或旁边单独命令项。
  - 未覆盖：激活闪烁反馈、预输入（typeahead，focusgroup 无；需要就按可打印键匹配当前层可用项，别拦截 Space）。
  - 验收：Tab 到触发器不开；ArrowDown 打开并进入；Esc 一次关一层并还焦点；Tab 关闭全部；指针点击打开后焦点在触发器无环、ArrowDown 可进入、再点关闭；点命令后全关且触发器无焦点环；从子菜单触发器中部斜向移到子项不关、移到无关兄弟则关；375px 宽下子菜单不盖住自身触发器；对勾可见；无控制台错误，触发器上没有 `popovertarget`/`popovertargetaction`/`aria-details`。
- **取代的老写法**：`ul` + hover 显示 + 手算坐标；每个菜单自己写 roving tabindex。
- **降级/兼容**：focusgroup【实验性·默认不用】（Chromium 150+）——标记保留，`!('focusGroup' in HTMLElement.prototype)` 时给容器补 `role="menu"`、无角色按钮补 `role="menuitem"`，在容器上以捕获方式处理上/下/Home/End：只算本组项目（`item.closest('[focusgroup]') === group`，排除嵌套子菜单、过滤 disabled/`aria-disabled`），`preventDefault()`+`stopImmediatePropagation()`；勾选项、`<hr>`、`role=group` 不动；原生存在时绝不安装。popover polyfill 无法完全模拟顶层，别让菜单成为子菜单的包含块：`translate/filter/transform/scale` 打开动画包进 `@supports selector(:popover-open)`。锚点定位无支持时绝不能让菜单居中：用 `@supports (position-area: block-end)` 门控，并在脚本里于 `toggle` 时算 `left/top`（顶层在触发器下方，子菜单在侧边，必要时翻转并夹在视口内）。`ToggleEvent.source` 缺失（旧实现中 `showPopover({source})` 不建立隐式锚点）→脚本给触发器/菜单配唯一 `anchor-name`/`position-anchor`。`sign()`缺失→用 `clamp(100vw, 50% + var(--pointer-x)*1e6, 100% - 100vw)` 替代 `--bridge-edge`，并把顶点微调同样用 `clamp(-1*slack, var(--pointer-x)*1e6, slack)`。invoker 缺失→改 `popovertarget`，在 `enterOnOpen` 标记里排除由指针按下的触发器（`pointerTrigger`）。
- **坑点**：窄屏 `--below` 会盖住触发器下方兄弟项，是接受的取舍；`:has()` 缺失（已很老）可改给菜单 popover 加类名。
## 最小示例（popover 弹出菜单）

```html
<button type="button" popovertarget="file-menu">文件</button>
<div id="file-menu" popover role="menu" aria-label="文件">
  <button role="menuitem" type="button">新建</button>
  <button role="menuitem" type="button">打开</button>
  <hr role="separator">
  <button role="menuitem" type="button">导出</button>
</div>
```

popover【新近可用】：不支持时以 `hidden` + 点击外部关闭的普通面板回退；菜单项用原生按钮获得键盘可达，Esc 关闭由 popover 自带，回退实现需自行补。上下文菜单另需拦截 `contextmenu` 并定位，见正文。
