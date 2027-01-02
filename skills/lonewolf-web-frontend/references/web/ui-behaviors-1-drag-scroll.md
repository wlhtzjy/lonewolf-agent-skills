# 界面交互行为速查（一）·二维平移、吸附高亮、拖拽排序与浮层拖动

覆盖：二维平移 · 滚动吸附高亮 · 拖拽排序 · 浮层拖动

---

### 二维平移（`scroll-axis-lock`）
- **场景信号**：「地图/大图/无限画布/节点图/大表格要能斜着拖」「对角滚动总被锁在横或竖」。
- **现代做法**：
  - 遇到真实滚动容器（`overflow: auto`）需自由二维平移，就在该容器自身写 `scroll-axis-lock: none`，并配 `overscroll-behavior: none`（或 `contain`），防止边缘滚动链到父页、触发侧滑前进后退/下拉刷新。
  - 容器无可聚焦子项时加 `tabindex="0"`、`role="region"`、`aria-label`，并给 `:focus-visible` 明显样式，方向键才能平移。
  - 平移一律改 `scrollLeft/scrollTop`。
- **取代的老写法**：用 `transform: translate` 平移内容；用 JS 全量接管手势；无条件写 `touch-action: none`。
- **最小示例**：
```css
.pan-viewport { overflow: auto; scroll-axis-lock: none; overscroll-behavior: none; }
.pan-viewport:focus-visible { outline: 3px solid #005fcc; outline-offset: 2px; }
```
- **降级/兼容**：【实验性·默认不用】仅最新 Chrome 支持。默认走渐进增强：不支持的浏览器忽略声明，退回默认锁轴，功能不坏。若必须全浏览器自由平移：`!CSS.supports('scroll-axis-lock','none')` 时才挂 JS——`wheel`（`{passive:false}`，`ctrlKey` 时放行以保留捏合缩放）把 `deltaX/deltaY` 加到 `scrollLeft/scrollTop`；`pointerdown`（仅主指针、主键、排除点在滚动条上）+ `setPointerCapture` + `pointermove` 反向累加；`pointerup/pointercancel` 清状态。同时在 `@supports not (scroll-axis-lock: none)` 内设 `touch-action: pinch-zoom`。
- **坑点**：该属性不继承，写在外层包装元素无效；嵌套在内的一维侧栏自动保持默认锁轴；`touch-action` 只管触摸，对触控板/滚轮无效，且设 `none` 会禁用捏合缩放（违反文字缩放要求）；JS 兜底会丢失惯性滑行，滚轮监听把滚动移到主线程；`transform` 平移会破坏滚动条、边界钳制、键盘滚动、`scroll` 事件、IntersectionObserver、滚动驱动动画。一维信息流保持默认锁轴。

### 滚动吸附高亮（`container-type: scroll-state` / `@container scroll-state(snapped)`）
- **场景信号**：「横向滑动列表里停在中间的卡片要放大/变色」「不想用 IntersectionObserver 判断当前项」。
- **现代做法**：
  - 滚动容器 `scroll-snap-type: x mandatory`；每个吸附项 `scroll-snap-align: center` + `container-type: scroll-state`。
  - 高亮样式必须写在吸附项的**后代**上（容器查询只作用于后代）：`@container scroll-state(snapped: x) { .card {...} }`；`snapped` 可取 `x|y|inline|block|both`。
  - `transition` 写在 `.card` 基础规则里（不放进查询）；整个高亮包在 `prefers-reduced-motion: no-preference` 内，`reduce` 下 `transition:none; scale:1`（颜色闪变也要关）。
  - 滚动容器加 `tabindex="0"`、`role="region"`、`aria-label`。
- **取代的老写法**：滚动事件监听算中心项；IntersectionObserver 切 class（仅作兜底）。
- **最小示例**：
```css
.carousel { display:flex; overflow-x:auto; scroll-snap-type:x mandatory; }
.carousel-item { scroll-snap-align:center; container-type:scroll-state; }
@media (prefers-reduced-motion: no-preference) {
  @container scroll-state(snapped: x) { .card { scale:1.15; background:#007bff; color:#fff; } } }
```
- **降级/兼容**：【实验性·默认不用】仅 Chromium。`@supports (container-type: scroll-state)` 包增强样式，基础态保证所有项清晰可读。关键场景兜底：`!CSS.supports('container-type','scroll-state')` 时用 IntersectionObserver，`root` 设为滚动容器，`rootMargin: "0px -49%"`（只观察中间约 2% 窄带），切 `.is-snapped`。
- **坑点**：吸附状态不进无障碍树，**不能**当作"选中/激活"表达，也别在里面放可交互元素（焦点移动会导致滚动与吸附项不一致）；焦点环对比度 ≥3:1 且与吸附高亮区分；未高亮项不得用灰度+低透明度压低对比度；这不是传统轮播（自动切换、单张展示），那类需求要用带暂停、键盘操作、完整语义的标签式实现。

