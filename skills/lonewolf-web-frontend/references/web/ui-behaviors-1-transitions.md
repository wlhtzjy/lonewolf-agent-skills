# 界面交互行为速查（一）·跨文档/方向性/分组转场与动态排序

覆盖：跨文档转场一致性 · 跨文档转场基础 · 方向性导航转场 · 动态排序 · 分组元素转场

---

### 跨文档转场一致性（`blocking="render"` / `<link rel="expect">`）
- **场景信号**：「页面跳转动画时目标页闪一下/样式没加载/元素没有变形而是淡出淡入」「转场到空白页」。
- **现代做法**：
  - 两个页面都写 `@view-transition { navigation: auto }`，并在 `reduce` 下改 `navigation: none`。
  - 关键样式表放 `<head>`（默认阻塞渲染；动态注入的需显式 `blocking="render"`）。
  - 必须在转场前执行的脚本（如应用主题）加 `blocking="render"`（`async/defer/module` 默认不阻塞）。
  - 用 `<link rel="expect" href="#id" blocking="render">` 阻塞到首屏关键元素解析完毕：整页淡入淡出、带 `view-transition-name` 的变形目标、依赖脚本的布局都适用。多个阻塞项取"最晚满足"。
  - 宽窄屏首屏内容不同，就给 `expect` 加 `media="screen and (width <= 768px)"` 等分流。
  - 变形目标含图片：`rel="preload" as="image"`（可加 `fetchpriority="high"`）并给 `width/height` 或 `aspect-ratio` 加占位底色。
  - 名称依赖来源页时才用 `pagereveal`：监听器须在渲染前注册（内联或 `async` + `blocking="render"` 脚本）；用 `navigation.activation.from` 判断来源，临时设 `viewTransitionName`，`finally` 里等 `finished` 后清空。
- **取代的老写法**：用定时器/加载动画遮盖；在转场前靠 JS 隐藏页面；给整页加 loading 层。
- **最小示例**：
```html
<link rel="stylesheet" href="/css/styles.css">
<link rel="expect" href="#main-content" blocking="render">
<script type="module" blocking="render">document.documentElement.dataset.theme = localStorage.theme || 'light';</script>
```
- **降级/兼容**：【新近可用】（Firefox 不支持跨文档转场）。不支持时 `@view-transition` 被忽略，退回普通导航；`blocking="render"` 与 `expect` 在支持转场的浏览器里都可用，无需另写兜底。
- **坑点**：阻塞总时长超约 4 秒，转场被整体跳过（`viewTransition.ready` 以 `InvalidStateError` 拒绝）；`expect` 只保证 DOM 元素已解析，不等图片下载/解码；不要阻塞首屏外的深层元素；统计/广告/标签管理等第三方加载器绝不能 `blocking="render"`；同页重复 `view-transition-name` 会让整个转场作废；动态名称不清理会阻碍 bfcache；渲染阻塞会推迟首次绘制，辅助技术的可访问树初始化也会延后，阻塞脚本要小要快；动态名称优先在 CSS 里静态指定。

### 跨文档转场基础（`@view-transition` / `types`）
- **场景信号**：「多页站点要有 app 式页面切换」「前进和返回方向不同的动画」。
- **现代做法**：
  - 两页共用样式表里写 `@media (prefers-reduced-motion: no-preference) { @view-transition { navigation: auto } }`（仅同源）。
  - 自定义动画：对 `::view-transition-old(root)` / `::view-transition-new(root)` 设 `animation`。
  - 方向：目标页固定类型就在 `@view-transition` 里写 `types: previous`；动态类型在 `pagereveal` 里 `e.viewTransition.types.add(...)`（依据 `navigation.activation.from/entry` 计算），CSS 用 `:active-view-transition-type(next)` / `(previous)` 分别指定动画名。
- **取代的老写法**：SPA 路由 + 手写页面切换只为了动画；整页 loading 遮罩。
- **最小示例**：
```css
@media (prefers-reduced-motion: no-preference) { @view-transition { navigation: auto; types: previous; } }
:active-view-transition-type(previous) { &::view-transition-new(root) { animation-name: slide-in-previous; } }
```
- **降级/兼容**：跨文档转场【新近可用】（Firefox 无），纯渐进增强，不支持即普通瞬时跳转。检测 `'onpagereveal' in window`；Navigation API 检测 `window.navigation?.activation`，缺失时需另寻方向判断方式或用固定类型。
- **坑点**：两页都必须声明才会触发；方向类型靠 Navigation API，不可用时别依赖它。

### 方向性导航转场（`startViewTransition({types})` / `:active-view-transition-type()`）
- **场景信号**：「SPA 前进往右滑、返回往左滑」「幻灯片上下翻」。
- **现代做法**：
  - 判断方向（前进/后退，依场景而定）；`document.startViewTransition({ update, types: [direction] })`。
  - 关键帧只动 `transform`/独立的 `translate`（可加 `opacity`），不要动 inset 等触发布局的属性。
  - `::view-transition-group(root) { animation: .4s ease-in-out both }` 统一时长，必须用非线性缓动（`linear` 会机械生硬）。
  - `html:active-view-transition-type(forward)::view-transition-old(root)` 指定出场动画名，`new` 指定入场，`backward` 反之。
  - `reduce` 下 `::view-transition-group(root) { animation: none !important }`。
