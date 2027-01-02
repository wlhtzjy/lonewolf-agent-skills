# UI 交互行为（二）：动效、滚动、过渡与手势·程序化滚动、吸附事件、初始滚动、方向导航与滑动手势

覆盖：程序化滚动完成后再触发效果 · 吸附实时反馈 · 吸附状态同步：目录高亮 · 加载时的初始滚动目标 · 空间方向导航 · 滑动删除 · 滑动展开

---

### 程序化滚动完成后再触发效果（滚动方法返回 `Promise`）
- **场景信号**：「平滑滚动到某节后高亮」「滚完再聚焦/播放入场动画」。
- **现代做法**：在 `async` 处理函数里 `await el.scrollIntoView({behavior:'smooth'})`（`scroll`/`scrollTo`/`scrollBy` 同理），之后再加高亮/聚焦。目标已在位时 Promise 立即 resolve。快速连点会中止旧的平滑滚动并让旧 Promise **resolve（不是 reject）**，用自增 ID 令牌，`await` 后若不是最新就 return。聚焦时用 `focus({ preventScroll: true })` 避免二次滚动。
- **取代的老写法**：`setTimeout` 猜时长；手写包 `scrollend` 的 Promise（目标已在视口内时 `scrollend` 不触发而卡死）。
- **最小示例**：
```js
const id = ++token;
await target.scrollIntoView({ behavior: 'smooth', block: 'center' });
if (id === token) target.classList.add('highlight');
```
- **降级/兼容**：【实验性·默认不用】作为必需依赖（仅 Chromium 较新版本）。不支持时方法返回 `undefined`，`await undefined` 不报错，只是立即执行后续——对装饰性高亮已够用。必须等滚完时：判断返回值 `instanceof Promise`，否则监听容器 `scrollend`，并用 100ms 左右空闲定时器兜底（每次 `scroll` 重置），在“已在视口内无滚动”时也能结束。
- **坑点**：Chrome 对**根滚动器**上的 `scrollIntoView()` Promise 会过早 resolve（嵌套滚动容器正常）；不要为此把内容包进 `overflow-y: auto` 容器。触发滚动的控件若是页内跳转用带 `href` 的 `<a>`，并把焦点移到目标；重要信息不能只靠视觉高亮，要有文字并用 live region 告知。

---

### 吸附实时反馈（`scrollsnapchanging` / `scrollsnapchange`）
- **场景信号**：「画廊/轮播拖动中就高亮即将吸附的缩略图」。
- **现代做法**：
  - `scrollsnapchanging` 里取 `event.snapTargetInline`（纵向用 `snapTargetBlock`），仅切换 `.pending` 类，不碰 `aria-current`。
  - `scrollsnapchange` 里把目标提升为 `.active` 并设 `aria-current="true"`，清除其他项的 `pending/active/aria-current`。
  - 初始同步：页面加载或浏览器恢复滚动位置时两个事件都不触发，需在 `load`（或已 complete 时立即）按几何找最近项设初始状态（居中对齐按中心距离，起点对齐直接比 `offsetLeft`；容器要是 `offsetParent`）。
  - 无障碍：滚动容器 `tabindex="0"` + 名称 + `role="region"`；控件与内容一一对应、名称一致；整体包 `<section>` 并加名称，控件组用 `focusgroup="toolbar wrap"`。
- **取代的老写法**：`scroll` 事件里每帧 `getBoundingClientRect` 计算并立即写 `aria-*`。
- **最小示例**：
```js
box.addEventListener('scrollsnapchanging', e => mark(items.indexOf(e.snapTargetInline)));
```
- **降级/兼容**：吸附事件【实验性·默认不用】（仅 Chromium）；滚动吸附本身【广泛可用】。检测 `'onscrollsnapchanging' in HTMLElement.prototype`。回退：`scroll` + `requestAnimationFrame`（帧内去重）算最近项加 `pending`（先清掉旧的）；100ms 防抖和 `scrollend` 双通道提升为 `active`。`focusgroup` 也是【实验性·默认不用】：检测 `'focusGroup' in HTMLElement.prototype`，缺失时手写漫游 tabindex（给容器补 `role="toolbar"`，左右方向键循环，`focus({preventScroll:true})`），原生存在时绝不安装。
- **坑点**：这不是会自动换页的传统轮播；若是自动切换的单张幻灯片，别用本技术，需可暂停并具备完整语义。

