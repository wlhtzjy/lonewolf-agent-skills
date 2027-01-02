# 浏览器深度排障（DevTools 级证据链）

页面「打不开、登不上、很慢、越用越卡」时，不靠画面猜，靠浏览器底层证据定位：无障碍树快照、控制台、网络请求、性能轨迹、堆快照。适用于任何能拿到这些证据的通道（开发者工具界面、自动化协议、命令行驱动的浏览器）；工具名随通道变，判定顺序不变。

## 总则：证据分级与取数纪律

- **结构快照优先于截图**：无障碍树快照是文本、快、带元素标识，适合自动化与语义判定；截图只在需要看视觉状态时用。元素找不到先重取快照（页面已变、旧标识失效），不拿旧标识硬点。
- **先等后看**：导航后等目标内容出现再取快照；顺序固定为导航 → 等待 → 快照 → 交互，并行调用不打乱这个顺序。
- **大输出落文件、本地过滤**：快照、轨迹、审计报告体积大时写文件，只把过滤后的结论带进上下文；列表类数据用分页与类型过滤缩小范围；交互动作默认不回带整页快照，需要确认状态时才要。
- **保留跨导航证据**：查登录跳转、加载期问题时开启「保留已清除的请求/消息」，否则跳转前的 302 与报错会被冲掉，证据链断在最关键处。
- **不改代码也能打点**：需要在某行看运行时值时用日志点（logpoint，支持源码映射），输出进控制台，不动源码、不重新构建。
- **样式问题看级联**：元素样式不对时查计算样式+匹配规则+级联+CSS 变量，以浏览器给出的结果为准，不靠读源码推测谁覆盖了谁。
- **安全边界**：深度排障通道能看到浏览器配置里的全部内容（已登录账号、Cookie、页面数据）。只用隔离的独立配置跑自动化与审计；日常主配置不接入；工具默认带遥测/更新检查的，启动时关掉；性能轨迹可能把 URL 发给外部真实用户数据服务，敏感页面先关该项。

## 登录失败 / 401 / 403 / 被踢回登录页

判定顺序：先看请求有没有带对凭证，再看凭证为什么没被种下或没被带上。

1. 列最近网络请求（含保留的），定位失败请求（401/403）或跳转（302/307）。
2. 看该请求的 `Cookie` 请求头：会话 Cookie 在不在、名字对不对。HttpOnly Cookie 脚本读不到，但浏览器会自动带在请求头里，这是查它的唯一正道。
3. 没有现成请求时主动触发一个：刷新页面，或在页面里 `fetch` 当前地址，再看新请求的请求头。
4. Cookie 缺失或被拒，往回追种 Cookie 的那次响应（登录/握手）的 `Set-Cookie`，逐项核对：
   - Path 不匹配（如 `Path=/api` 却请求 `/`）；
   - Domain 过窄（如种在 `api.` 子域，主站带不上）；
   - `Secure` 标记配了 http 页面（永不发送）；
   - `SameSite=Strict` 跨站跳转被扣下；
   - `Expires`/`Max-Age` 已过期。
5. 先看浏览器自带的问题清单（控制台 issue 类消息）：SameSite=None 没配 Secure、第三方 Cookie 被拦、跨 scheme、分区 Cookie 属性写错，这类浏览器会直接报，省得逐个猜。

易踩坑：

- 用脚本删 HttpOnly Cookie 会**静默失败**，看起来删了其实还在。要测未登录/首次访问状态，开隔离上下文（独立存储分区）从零开始，测完关掉，不污染现有会话。
- `cookieStore` API 只在安全上下文（https、localhost）可用，且全是异步，调用要 `await`；http 页面退回 `document.cookie`。
- 非 HttpOnly 的偏好类 Cookie 可用 `cookieStore.getAll()/set()/delete()` 直接读写；删除时 Path/Domain 对不上同样删不掉。

