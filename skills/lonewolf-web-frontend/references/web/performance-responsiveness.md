# 性能优化（加载、响应、渲染、遥测）·长任务、调度、渲染隔离与 INP 排查

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：拆分长任务 · 延后渲染重内容 · 滚动结束再干重活 · 不可见时暂停后台工作 · SPA 视图缓存实现快速切换 · 无闪烁的客户端 A/B 测试 · 定位重脚本 · 定位 INP 成因 · 复杂布局里的交互隔离 · 按优先级调度任务

---

### 拆分长任务（`scheduler.yield()`）
- **场景信号**：「大循环卡住页面」「INP 差」「处理大数组时按钮没反应」。
- **现代做法**：
  - 循环内维护 `deadline = performance.now() + 50`；超过就 `await scheduler.yield()` 并重置 deadline。
  - 50ms 是长任务边界。`yield()` 的后续部分会排在队列前部，且继承所在任务的优先级与 `TaskSignal`。
  - 在 `postTask()` 回调里超过 50ms 的工作，同样在回调内 `await scheduler.yield()`。
  - `yield()` 只切分正在运行的任务，不能替代 `postTask`/`TaskController` 的优先级编排与取消。
- **取代的老写法**：循环里 `setTimeout(0)` 反复让出（续跑排队尾，可能被其他任务拖很久）。
- **最小示例**：
```js
let dl = performance.now() + 50;
for (const it of items) {
  handle(it);
  if (performance.now() >= dl) { await (globalThis.scheduler?.yield?.() ?? new Promise(r => setTimeout(r))); dl = performance.now() + 50; }
}
```
- **降级/兼容**：【新近可用】Chrome/Edge 129+、Firefox 142+，Safari 无。检测 `'scheduler' in window && 'yield' in scheduler`，否则 `setTimeout(resolve,0)`；与 `postTask` 联用时也要单独检测 `postTask`。
- **坑点**：经验分级——<50ms 同步执行；50–250ms 切片 + yield；>250ms 交给 Web Worker。按固定迭代数（如每 50 次）让出不如按时间预算稳。

### 延后渲染重内容（`content-visibility` + `contain-intrinsic-size`）
- **场景信号**：「长页面首屏慢」「信息流/仪表盘渲染卡」「切换视图想瞬间完成」。
- **现代做法**：
  - 首屏以下、结构深的独立大块：`content-visibility: auto`，**必须**配 `contain-intrinsic-size`（如 `auto none auto 150px`，`auto` 让浏览器记住渲染后的真实尺寸，需搭配长度值作首次占位）。
  - 占位尺寸按内容推导，单位优先 `rem/lh/ch`，同组大小不一时取平均。
  - 需要隐藏又要保留渲染缓存（标签页切换）用 `content-visibility: hidden`，显示时改回 `visible`/`auto`。
  - 需要隐藏但仍可被页内查找命中：改用 `hidden="until-found"`。
- **取代的老写法**：`display:none` 切换（重建布局）；手写虚拟滚动做简单延后。
- **降级/兼容**：【新近可用】Chrome 108+、Firefox 130+、Safari 26+。`auto` 不支持时被忽略，无需降级；`hidden` 不支持会让内容一直可见，用 `.inactive{display:none}` 打底，再 `@supports (content-visibility:hidden){.inactive{display:block;content-visibility:hidden}}` 覆盖。
- **坑点**：别用在首屏元素（反而拖慢）；小而简单的页面收益可忽略；缺 `contain-intrinsic-size` 会折叠成 0 高导致滚动条跳动；`hidden` 值把内容移出无障碍树与查找，不适合需可发现的内容；`auto` 的离屏节点在某些辅助技术下可能不可达，必须用纯键盘测试顺序 Tab 能否跨越离屏边界。

### 滚动结束再干重活（`scrollend`）
- **场景信号**：「滚动停下后再加载/上报」「scroll 防抖不准」。
- **现代做法**：`scroll` 里只做轻量反馈；重活（布局计算、拉取数据、埋点）放进 `scrollend` 回调，监听在滚动容器或 document 上。轮播可配合 `scrollSnapChange`/`scrollSnapChanging`。
- **取代的老写法**：`scroll` + `setTimeout` 防抖猜测结束。
- **降级/兼容**：【新近可用】（Baseline newly available 2025-12，Chrome 114、Firefox 109、Safari 26.2；进入广泛可用约需再等 30 个月，预计 2028-06 前后，截至 2026-12-03 仍属新近可用）。生产环境必须保留回退：检测 `'onscrollend' in window`；否则在 `scroll` 里清除并重设约 100ms 定时器，到期派发自定义 `scrollend` 事件。不得因"已进 Baseline"就删除回退。
- **坑点**：捏合缩放等视觉视口滚动同样会触发；别把依赖布局的更新塞进 scroll 回调。