---

### 吸附状态同步：目录高亮（`scrollsnapchange`）
- **场景信号**：「长文章滚动时右侧目录高亮当前章节」。
- **现代做法**：滚动容器 `scroll-snap-type: y proximity; overflow-y: auto`，各 `h2` 设 `scroll-snap-align: start`；监听容器 `scrollsnapchange`，取 `event.snapTargetBlock.id` 把对应链接设 `aria-current="location"`，其余移除。目录放在 `<nav aria-label>` 里；标题加 `tabindex="-1"` 以便跳转后可聚焦继续导航；滚动容器 `tabindex="0"` + 名称 + 角色（`<main>` 自带角色）。
- **取代的老写法**：scroll 监听 + 手算偏移 + 多个 IntersectionObserver。
- **降级/兼容**：【实验性·默认不用】（仅 Chromium）。检测 `'onscrollsnapchange' in HTMLElement.prototype`；回退用 `IntersectionObserver`（`root` 为容器，`rootMargin: '-1px 0px 0px 0px'`，`threshold: [0, 0.9]`），回调里按各标题 `bottom` 选出滚动视口顶部之下最靠上的标题；计算 scrollportTop 要加 `main.clientTop`；排除 bottom 已越过顶部的标题。回退是“滚动中”触发，而原生是“停稳后”触发。
- **坑点**：事件只做视觉同步，不会自动暴露语义，状态必须写进无障碍树；慎用 `mandatory`，高于屏幕的内容在吸附点之间可能无法到达。

---

### 加载时的初始滚动目标（`scroll-initial-target`）
- **场景信号**：「日历默认停在今天」「画廊从中间某张开始」「信息流一加载就定位到某条」。
- **现代做法**：目标元素放在滚动容器内（可以是根滚动），对它设 `scroll-initial-target: nearest`。同一容器内只设一个；多个时取 DOM 顺序最前的。媒体要有 `aspect-ratio` 或固定宽高，避免加载后目标位移。
- **取代的老写法**：`scrollIntoView()` 手动调用；依赖 `#fragment`。
- **最小示例**：
```css
.item.target { scroll-initial-target: nearest; }
```
- **降级/兼容**：【实验性·默认不用】（仅 Chromium）。`DOMContentLoaded` 里 `CSS.supports('scroll-initial-target','nearest')` 为否时，`el.scrollIntoView({ behavior: 'instant', block: 'center' })`；脚本放 `<body>` 末尾也可。
- **坑点**：优先级：URL 片段与容器级 `scroll-start` 都高于它；只移动视觉视口，不移动键盘焦点，需要时自己 `focus()`；瞬时定位，不能带平滑滚动动画。

---

### 空间方向导航（方向键 2D 焦点）
- **场景信号**：「电视/手柄方向键在网格、媒体行间移动焦点」「仪表盘面板方向键导航」。
- **现代做法**：
  - 只用于复合部件（grid/tablist/combobox/listbox/tree/treegrid 语义对应具体场景），容器只占一个 Tab 停靠点，内部漫游 tabindex（活动项 `0`，其余 `-1`）；仅靠 tabindex 不够，必须配角色与状态。
  - 每次按键用实时几何选候选：候选为通过 `checkVisibility()` 的可聚焦后代；读取当前元素与候选的 `getBoundingClientRect()`，不做全局缓存。
  - 方向过滤基于边缘：向右时 `candidate.left >= current.right - 容差`，不比较中心点。
  - 先选在垂直轴上有重叠的候选，取主轴间距最小者，平手比垂直中心偏移；都没有重叠时按 `gap + w * 垂直中心偏移` 取最小，`w ≥ 2` 起步再调。
  - 无候选则不 `preventDefault()`，让浏览器原生滚动。
  - 事件路由：有修饰键、`e.defaultPrevented`、或最内层目标自己要用方向键（`composedPath()[0]` 匹配 `:read-write, select, input[type="range"], [role="slider"]`）时不拦截；监听挂在部件容器上；仅当当前聚焦元素本身就是候选时才处理，不用 `closest()` 找父级；命中后 `preventDefault()` + 更新 tabindex + `focus()` + `scrollIntoView({block:'nearest', inline:'nearest'})`。