### 拖拽排序（单轴列表重排，`moveBefore()` / `setPointerCapture`）
- **场景信号**：「列表项拖动排序」「横向一行拖动换序」「要键盘也能调整顺序」。不含网格/折行布局与跨列表移动。
- **现代做法**：
  - 一律真实移动 DOM 子节点，不用 CSS `order` / `*-reverse` 伪造。项内有交互控件或可选文本时，用专用拖动手柄，手柄上设 `cursor: grab/grabbing`、`touch-action: none`（仅手柄，勿扩到整项/列表）、`user-select: none`（加 `-webkit-` 前缀）；拖动期间在根元素加类设 `cursor: grabbing`（指针离开手柄后 `:active` 不再成立）。
  - 仅主按钮启动；记录起始 `pointerId`，忽略其他指针；`pointerdown` 里 `handle.setPointerCapture`，`lostpointercapture` 清理；`Escape` 取消：记录当前 rect、清掉拖动 `translate`、必要时滚回、做回位动画并播报取消。
  - 落点从布局算，不用 `event.target`（捕获后恒为手柄）：把指针钳制到容器轴向范围，与每个兄弟的布局中点比较（竖向 `offsetTop + offsetHeight/2`，需计入容器 `clientTop/scrollTop` 且容器 `position: relative`；横向用 `offsetLeft + offsetWidth/2` 与 `clientLeft/scrollLeft`，RTL 下 DOM 顺序右到左，要插到"指针已越过其中点"的第一个兄弟之前）。多容器（看板列）才用 `elementFromPoint`。
  - 拖动中不实时挪兄弟（抖动），源项留在原位，用落点标记：列表设 `data-drop`，`::before`（圆环）/`::after`（线）`position: fixed; pointer-events: none`，用 `--drop-x/y/w/h` 由邻居 `getBoundingClientRect()` 定位在间隙中央；不要用锚点定位（自动滚动时漂移），列表及祖先不能有 `transform/filter/contain`；落点等于自身位置则不显示；颜色/线宽等用自定义属性主题化，`forced-colors: active` 用 `Highlight`。
  - 提起的是真实项而非克隆：`translate` 跟随指针（叠加自动滚动增量），`position: relative`、抬高 `z-index`、轻微 `scale`、阴影、`pointer-events: none`。克隆会重复 ID、丢状态、破坏绑定。
  - 松手一次性 `container.moveBefore(item, ref)`（保留焦点、输入值、媒体、指针捕获）。所有移动（含键盘）用 FLIP：移动前记各兄弟 rect，移动后把 `translate` 从旧偏移动画到 `0 0`（要修正滚动）；松手动画先 `getAnimations().forEach(a=>a.finish())` 再量终点 rect，动画结束前保持抬起；`reduce` 下跳过动画；快速重新抓取时别让旧动画回调清掉新拖动的状态。
  - 可滚动容器：指针靠近/越过轴向边缘时用 `requestAnimationFrame` 循环自动滚动，速度随进入边缘区距离增长（边缘区 = 被拖项轴向尺寸，上限容器的 1/3）、越界后继续增加到上限、按帧时间而非固定步长；每次滚动后用最后指针位置（钳进容器）重算落点；容器禁用 `scroll-behavior: smooth`；四周留足空间防焦点环/阴影被剪（约 1rem：3px 外框+2px 偏移+`scale(1.02)`），末端空间放在最后一项的 margin 而非容器 padding（部分引擎不计 flex/grid 容器的末端内边距）；拖动结束取消循环。
  - 键盘方案三选一：①可见移动按钮或操作菜单（最佳默认，屏幕阅读器友好）；②手柄上方向键/`Alt`+方向键（浏览模式可能拦截裸方向键）；③抓取—移动—放下模式（Space/Enter 抓取，方向键沿轴移动，Space/Enter 放下，Esc 取消并还原 DOM 位置；切换 `aria-pressed`，抓取时播报可用键；手柄自身失焦就放下，忽略移动本身引发的 blur）。方向键按**视觉方向**：RTL 横排中 `ArrowLeft` 是往 DOM 后移；忽略另一轴按键；按钮方向文案/图标一致。
  - 播报：礼貌型 live region 报出"项 + 新位置"，先清空文本、延迟约 500ms 再写（否则焦点重播会吞掉播报）；仅位置真变化才报，取消也要报。
  - 视野与焦点：每次键盘移动（含 Esc 还原）与指针落下，在移动后、动画前 `item.scrollIntoView({block:'nearest',inline:'nearest'})`，再 `focus({preventScroll:true})`，项设 `scroll-margin`；键盘聚焦进项时（`focusin` 中检查 `:focus-visible`、跳过有运行中动画的项）也整项滚入视野；焦点环画在项上 `.item:has(.handle:focus-visible)`；抓取态用满不透明度+轻微 scale+阴影，避免旋转；`.handle:is(:hover,:focus-visible)` 用填充而非外框以免像第二个焦点环；操作提示文字放 DOM（`aria-hidden="true"`）不放 CSS `content`；行布局的弹性列用 `minmax(0,1fr)`。
  - 移动按钮到边界且无有效目的地时才禁用，焦点保持在手柄（或移到同项另一移动按钮）。
  - 视觉与 DOM 顺序无法一致时在 grid/flex 容器上用 `reading-flow: grid-rows`。
  - 若顺序是用户数据（优先级、播放列表、工作流），重排属必需功能，必须提供完整指针+键盘交互；仅为辅助时，无 JS 也应保持 DOM 默认顺序可读可用。