同意横幅合规测法：隔离上下文打开页面 → 点同意前先记 Cookie 基线并确认没有第三方追踪请求先发 → 点拒绝 → 对比 Cookie 差集，只应剩必要项与同意状态本身 → 再走「撤销同意」入口，确认已种的非必要 Cookie 被清、后续不再发追踪请求 → 关上下文收尾。

## 首屏慢：LCP 四段拆解

LCP（最大内容绘制）≤2.5 秒为好，2.5–4.0 待改进，>4.0 差。它由四段无缝拼成，先量哪段是瓶颈再动手，顺序反了白优化（图压小了但渲染被堵，省下的时间只会挪到渲染段）。

| 段 | 理想占比 | 含义 |
|---|---|---|
| TTFB | ~40% | 导航开始 → HTML 首字节 |
| 资源加载延迟 | <10% | TTFB → 浏览器开始下 LCP 资源 |
| 资源加载时长 | ~40% | 下载 LCP 资源本身 |
| 元素渲染延迟 | <10% | 资源下完 → 元素真正画出来 |

两个「延迟」段应尽量接近零，哪段占比异常先修哪段。

流程：带刷新录一次性能轨迹 → 看 LCP 分解与三类洞察（文档延迟、渲染阻塞、LCP 资源是否可被早发现）→ 用下面的片段确认 LCP 元素是谁（`url` 为空说明是文本块）→ 在网络瀑布里看该资源的开始时刻与耗时 → 查 HTML 常见病（首屏图被懒加载、缺优先级、head 里同步脚本）。

```js
// 确认 LCP 元素与原始时序
async () => await new Promise(resolve => {
  new PerformanceObserver(list => {
    const e = list.getEntries().at(-1);
    resolve({ tag: e.element?.tagName, id: e.element?.id,
      url: e.url, startTime: e.startTime, size: e.size });
  }).observe({ type: 'largest-contentful-paint', buffered: true });
})
```

```js
// 首屏常见病速查：视口内懒加载图 / 大图缺 fetchpriority / head 同步脚本
() => {
  const inView = r => r.width > 0 && r.height > 0 && r.right > 0 &&
    r.bottom > 0 && r.left < innerWidth && r.top < innerHeight;
  const hits = [];
  document.querySelectorAll('img[loading="lazy"]').forEach(img => {
    if (inView(img.getBoundingClientRect()))
      hits.push(['视口内懒加载图', img.currentSrc || img.src]);
  });
  document.querySelectorAll('img:not([fetchpriority])').forEach(img => {
    const r = img.getBoundingClientRect();
    if (inView(r) && r.width * r.height > 50000)
      hits.push(['大图缺 fetchpriority', img.currentSrc || img.src]);
  });
  document.querySelectorAll('head script[src]:not([async]):not([defer]):not([type="module"])')
    .forEach(s => hits.push(['head 同步脚本', s.src]));
  return hits;
}
```

按瓶颈段修：

- **加载延迟大**：LCP 资源没被早发现（JS/CSS 里加载、`data-src`、懒加载）。改标准 `<img src>` 写进初始 HTML；LCP 图永不懒加载；加 `fetchpriority="high"`；不可发现时用 `<link rel="preload" fetchpriority="high">`；跨域资源加 `preconnect` 或同源托管。
- **渲染延迟大**：大样式表、head 同步脚本、长任务堵主线程。内联关键 CSS、非关键资源延后；拆长任务；服务端直出 HTML 让元素一开始就在文档里。
- **加载时长大**：资源太大或太远。现代格式（AVIF/WebP）+ 响应式尺寸、CDN、缓存头；LCP 是文本且被字体堵时用 `font-display: swap`。
- **TTFB 大**：重定向链、源站慢。砍重定向、边缘缓存 HTML、保证页面可进往返缓存（bfcache）。

修完用同一口径重录轨迹对比四段，瓶颈段应明显收缩；再用弱网+CPU 限速（如 Fast 3G + 4 倍 CPU 节流）复测，实验室数据与真实用户差家常出在这里。注意 LCP 元素判定有启发式排除：透明度 0、铺满视口（疑似背景）、占位/低信息量图不算；尺寸按视口内可见面积计，图片取可见与原始尺寸的较小者，边距不计。