- **取代的老写法**：按 DOM 索引/固定列数算上下左右；无条件拦截方向键；加 `hjkl`/`WASD` 单字符快捷键。
- **降级/兼容**：纯 JS，无新特性依赖。
- **坑点**：无条件覆盖方向键会破坏滚动（违反 WCAG 1.4.10 重排要求）；不同形状/换行布局中索引映射必然出错；关闭的 shadow root 内部无法检查。

---

### 滑动删除（Scroll Snap + `IntersectionObserver`）
- **场景信号**：「左滑/右滑删除、归档、已读、稍后提醒」「列表项滑动提交操作」。
- **现代做法**：
  - 结构：`<ul role="list" aria-labelledby>`（Safari 去掉 `list-style:none` 的列表语义，需 `role="list"`）→ `<li>` → 滚动 `track` → `content`；列表标题 `tabindex="-1"`（空列表时承接焦点）；页内预置一个空的 `role="status"` 元素。
  - 轨道配置全部挂在 JS 加上的 `.is-initialized` 下：`display:grid; grid-template-columns: 100% 100% 100%; overflow: scroll clip; overscroll-behavior-x: none; scrollbar-width: none; scroll-snap-type: x mandatory`；`::before`/`::after` 作为左右空白吸附点并带操作颜色，content 为中间吸附点（`scroll-snap-align: start`），并设 `scroll-initial-target: nearest`（同样放在 `.is-initialized` 下）。`li` 设 `contain: content`，操作图标用 `li` 的伪元素绝对定位在 content 之下（z-index 1 对 2）。轨道获焦时把焦点轮廓投射到 content 上。
  - 检测：内层 `IntersectionObserver`（`root` 为 track，观察 content，`threshold: [0.2, 0.8]`）：比例 < 0.8 时加 `is-activating`（图标放大），< 0.2 即提交，不等吸附结束；方向由 `boundingClientRect.x - rootBounds.x` 的正负判定，静止时保持上一次方向。
  - 外层视口 `IntersectionObserver` 懒初始化（首次进入视口才 `setupItem`，避免布局值为 0），离开视口就暂停内层观察者；`MutationObserver` 监听列表接收后加入项。
  - 提交统一走一个 `commit()`（带 `is-removing` 守卫防重复），滑动与按钮共用。移除前先转移焦点（下一行→上一行→列表标题），写入 status 播报“X 已移除”，高度折叠用 WAAPI（减少动效时改为约 150ms 且不滑出，否则约 300ms），并让 content 平移出视口，防止高度动画先于吸附滚动完成。
  - 双向不同操作：`commit` 里按方向选处理函数；轨道背景用 `linear-gradient(to right, 左色 50%, 右色 50%)` 配 `background-attachment: local`，两侧图标从各自变量读取。
  - 每个滑动操作必须有等价按钮（WCAG 2.5.1），按钮名包含条目名、目标不小于 24×24 CSS px（2.5.8），可键盘到达；按钮含在行内后不要给 track 加 `tabindex`（方向键会无确认提交）。强制颜色模式下用 `CanvasText` + `mask` 重绘图标。