- **取代的老写法**：手写两个页面容器 + class 切换 + `transitionend` 回调；用 `top/left` 动画。
- **最小示例**：
```js
function navigate(update, direction) {
  if (!document.startViewTransition) return update();
  document.startViewTransition({ update, types: [direction] });
}
```
- **降级/兼容**：转场【广泛可用·新近】、类型选择器【新近可用】。不支持时 `document.startViewTransition` 为 `undefined`，必须特性检测并直接同步执行更新。
- **坑点**：未检测就调用会让整个导航失效；`types` 名要与 CSS 里的类型名一致。

### 动态排序（`moveBefore()` / 元素级 `startViewTransition`）
- **场景信号**：「点排序按钮后列表/卡片/表格行重新排序」「排序要有位移动画」。只管把新顺序应用到 DOM，不管顺序怎么算。
- **现代做法**：
  - 复用现有节点按新顺序依次 `container.moveBefore(node, null)`，不要 `innerHTML`/重渲染（丢焦点、滚动、图片状态，且转场按元素身份匹配）。表格只移动 `<tbody>` 内的 `<tr>`，不动表头、不重建 tbody。不要用 CSS `order`/`row-reverse` 假排序。
  - 动画可选：每项 `view-transition-name: match-element`，减少动画在 `reduce` 下对 `::view-transition-group(*)/old(*)/new(*)` 设 `animation: none`；优先 `list.startViewTransition(update)`（只影响列表子树，页面其余可交互），退而 `document.startViewTransition`，再退无动画。
  - 播报一次：页面里预先存在一个视觉隐藏的 `role="status"`，更新后一次性写入结果（"按价格从低到高排序，24 项"），不要给列表加 `aria-live`；焦点留在触发控件；控件自身要能读出当前排序（原生 select/radio 已满足，切换按钮用 `aria-pressed` 并描述当前状态）。视觉隐藏用 `clip-path: inset(50%)` 等，不可 `display:none`。
  - 性能：单次遍历、循环内不读布局；长列表项加 `content-visibility: auto` + `contain-intrinsic-size`；约千项以上虚拟化并跳过转场；昂贵重排改为"点应用才生效"。
- **取代的老写法**：清空再整体重渲染；`append` 重排（丢 iframe/动画/焦点状态）；`aria-live` 挂列表。
- **最小示例**：
```js
const move = Object.hasOwn(Element.prototype,'moveBefore') ? n => list.moveBefore(n,null) : n => list.append(n);
const update = () => orderedNodes.forEach(move);
list.startViewTransition ? list.startViewTransition(update) : document.startViewTransition ? document.startViewTransition(update) : update();
status.textContent = `按价格从低到高排序，${orderedNodes.length} 项`;
```
- **降级/兼容**：视图转场【新近可用】；元素级转场【实验性·默认不用】（仅 Chromium）；`moveBefore()` 【实验性·默认不用】（Safari 无），回退 `append()`（DOM 顺序相同，仅内部焦点/iframe/动画状态可能丢）。
- **坑点**：新转场会跳过进行中的转场，更新回调里必须总是落到最终正确顺序；`match-element` 对每个匹配元素都建快照，并不比手写名字便宜，几百项以上就别做转场；文档级转场期间整页指针事件被阻断。

### 分组元素转场（`view-transition-class` / `:only-child`）
- **场景信号**：「卡片增删/重排要平滑」「一组元素共用同一套转场，不想逐个写」。
- **现代做法**：
  - 每个要单独追踪的元素有唯一 `view-transition-name`，共用 `view-transition-class: list-item`。
  - `::view-transition-group(.list-item) { animation-duration: .5s; animation-timing-function: ease-in-out }` 统一设置。
  - 增删区分：`::view-transition-new(.list-item):only-child` 为新增（入场，用 `ease-out`），`::view-transition-old(.list-item):only-child` 为移除（退场，用 `ease-in`），关键帧用 `translate`；在这两条里单独覆盖时长。
  - 在 `document.startViewTransition(() => render(data))` 里更新 DOM。
  - 不想挡住其他元素交互：`::view-transition { pointer-events: none }`；只转场部分元素时 `:root { view-transition-name: none }` 关闭默认 root 转场（否则两张相同快照会拦住交互）。
  - `reduce` 下对 `group(*)/old(*)/new(*)` 设 `animation: none !important`。
- **取代的老写法**：FLIP 手写位置差动画；每个元素各写一套 `::view-transition-group(item-1)`。
- **最小示例**：
```css
.item { view-transition-class: list-item; }
::view-transition-group(.list-item) { animation-duration:.5s; animation-timing-function: ease-in-out; }
::view-transition-new(.list-item):only-child { animation-name: slide-in; }
:root { view-transition-name: none; }
```
- **降级/兼容**：视图转场与 `view-transition-class` 均【新近可用】。无 `document.startViewTransition` 时直接执行更新；不识别 class 选择器的浏览器会忽略这些规则，DOM 更新照常。
- **坑点**：名称必须唯一；转场期间非转场元素默认不可交互，要显式放行；忘了关 root 转场会盖住页面。
