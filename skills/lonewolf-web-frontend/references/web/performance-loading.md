# 性能优化（加载、响应、渲染、遥测）·加载与资源优先级、预加载、懒加载、流式与基线清单

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：条件加载异步依赖 · 装饰性图片优化 · 后台请求降权 · 预加载下一页 · 音视频懒加载 · 图片优先级 · preload 优先级 · 脚本优先级 · 乱序 HTML 流式 · 性能通用基线清单 · 伪元素中的分辨率适配图

---

### 条件加载异步依赖（顶层 `await` + 动态 `import()`）
- **场景信号**：「只有缺特性的浏览器才加载 polyfill」「依赖加载完再执行主逻辑」。
- **现代做法**：
  - 写一个独立模块：`if (!('popover' in HTMLElement.prototype)) await import('/polyfill.js')`；检测全局 DOM 属性优先查 `HTMLElement.prototype`。
  - 入口模块直接静态 `import` 它，然后在本模块体内写依赖该特性的逻辑。
  - 入口要分发给多个应用模块时，用串联动态导入：`await import('./polyfill-loader.js'); await import('./app.js');`。
- **取代的老写法**：回调/`.then` 链手动编排，或到处判断 polyfill 是否就绪。
- **降级/兼容**：【新近可用】顶层 await 主流浏览器 2021 起支持，规范兼容完整需 Safari 27。无顶层 await 的老环境改用 `async` 函数或 `.then` 链。
- **坑点**：顶层 await 只挂起「导入它的父模块」，不会阻止同级静态导入的兄弟模块——`import './loader.js'; import './app.js'` 里 app 会并行先跑。不要让多个兄弟模块同时静态导入同一个含顶层 await 的模块（Safari 15–26.6 会失败）。

### 装饰性图片优化（CSS `image-set()`）
- **场景信号**：「背景图按 DPR 和格式择优」「mask/背景图用 AVIF/WebP」。
- **现代做法**：`background-image`/`mask-image`/`content` 里写 `image-set(url(a.avif) type("image/avif") 1x, url(a-2x.avif) type("image/avif") 2x, …webp…, …jpg…)`，格式从最优（AVIF）排到最差（JPEG/PNG），浏览器取第一个支持的。`type()` 与分辨率描述都可省略，但都给效果最好。
- **取代的老写法**：媒体查询按 DPR 切换多套背景；只提供单一 JPEG。
- **降级/兼容**：【广泛可用】。在 `image-set()` 声明**之前**先写一条普通 `background-image: url(a.jpg)` 作为回退，层叠规则让老浏览器忽略后者。
- **坑点**：CSS 里的图片对预加载扫描器不可见；若可能是 LCP 元素（大 hero），改用 `<img>`/`<picture>`，或另加带 `media` 的 `<link rel=preload>`。

### 后台请求降权（`fetch` 的 `priority: 'low'`）
- **场景信号**：「埋点/预取别和关键接口抢带宽」。
- **现代做法**：非关键 `fetch()`（分析、日志、可能用到的预取数据）加 `{priority: 'low'}`；关键 UI 数据保持默认（高）。
- **取代的老写法**：已废弃的 `importance` 键（无效，正确键是 `priority`）。
- **降级/兼容**：【广泛可用】（Chrome 103、Safari 17.2、Firefox 132）。不支持则忽略并按默认优先级，无需检测。
- **坑点**：不要给用户正在等待的请求设 low。

### 预加载下一页（Speculation Rules）
- **场景信号**：「点链接后秒开」「预取/预渲染下一页」。
- **现代做法**：
  - `<script type="speculationrules">` 里放 JSON，规则分 `prefetch` 与 `prerender`。优先用 `where` 文档规则（`href_matches`、`selector_matches`，用 `and`/`not` 组合）而非固定 `urls` 列表。
  - `eagerness`：`immediate`（立即，仅少数链接）、`eager`、`moderate`（悬停较久）、`conservative`（按下时）。
  - 可组合：`eager` 预取 + `moderate` 预渲染。
  - 用 `tag` 在服务端经 `Sec-Speculation-Tags` 识别。
  - 初次落地用 prefetch，再按需升级 prerender。
  - 排除有副作用的 URL（`/logout`、`add-to-cart`）及 `.do-not-prerender`、`rel~=nofollow` 链接。