## 越用越卡：内存泄漏三快照法

先分清泄漏在页面端还是服务端。页面端用三张堆快照对比，不读原始快照文件（体积巨大），只用工具的汇总与对比功能。

1. **基线**：初始状态拍一张。
2. **目标**：做一轮可疑操作（开弹窗、切页、加数据）后拍一张；同一组操作重复约 10 次放大泄漏再拍，信号更清楚。
3. **收尾**：把操作全部撤销、回到初始状态再拍一张。撤销后不回落的量就是泄漏嫌疑。

对比顺序：先看三张的汇总总量 → 对比基线与目标的类级增量（先摘要、后只对可疑类钻明细）→ 对增长的类查保留链与支配者（谁还攥着它不放）→ 保留路径指向业务代码才改代码。查完关闭已加载的快照释放工具自身内存。

常见元凶与修法：

- 全局对象（window/document）上的监听没摘：组件卸载时 `removeEventListener` 成对出现。
- 脱离文档的 DOM 节点仍被变量引用：先报用户确认再清——有些是故意缓存的导航树，擅自置空会改坏功能。
- 无界缓存/数组/Map 只进不出：加上限、LRU，或改 WeakMap/WeakSet 让生命周期跟对象走。
- 闭包顺手捕获大对象：用完置空或缩小捕获范围。
- 误挂全局的变量：严格模式+显式声明，不往 window 上塞状态。

分类过滤能直达嫌疑：被脱离 DOM 保留的、被事件处理保留的、被闭包上下文保留的、被控制台日志保留的（console 打印大对象本身就能留住它）。

## 无障碍审计：自动打底 + 结构核对

1. **自动审计打底**：跑一遍 Lighthouse 无障碍审计（导航模式能抓加载期问题）。报告文件不要整份读入，用脚本只抽失败项的 id、标题与元素定位。
2. **浏览器自带问题清单**：控制台 issue 类消息常直接报缺标签、ARIA 写错，先看它。
3. **结构核对**：无障碍树快照看标题层级不跳级、地标齐全；DOM 顺序（读屏顺序）与视觉顺序对照截图核对，浮动/绝对定位最容易把逻辑顺序打乱。注意 `opacity:0` 只是看不见、读屏仍读得到，`display:none`/`aria-hidden` 才是对辅助技术隐藏，三者别混用。
4. **标签与替代文本**：图标按钮必须有可访问名；表单控件逐个查关联标签；图片查 alt。
5. **键盘与焦点**：Tab 逐个走焦点看落点顺序；弹窗打开焦点必须进弹窗并困在里面，关闭后回到触发元素。
6. **触控与对比度**：触控目标 ≥48×48px 且间距够；正文对比度 ≥4.5:1、大字 ≥3:1。渐变/图片背景上的文字自动测不准，截图人工判读。

```js
// 找没标签的表单控件
() => [...document.querySelectorAll('input, select, textarea')]
  .filter(i => i.type !== 'hidden' && i.labels?.length === 0 &&
    !i.getAttribute('aria-label') && !i.getAttribute('aria-labelledby'))
  .map(i => ({ tag: i.tagName, id: i.id, name: i.name, placeholder: i.placeholder }))
```

```js
// 文档级全局项：lang / title / viewport / 减少动效
() => ({
  lang: document.documentElement.lang || '缺失：读屏发音靠它',
  title: document.title || '缺失',
  viewport: document.querySelector('meta[name="viewport"]')?.content || '缺失',
  reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
})
```

对比度速算（简化版，不处理透明与渐变，正式审计用专业工具）：取元素计算样式的前景/背景色，按相对亮度公式算比值，低于 4.5（大字 3）即不合格。

## 扩展实测流程