- **取代的老写法**：HTML5 原生 `draggable`/`dragstart`（触屏差、无键盘）；克隆拖影；`order` 伪排序；`elementFromPoint` 在动画中定位。
- **最小示例**：
```js
handle.addEventListener('pointerdown', e => { if (e.button !== 0) return; id = e.pointerId; handle.setPointerCapture(id); });
// 松手：移动一次
const ref = spotBefore;             // 由布局中点算出的参照兄弟，null 表示末尾
list.moveBefore ? list.moveBefore(item, ref) : (ref ? ref.before(item) : list.append(item));
```
- **降级/兼容**：`moveBefore()` 【实验性·默认不用】（Safari 无）：检测 `'moveBefore' in Element.prototype`，回退 `ref.before(item)` / `container.append(item)`，副作用：丢失指针捕获（把 `pointermove/up/cancel` 监听挂 `document`，移动后若 `hasPointerCapture()` 为假就重新 `setPointerCapture`，仅在捕获未重建时才视为结束）、聚焦后代失焦（移动后手动 `.focus()` 手柄/按钮，播报延迟约 500ms）。`reading-flow` 【实验性·默认不用】，不支持时 Tab 顺序按 DOM，需把 DOM 顺序本身排合理。`user-select` 在 Safari 需 `-webkit-user-select: none`。
- **坑点**：`touch-action: none` 扩到整项会锁死滚动；用 `event.target` 找落点会永远命中手柄；`before()` 会丢捕获与焦点；末端 padding 在部分引擎不计入滚动范围。

### 浮层拖动（面板/工具栏/对话框的自由拖动）
- **场景信号**：「悬浮面板/调色板/工具条/对话框可以拖到别处」。与列表排序不同，是二维自由定位。
- **现代做法**：
  - 专用手柄，且手柄必须是可聚焦的 `<button type="button">`，`aria-label` 写明方向键移动（如"笔记面板手柄，方向键可移动"）；样式 `cursor: grab/grabbing`、`touch-action: none`、`-webkit-user-select`+`user-select: none`，只加在手柄上。
  - 用 `position: fixed`；仅主按钮（`event.button === 0`）启动，且点击的是手柄而非其中的其他控件；`pointerdown` 记录指针到元素左上角偏移；`setPointerCapture`，`pointermove` 中先检查 `hasPointerCapture`，`lostpointercapture` 清状态。手柄可能被移除/重渲染时改用 document 级监听。可选：移动约 4px 后才进入拖动态。
  - 所有位置（指针与键盘）经同一钳制函数（限制在视口内：`max(0, innerWidth - offsetWidth)`），视口/尺寸变化后重新钳制；重布局代价大时拖动中用 `translate`，松手再写入 `left/top`。
  - 键盘：手柄聚焦时方向键移动并 `preventDefault()`，步长起点约 15px。
  - `<dialog>`/`[popover]` 先设 `margin: 0` 再设 `left/top`（默认外边距会干扰）。
  - 无障碍：必须提供不需要拖动的单指针替代（看板的"移动到列"菜单、地图的方向按钮、滑块点击轨道、面板的"停靠左/上/右/下、向左/上移动"菜单或背景网格点击）；不拖动也要能操作；视觉隐藏且页面加载时就存在的 `aria-live="polite"` 区域，播报用描述词（"已停靠左侧"），不报原始坐标，约 1 秒后清除；提供帮助按钮展示键位。
- **取代的老写法**：整块元素可拖（吞掉文本选择与内部控件点击）；`mousemove` 全局监听；HTML5 drag 事件。
- **最小示例**：
```js
handle.addEventListener('pointermove', e => {
  if (!handle.hasPointerCapture(e.pointerId)) return;
  moveTo(e.clientX - offsetX, e.clientY - offsetY);   // moveTo 内统一钳制
});
```
- **降级/兼容**：属渐进增强——无 JS 时元素与内容在合理默认位置保持可见可用；不要暴露不工作的手柄：独立握把控件默认隐藏，JS 初始化后再显示；若标题栏兼作手柄，则初始化时才加拖动样式。`user-select` 需 `-webkit-` 前缀（Safari）。
- **坑点**：拖动整体只是定位，不决定显示/关闭/层级/焦点；仅把对话框头部脚本化为可拖而无按钮，读屏用户无从知晓。