- **取代的老写法**：`<link rel=prefetch>` 手工逐页；JS 悬停预取。
- **降级/兼容**：【实验性·默认不用】（仅 Chromium 109+）。属渐进增强，不支持时规则被忽略，无需降级。
- **坑点**：非急切（non-eager）推测的并发上限约 2 个；预渲染会执行页面脚本，动态状态/统计要考虑副作用与过期内容；SPA 不适用（无新文档导航）；谨慎对动态、生成成本高的页面使用。

### 音视频懒加载（`loading="lazy"` 用于 `<video>`/`<audio>`）
- **场景信号**：「页面一堆播放器首屏流量大」「poster 图也要延后」。
- **现代做法**：
  - 首屏以下的 `<video>`/`<audio>` 加 `loading="lazy"`，海报、`preload`、`autoplay` 都延后到接近视口；首屏及 LCP 视频不加（默认 eager，不要写 `loading="eager"`）。
  - `<video>` 必须有整数 `width`/`height`（未加载默认 300×150，易不相交或引发 CLS）。
  - `<audio>` 必须带 `controls`，否则无可见盒、永不加载。
  - 点播用 `preload="none"`，想自动出时长用 `metadata`。
  - 自动播放须静音 `muted playsinline`，并尊重 `prefers-reduced-motion: reduce`（移除 autoplay 并 pause）。
  - 自动播放超 3 秒的音频要提供暂停/停止/独立音量（WCAG 1.4.2）。
- **取代的老写法**：自写 `IntersectionObserver` 切换 `src`/`poster`。
- **降级/兼容**：【实验性·默认不用】仅 Chromium 150+。不支持则忽略属性，配 `preload="none"/"metadata"` 避免全量下载，但 poster 与 metadata 仍会提前请求。严格要求时检测 `Object.hasOwn(HTMLMediaElement.prototype,'loading')`，不支持则把 poster/src/preload 暂存到 `data-*`，用 `IntersectionObserver`（`rootMargin:'200px 0px'`）进入后恢复并 `load()`。
- **坑点**：`window` 的 `load` 事件只对 eager 媒体触发，不能用来判断懒媒体加载完成；浏览器仅在 JS 启用时才延后（防追踪）。

### 图片优先级（`<img fetchpriority>` / `loading`）
- **场景信号**：「LCP 图片太晚」「轮播/菜单图片抢带宽」。
- **现代做法**：
  - LCP 图加 `fetchpriority="high"`，且不能同时 `loading="lazy"`；全页 high 只给 1–2 张。
  - 技术上在首屏但初始不可见的图（隐藏轮播页、巨型菜单、点击后才出现的图）用 `fetchpriority="low"`（可再加 `loading="lazy"`）。
  - 普通首屏以下图仅用 `loading="lazy"`，不加 low。
  - 想要默认优先级就省略属性，不写 `auto`。
- **取代的老写法**：已废弃的 `importance` 属性、`loading="auto"`（均无浏览器支持）。
- **降级/兼容**：【广泛可用】（Chrome 103、Safari 17.2、Firefox 132）。不支持则忽略，用默认启发式，无需降级。
- **坑点**：优先级是零和的，滥用 high 会抵消收益。

### preload 优先级（`<link rel="preload" fetchpriority>`）
- **场景信号**：「CSS 背景/视频海报是 LCP，但发现太晚」「次要字体抢带宽」。
- **现代做法**：
  - 预加载图片默认优先级低，关键 LCP 图（海报、CSS 背景图）用 `<link rel=preload as=image fetchpriority=high>`；字体默认就是高，不必加。
  - 次要字体、背景视频等非关键预加载用 `fetchpriority="low"`。
  - 总预加载数控制在最多 2 张图 + 2–3 个关键字体；`as` 必须写对，字体预加载一律带 `crossorigin`（同源也要）并写 `type`。
  - 关键资源尽量改为 HTML 里静态可发现的 `<img>`，而非靠预加载背景图。