- **取代的老写法**：`pointerdown/move/up` 手算 transform（丢失惯性、回弹、键盘滚动）；各项在页面加载时全量接线。
- **降级/兼容**：滚动吸附、IO、MO、WAAPI【广泛可用】；`scrollbar-width`【新近可用】（不支持只是多一条滚动条，必要时用 `::-webkit-scrollbar { display:none }`）；`overscroll-behavior`【新近可用】，此处轨道必然横向可滚，无需回退；`scroll-initial-target`【实验性·默认不用】：`needsScrollWorkaround = !CSS.supports(...)` 时，在 `setupItem` 中**先加 `.is-initialized`、再设 `track.scrollLeft = track.clientWidth`、最后才挂内层 IO**（否则初始滚动会被当成滑动立即提交），并用 `ResizeObserver` 在尺寸变化时重设（Safari 会重置），提交时先 `unobserve` 该 track。
- **坑点**：用 `mandatory` 而非 `proximity`（否则行可能停在半开状态）；`overscroll-behavior-x: none` 防止触发 iOS/Android 返回手势；Safari 滚动闩锁 bug：移除节点时后续项会继承惯性而自行滑走，检测 `globalThis.GestureEvent` 时把行设 `inert` 并延迟（约 5s）再 `remove()`；删除类操作考虑撤销提示；减少动效下图标放大设为 `scale: 1`。

---

### 滑动展开（Scroll Snap 横向展开操作区）
- **场景信号**：「左滑露出 置顶/静音/归档 按钮」「侧边菜单随滑动展开，但不自动执行」。
- **现代做法**：
  - 外层 `.SwipeReveal` 为 `display:grid; grid-template-columns: 100% max-content; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: none; overscroll-behavior: chain`；DOM 里内容在前、面板在后，内容 `scroll-snap-align: start` + `scroll-initial-target: nearest`，面板 `scroll-snap-align: end`（位于内容前的前导面板用 `start`）；平滑滚动仅在 `no-preference` 下启用。
  - `overscroll-behavior` 四值：`auto` 链式+本地回弹，`chain` 链式但无本地回弹（外层滑动容器用它），`contain` 不链式但回弹，`none` 都不。内部可滚动内容面板保持 `auto`。
  - 面板内按钮/链接默认 `tabindex="-1"`；触发按钮（带 `aria-expanded`）点击时 `scrollTo` 到面板位置（打开）或 `0`（关闭，前导面板则滚到其宽度），并把面板控件 `tabindex` 设 `0`、触发按钮 `aria-expanded="true"`，关闭时反向还原。用户直接滑开时的状态同步，参考吸附实时反馈的做法。
  - 内容可聚焦时，`focusin` 中若 `event.target.matches(':focus-visible')` 则 `scrollIntoView({block:'nearest', inline:'start'})`，键盘聚焦回内容区就收起面板。
  - 无障碍：功能不能只靠滑动（WCAG 2.5.1），提供可见按钮或其他等效位置；按钮名含所属内容；目标 ≥ 24×24 CSS px。
- **取代的老写法**：拦截 `wheel`/`touchmove`/`pointermove` 手动平移（阻塞合成器滚动、丢惯性）。
- **降级/兼容**：滚动吸附【广泛可用】；`scrollbar-width: none`【新近可用】，不支持只是显示滚动条；`overscroll-behavior: chain` 关键字【新近可用】，不认识时回落到 `auto`，链式滚动照常、仅多出回弹——基础样式若设了 `contain`/`none`，在 `chain` 之前先写一行 `overscroll-behavior: auto`；`scroll-initial-target`【实验性·默认不用】：有前导面板时，不支持的浏览器会停在偏移 0 暴露前导面板，需 `!CSS.supports('scroll-initial-target','nearest')` 时在 `load` 里 `scrollTo({left: 前导面板宽度, behavior:'instant'})`。
- **坑点**：用 `mandatory`，`proximity` 轻划会让面板半开；外层滚动容器别用 `auto`（会让菜单回弹）；要及时让 `aria-expanded` 与实际展开状态一致。