### 不可见时暂停后台工作（`contentvisibilityautostatechange`）
- **场景信号**：「离屏的 canvas/WebGL/轮询要自动暂停」「省电」。
- **现代做法**：重容器设 `content-visibility: auto` 加 `contain-intrinsic-size`；监听 `contentvisibilityautostatechange`，`event.skipped` 为 true 时停动画循环/WebSocket 轮询，为 false 时恢复。
- **取代的老写法**：为渲染类工作用 `IntersectionObserver` 估算可见性。
- **降级/兼容**：【新近可用】随 `content-visibility`（Chrome 108、Firefox 130、Safari 26）。不支持时事件不会触发、任务照常运行；要降级则 `'contentVisibility' in document.documentElement.style` 检测，用 `IntersectionObserver`（`rootMargin: '200px'`）近似启停。
- **坑点**：该事件在部分实现中不冒泡，须直接绑在目标元素，或在父级用 `{capture:true}` 委托。业务逻辑（懒加载、无限滚动）仍用 `IntersectionObserver`；本事件对应浏览器自身的渲染生命周期（含预渲染边距），适合重渲染工作。

### SPA 视图缓存实现快速切换（`content-visibility: hidden`）
- **场景信号**：「标签页切回要瞬间恢复」「别每次重建视图」。
- **现代做法**：
  - 非活动视图加 `content-visibility: hidden`（可加 `position:absolute` 避免占位）。
  - 切换时同时设置 `inert`、`aria-hidden`，并把焦点移到新视图（视图容器需可聚焦）。
  - 视图数量动态增长时必须做 LRU 等淘汰策略。
- **取代的老写法**：销毁重建视图；`display:none` 隐藏（切回要重算布局与绘制）。
- **降级/兼容**：【新近可用】。`@supports not (content-visibility: hidden){.spa-view.inactive{display:none}}`。
- **坑点**：用 CPU 换内存，所有 DOM、监听器、状态都留在内存里，只适合 3–5 个视图的小应用；元素自身的背景、边框、内边距仍会绘制，只有内容被隐藏。

### 无闪烁的客户端 A/B 测试（`blocking="render"`）
- **场景信号**：「实验脚本改 DOM 导致内容闪一下」「去掉 anti-flicker 的 opacity:0 hack」。
- **现代做法**：
  - 把实验脚本放 `<head>`，外链用 `async blocking="render"`，内联用 `type="module" blocking="render"`。
  - 脚本只做变体决定（如设置 `document.documentElement.dataset.variant`），样式用 `[data-variant="b"] .x` 的 CSS 选择器；重型统计脚本另行 `async/defer` 加载、不带 blocking。
  - 动态注入的实验样式表也可加 `blocking="render"`。
- **取代的老写法**：`opacity:0` 整页隐藏 + 4 秒超时的 anti-flicker 片段。
- **降级/兼容**：【新近可用】Chrome/Edge 105+、Safari 18.2+，Firefox 无。检测 `Object.hasOwn(HTMLScriptElement.prototype,'blocking')`，不支持时才加 `ab-loading` 类（`opacity:0 !important`）并设约 4s 超时撤掉，实验就绪回调里也撤掉。
- **坑点**：只在 `<head>` 有效；脚本要小而快（预算约 <100ms），否则直接推迟首次绘制；不要用于分析类脚本；不要与旧 anti-flicker 同时启用；第三方 CDN 故障可能阻塞渲染，且超时不由开发者控制；性能敏感页面优先服务端分流。需监控 FCP/LCP。