装未打包扩展 → 确认扩展 ID → 触发其弹窗/侧边栏动作 → 在后台 Service Worker 上下文里执行脚本查状态、触发后台行为（与页面上下文分开，别混）→ 打开目标页面取快照，确认内容脚本注入的元素真的在。工具缺失先查启动时有没有开启扩展类工具开关，改配置后要重启服务才生效。

## 排障通道连不上：先查配置，别乱试

1. 先读配置文件本身（参数拼写、环境变量、连接模式），多数「连不上」是配置问题，不是工具坏了。参数拼错的典型症状：服务起来了却开个空的新配置、页面列表为空。
2. 工具只剩几个只读的：多半是客户端开了只读/计划模式，或启动时用了精简模式（只给导航、脚本、截图）；扩展/内存/网络模拟类工具需要启动时开对应类别开关。
3. 连接已运行浏览器报找不到调试端口文件：确认目标浏览器在运行、已在浏览器 inspect 页（remote-debugging 项）打开远程调试开关，然后只用最简单的「列页面」验证，不要直接重试原来那条复杂命令；还不行再考虑显式调试地址、沙箱限制。
4. 仍不清楚：先跑工具自带 `--help` 验证安装与运行时环境；开日志文件参数留痕再分析；加大启动超时（个别平台默认太短）。
5. 版本门槛先核对：连接已运行实例、开发者工具界面联动等新功能有浏览器最低版本要求，版本不够直接停并明说，不轮询重试。

## 验收口径

排障结论必须带证据：哪条请求、哪个响应头、哪段占比、哪类对象增长。修完用同一通道同一口径复测（重录轨迹、重拍快照、重跑审计），前后数字对比才算修好；只改代码没复测的，交付时明说未验证。

## 无障碍测量片段（可直接跑）

触控目标批量扫（报 <48×48 的可交互元素清单，不只测单个）：

```js
() => [...document.querySelectorAll('a, button, input, select, textarea, [role="button"], [tabindex]')]
  .filter(el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && s.visibility !== 'hidden' && s.display !== 'none'; })
  .map(el => { const r = el.getBoundingClientRect();
    return { tag: el.tagName, text: (el.innerText || el.getAttribute('aria-label') || '').slice(0, 20),
             w: Math.round(r.width), h: Math.round(r.height) }; })
  .filter(x => x.w < 48 || x.h < 48)
```

对比度计算（修坑版）：相对亮度公式算比值，但三坑必须处理——①元素自身背景透明时**向上溯祖先**找第一个非透明背景（透明色解析成黑会全错）；②alpha 通道先与下层背景合成再算；③渐变/背景图不处理，改截图人工判或注入专业审计工具。

```js
(el) => {
  const parse = c => { const m = c.match(/[\d.]+/g).map(Number); return { r: m[0], g: m[1], b: m[2], a: m[3] ?? 1 }; };
  const over = (f, b) => ({ r: f.r*f.a + b.r*(1-f.a), g: f.g*f.a + b.g*(1-f.a), b: f.b*f.a + b.b*(1-f.a), a: 1 });
  let bg = { r: 255, g: 255, b: 255, a: 1 }; const chain = [];
  for (let n = el; n; n = n.parentElement) chain.unshift(parse(getComputedStyle(n).backgroundColor));
  for (const c of chain) if (c.a > 0) bg = over(c, bg);
  const fg0 = parse(getComputedStyle(el).color); const fg = fg0.a < 1 ? over(fg0, bg) : fg0;
  const lum = ({ r, g, b }) => [r, g, b].map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  const [l1, l2] = [lum(fg), lum(bg)].sort((a, b) => b - a);
  return Math.round(((l1 + 0.05) / (l2 + 0.05)) * 100) / 100; // 正文须 ≥4.5，大字 ≥3
}
```

查官方文档省 token：部分文档站文章 URL 加 `.md.txt` 后缀可取干净 markdown 原文，先试这个再抓整页 HTML。

现代化改造的旧模式扫描与误报判定见 `references/web-mechanism.md`（保留/可改判定表、不凑 0 纪律）。