- **取代的老写法**：`importance` 属性；不分优先级的大量 preload。
- **降级/兼容**：【广泛可用】。不支持时按资源类型默认优先级预加载，保证 `as`/`type` 正确即可。
- **坑点**：high 只给 1–2 个图片预加载；缺 `crossorigin` 的字体预加载会被丢弃/重复下载。

### 脚本优先级（`<script fetchpriority>`）
- **场景信号**：「关键异步脚本太晚」「统计脚本抢带宽」。
- **现代做法**：对 INP 关键的 `async`/`defer` 脚本加 `fetchpriority="high"`（全页最多 1–2 个）；分析、广告、折叠下小部件加 `low`，并确保带 `async`/`defer`/`module`；`<body>` 末尾的解析阻塞脚本也可设 low，避免和关键图片、CSS 争带宽。
- **取代的老写法**：`importance` 属性；给每个 script 都标优先级。
- **降级/兼容**：【广泛可用】。不支持则忽略，无需检测。
- **坑点**：仅在默认启发式明显不佳时才用。

### 乱序 HTML 流式（`<template for>` 与 HTML 流式设置方法）
- **场景信号**：「先出骨架，慢内容稍后补进来」「把 fetch 响应流直接写进 DOM」。
- **现代做法**：
  - 声明式：占位用 `<?marker name="x">` 或 `<?start name="x">…回退内容…<?end>`；稍后同一流里用 `<template for="x">…</template>` 替换。一个插入点被替换后即消失；但模板内可再含同名 `<?start>`，用于多阶段更新。
  - 命令式：每种动作（set/replaceWith/before/prepend/append/after）有 4 个变体：静态安全 `setHTML()`、流式安全 `streamHTML()`、静态不安全 `setHTMLUnsafe()`、流式不安全 `streamHTMLUnsafe()`（其余动作同理，如 `streamAppendHTML`）。
  - 流式变体返回 `WritableStream`，如 `response.body.pipeThrough(new TextDecoderStream()).pipeTo(el.streamHTMLUnsafe({runScripts:true}))`，或 `response.textStream()` 直连。
  - 先流首屏关键内容，慢组件用占位；占位要有稳定尺寸（骨架屏或 `aspect-ratio`）。
  - 无障碍：焦点所在元素被替换时别丢焦点；耗时久时只给「加载中」文字所在容器加 live region，**不要**包整块内容，也**不要**用 `role="alert"`；面板类用 `aria-busy="true"` 流完置 false，且 live region 不能嵌在 busy 容器内，焦点保持原处；SPA 整页替换则流完后把焦点移到新内容起点；滚动追加列表保持焦点不动；折叠菜单与头部登录状态替换无需提示或移焦。
- **取代的老写法**：等完整 JSON 再手动构建 DOM；`innerHTML` 一次性写入。
- **降级/兼容**：【实验性·默认不用】`<template for>` 与处理指令 Chromium 150+，流式设置方法 157+，其他浏览器无。使用 `template-for-polyfill` 与 `html-setters-polyfill`；不支持的浏览器会把 `<?marker>`/`<?start>`/`<?end>` 当注释解析，polyfill 仍能识别，所以所有浏览器保持同一处理指令写法，不要改写成注释或元素。
- **坑点**：`Unsafe` 变体默认不净化，仅用于可信内容，脚本须显式 `runScripts:true`；强制 Trusted Types 的环境要传合规策略；`<template for>` 内脚本被补入即执行，不要依赖相对顺序；过度碎片化会增加流复杂度并可能拖慢。