### 定位重脚本（`long-animation-frame`）
- **场景信号**：「线上哪个脚本拖慢页面」「第三方脚本是否占主线程」。
- **现代做法**：`new PerformanceObserver(...).observe({type:'long-animation-frame', buffered:true})`；展开每个条目的 `scripts`（`sourceURL`、`duration`），累积后按 `sourceURL` 汇总次数与总耗时，只保留总耗时超阈值（如 100ms）的，降序后上报到分析服务而非只打印。
- **取代的老写法**：JS Self-Profiling API（运行时开销高）。
- **降级/兼容**：【实验性·默认不用】作为增强项（仅 Chromium 123+），不支持则忽略，不必降级；其发现的问题通常对其他浏览器同样成立。
- **坑点**：汇总而非逐条上报（数据量大）；跨回调累积数组以免丢数据。

### 定位 INP 成因（`web-vitals/attribution` + LoAF）
- **场景信号**：「INP 不达标不知道卡在哪」「输入延迟/处理/呈现延迟哪个高」。
- **现代做法**：
  - 先用 INP 三个子部分判断方向：输入延迟（已有任务占线）、处理时长（事件回调）、呈现延迟（渲染）。
  - 用 `onINP` 的 attribution 版本取 `inputDelay/processingDuration/presentationDelay`、`longestScript`（`sourceURL`、`sourceFunctionName`、`subpart`）。
  - 区分样式与布局：脚本内的 `forcedStyleDuration/forcedLayoutDuration`，帧渲染阶段的 `styleDuration/layoutDuration`；对 `longAnimationFrameEntries` 累加。
  - 用 `sendBeacon` 上报，不要只 `console.log`。
- **取代的老写法**：手算 Event Timing 得 INP；用 JS Self-Profiling 做线上追踪。
- **降级/兼容**：Event Timing【广泛可用】，无则无法测 INP。LoAF【实验性·默认不用】作为可选增强；不支持拆分字段时回退 `forcedStyleAndLayoutDuration`、`attribution.totalStyleAndLayoutDuration`，或用 `(paintTime || startTime+duration) - styleAndLayoutStart` 计算。
- **坑点**：样式时间高 → 选择器过贵或失效范围过大，应简化选择器/缩小规则范围；布局时间高 → 几何计算贵或布局抖动，应先批量读再批量写、简化 DOM 或用 CSS containment。

### 复杂布局里的交互隔离（`content-visibility: auto` 作为包含边界）
- **场景信号**：「看板拖拽卡顿」「改一个单元格整页重排」。
- **现代做法**：对看板列、数据网格分区等自包含区域设 `content-visibility: auto` 并配 `contain-intrinsic-size`（如 `auto 300px auto 800px`）；对屏内元素它不跳过渲染，收益完全来自自动施加的 layout/style/paint containment，使内部变更不触发全局重排。
- **取代的老写法**：手动大范围缓存/虚拟化只为避免重排。
- **降级/兼容**：【新近可用】。`@supports not (content-visibility:auto){.board-column{contain: layout style paint}}`。
- **坑点**：containment 意味着内部变更不影响外部几何，设计时别让子内容依赖外部尺寸溢出。

### 按优先级调度任务（`scheduler.postTask()` / `TaskController`）
- **场景信号**：「埋点放后台跑别影响交互」「用户操作后要提升排队任务优先级」「导航时取消排队工作」。
- **现代做法**：
  - `scheduler.postTask(fn, {priority})`：`user-blocking`（阻塞交互）、`user-visible`（默认）、`background`（分析、索引、预取）。
  - 需要取消/改优先级：`new TaskController({priority:'background'})`，把 `controller.signal` 传给 `postTask`，随后 `setPriority()` 或 `abort()`。
  - 单个回调超过 50ms 时在内部 `await scheduler.yield()`，继续保持原优先级与 signal。
- **取代的老写法**：`setTimeout`/`requestIdleCallback` 手工模拟优先级。
- **降级/兼容**：【新近可用】Chrome/Edge 129+、Firefox 142+，Safari 无。需要多档优先级或 `setPriority` 时：`if (!('scheduler' in window && 'postTask' in window.scheduler)) await import('scheduler-polyfill')`（动态引入，支持的浏览器零成本）；只需把非紧急工作推后时可退化为 `setTimeout(cb,0)`（传 signal 时先检查 `signal?.aborted`）。
- **坑点**：传了 `signal` 又同时显式传 `priority`，会覆盖 signal，`setPriority()` 失效——用 controller 时省略 `priority`；`postTask` 只控制任务何时开始，开始后不可中断。
