# 性能优化（加载、响应、渲染、遥测）·遥测与可见性统计

覆盖：分析事件防抖批量上报 · 计算页面总前台时长 · 检测页面是否在后台加载 · 全会话遥测 · 测量交互与软导航绘制

---

### 分析事件防抖批量上报（`fetchLater()` + `activateAfter`）
- **场景信号**：「埋点太碎，合并成一个请求」「要准实时上报但别每次点击都发」「离开页面也要保证发出去」。
- **现代做法**：
  - 事件产生就把它推入队列，用 `fetchLater(url, {method:'POST', body: JSON.stringify(queue), signal, activateAfter: 窗口毫秒})` 重新排期。
  - 窗口内再来新事件：先 `abort()` 上一个 controller，再用完整队列重建一次。
  - 若上次结果 `.activated === true`（已发出）或队列超上限（如 100 条），先清空队列再入队。
  - 用户离开页面时浏览器自动发出最近一次排期的内容，不必自己监听生命周期。
- **取代的老写法**：`unload` 里发图片像素/同步请求；手写 `setTimeout` 防抖 + `sendBeacon`。
- **最小示例**：
```js
let ctl, res; const q = [];
function track(e) {
  if (res?.activated || q.length > 100) { q.length = 0; res = ctl = null; }
  q.push(e); ctl?.abort(); ctl = new AbortController();
  try { res = fetchLater('/collect', {method:'POST', body: JSON.stringify(q),
        signal: ctl.signal, activateAfter: 10000}); } catch {}
}
```
- **降级/兼容**：【新近可用】仅 Chromium 系（135+），Firefox/Safari 无。检测 `globalThis.fetchLater`，缺失时用 polyfill（`??=` 定义同名函数）：页面 `visibilitychange` 变 hidden 或 `activateAfter` 定时器到期即发送；优先 `fetch(..., {keepalive:true})`，仅在无 keepalive 且是无自定义头的 POST 时用 `navigator.sendBeacon`；页面已 hidden 时在微任务里立即发；`signal.abort` 要清理监听与定时器。业务代码始终只调 `fetchLater()`。
- **坑点**：每个源的 `fetchLater` 配额约 64KB，超限会抛错，必须 try/catch 并限制队列长度；body 不能是 `ReadableStream`；polyfill 的「离开」信号是 hidden 而非真正卸载。

### 计算页面总前台时长（`performance.getEntriesByType('visibility-state')`）
- **场景信号**：「统计用户真正看页面多久」「time-on-page 把后台时间也算进去了」。
- **现代做法**：
  - 取 `visibility-state` 条目序列；对每个 `name === 'visible'` 的条目，时长 = 下一条的 `startTime`（最后一条用 `performance.now()`）减自身 `startTime`，累加。
  - 不要自己用 `visibilitychange` 手动累加。
- **取代的老写法**：监听 `visibilitychange` 手动记时；用 `performance.now()` 直接当停留时长。
- **降级/兼容**：【新近可用】仅 Chromium 115+。不支持时该调用返回空数组，空则回退 `performance.now()`（只是上界，会高估）。
- **坑点**：回退值包含后台时间，上报时应标注数据来源以便区分。

### 检测页面是否在后台加载（`visibility-state` 条目）
- **场景信号**：「性能指标要剔除后台标签页打开的页面」「FCP 数据被拉高」。
- **现代做法**：`performance.getEntriesByType('visibility-state')`，首条 `name==='hidden'` 即初始后台加载；首个 hidden 条目的 `startTime` 是首次进入后台的精确时刻。
- **取代的老写法**：脚本执行时读 `document.visibilityState`。
- **降级/兼容**：【新近可用】仅 Chromium 115+。用 `'VisibilityStateEntry' in window` 检测；回退读 `document.visibilityState` 并监听 `visibilitychange`，用 `performance.now()` 近似时刻。
- **坑点**：回退法有竞态——异步脚本到达前用户已切到前台，会读到 `visible` 而漏判初始后台；时间戳也不精确。对精度要求高就别用回退。

### 全会话遥测（`fetchLater()` 持续更新快照）
- **场景信号**：「统计整次访问的 Web Vitals / 会话时长」「卸载时上报不可靠」。
- **现代做法**：数据可用就 `fetchLater()` 排期；数据变化则 `abort()` 旧请求并以完整最新快照重排（如每 10 秒一次）；页面离开时浏览器发出最后一次。
- **取代的老写法**：`unload` 中发图片像素（移动端不可靠，还会使页面失去 bfcache 资格）。
- **降级/兼容**：【新近可用】同「批量上报」一节（Chromium 135+），用同款 polyfill，业务代码只调 `fetchLater()`，不要自己再调 `fetch`/`sendBeacon`。
- **坑点**：载荷控制在约 64KB 配额内；try/catch 配额错误；body 不可为 `ReadableStream`。

### 测量交互与软导航绘制（`interaction-contentful-paint` / `soft-navigation`）
- **场景信号**：「SPA 路由切换的 LCP」「点击后异步内容出现要多久」。
- **现代做法**：
  - 观察前先用 `PerformanceObserver.supportedEntryTypes?.includes(...)` 检测，并传 `buffered:true`。
  - `interaction-contentful-paint` 条目含 `interactionId`、`duration`（= `presentationTime - startTime`）、`largestContentfulPaint` 快照。
  - 软导航 LCP：收到 `soft-navigation` 条目先调 `getLargestInteractionContentfulPaint()` 作种子（URL 更新前的绘制已先发出）；后续按 `interactionId` 相等匹配，**不要**按 `navigationId`。路由切换与页面隐藏时结算上一路由。
  - 想批量得到 LCP/FCP/CLS/INP 的软导航版本，用 `web-vitals` v6+ 的 `{reportSoftNavs:true}`。
- **取代的老写法**：监听 URL 变化猜路由切换；只靠首屏 `largest-contentful-paint`（首次交互后即停止）。
- **降级/兼容**：【实验性·默认不用】仅 Chromium 151+。不支持就跳过注册；硬导航的 `largest-contentful-paint`/`event`/`layout-shift` 照常保留。
- **坑点**：所有时间戳相对初始硬导航起点，应报告 `duration` 而非 `presentationTime`；`getEntriesByType('soft-navigation')` 缓冲仅前 50 条，长寿命 SPA 要用 observer。