### 性能通用基线清单（关键渲染路径 / LCP / INP / 第三方 / 字体 / 缓存 / 拆包）
- **场景信号**：「整体优化一下页面性能」「Lighthouse 分数低」。
- **现代做法**：
  - 关键渲染路径：内联首屏关键 CSS，其余用 `preload as=style` + `onload` 切换 `rel`（配 `<noscript>`）；`<link media>` 拆分样式表；非关键脚本 `defer`/`async`（`type="module"` 默认延迟）；对必需第三方域 `preconnect`，次要的用 `dns-prefetch`。口诀：域名 preconnect、视口内 preload、未来 prefetch。
  - LCP：LCP 图须在初始 HTML 中静态可发现，`fetchpriority="high"`，不得 lazy；不用 JS 渲染 hero；首屏外图 `loading="lazy"`。
  - 图片：`<picture>` 提供 AVIF/WebP/JPEG 协商，写 `width`/`height`，`srcset` 必须配 `sizes`（缺省按 100vw 下载最大图）。
  - INP：DOM 读写分批，避免布局抖动；高频事件节流；先同步更新 UI，再把重计算推给 Worker 或延后任务；避免高频 `setInterval` 轮询。
  - 第三方：脚本放页尾并 `defer`；关键第三方库可自托管。
  - CSS 包含：`contain: layout style paint` 隔离独立组件；`will-change` 仅在悬停等短时使用，勿全局滥用；复杂长页才用 `content-visibility`。
  - 字体：只预加载首屏关键字体（带 `crossorigin`）并子集化，字体无需 `fetchpriority="high"`。
  - 视频：写尺寸、`poster`、非关键用 `preload="none"`、WebM + MP4、离屏 `loading="lazy"`；不要盲目自动播放大视频。
  - 缓存（Service Worker）：带哈希静态资源 CacheFirst，HTML 用 NetworkFirst，可容忍陈旧的 API 用 StaleWhileRevalidate；限制条目与过期；不要大量缓存不透明响应；POST 不能缓存，离线提交用后台同步队列。
  - 拆包：用动态 `import()` 按路由/交互拆分，分离 vendor 与业务代码。
- **取代的老写法**：CSS `@import`（串行请求链）；`<head>` 里放大体积非关键 JS；单一巨型 `app.js`。
- **降级/兼容**：均为【广泛可用】；`scheduler.yield` 需检测（见 `references/web/performance-responsiveness.md` 拆分长任务一节）。
- **坑点**：`Cache-Control: no-store` 会让页面失去 bfcache 资格，仅用于真正私密数据，一般用 `no-cache`/`max-age=0`；`content-visibility:auto` 的无障碍需手动验证；high 优先级永远要克制。

### 伪元素中的分辨率适配图（`::before`/`::after` + `image-set()`）
- **场景信号**：「图标用伪元素加，且按分辨率和格式择优」。
- **现代做法**：在伪元素的 `content: image-set(...)`（或 `content:""` + `background-image: image-set(...)`）里按 AVIF → WebP → PNG 排序，各给 1x/2x，并配 `type()`；两个描述符均可省略。
- **取代的老写法**：为图标多加 DOM 节点；固定单一 PNG。
- **降级/兼容**：【广泛可用】。在 `image-set()` 之前先写 `content: url("icon.png")` 作回退。
- **坑点**：`content` 里的图片没有替代文本语义，仅限装饰；同样不被预加载扫描器发现。
## 最小示例（加载优先级与懒加载）

```html
<!-- LCP 主图：预加载 + 高优先级，声明宽高防位移 -->
<link rel="preload" as="image" href="hero.avif" type="image/avif" fetchpriority="high">
<img src="hero.avif" alt="产品主图" fetchpriority="high" width="1200" height="630">
<!-- 首屏以下图片：原生懒加载 + 异步解码 -->
<img src="gallery-1.avif" alt="细节图" loading="lazy" decoding="async" width="800" height="450">
<script>
  // 非关键遥测降权，不与关键接口抢带宽；不支持 priority 的浏览器忽略该键
  fetch("/api/telemetry", { method: "POST", body: "{}", priority: "low" });
</script>
```
