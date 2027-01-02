# 后台、存储与消息（开发后台逻辑 / MV2 迁 MV3）

> 何时读：后台逻辑、定时器、状态丢失 → Service Worker 生命周期、扩展存储；组件之间通信 → 消息传递；拦截或改写请求 → 声明式网络拦截。MV2 迁 MV3 时先读 `references/ext/core.md` 总则里的「取代的老写法」，再读本文件（后台页 → Service Worker、`localStorage` → `chrome.storage`、`webRequestBlocking` → 声明式拦截）。

## Service Worker 生命周期（`chrome.alarms` / `storage.session`）
- **场景信号**："后台变量丢了""定时器不触发""监听器偶尔不工作"。
- **现代做法**：
  - 空闲约 30 秒被终止，不能用全局变量存状态；每个事件处理都当作刚冷启动，按需读存储。
  - 定时用 `chrome.alarms.create(name, { periodInMinutes })`，最小间隔 0.5 分钟；不用 `setTimeout/setInterval`。
  - 存储分层：跨重启且同步用 `storage.sync`；跨重启本地用 `storage.local`；仅挨过 SW 重启用 `storage.session`。
  - 所有事件监听器必须在顶层同步注册，条件判断放到回调内部（读 `enabled` 再决定是否处理）。
  - 初始化默认值与菜单放 `runtime.onInstalled`，按 `details.reason === 'install'` 区分。
  - 每日计数同时存日期，日期变化即重置。
  - 确需保活：优先 offscreen 文档，其次打开的端口；每次 storage 调用会重置空闲计时，但不要滥用保活。
- **取代的老写法**：MV2 常驻背景页思维、`let count = 0` 全局计数、异步里再注册监听器。
- **最小示例**：
```js
chrome.alarms.create('poll', { periodInMinutes: 1 });
chrome.alarms.onAlarm.addListener(a => { if (a.name === 'poll') check(); });
```
- **降级/兼容**：【广泛可用】。
- **坑点**：异步/条件注册的监听器会错过重启后回放的事件；`webNavigation` 计数记得只处理 `frameId === 0`。

## 扩展存储（`chrome.storage`）
- **场景信号**："保存用户设置""跨设备同步偏好""存临时令牌"。
- **现代做法**：
  - 需要 `storage` 权限。`local` 约 10 MB 存主要数据；`sync` 跨设备同步仅放小偏好；`session` 浏览器关闭才清空，适合令牌、临时缓存、进行中状态，仅 MV3。
  - 读取用解构默认值：`const { count = 0 } = await chrome.storage.local.get('count')`；`get(null)` 取全部。
  - `chrome.storage.onChanged` 在所有上下文通用，回调给出 `changes` 与 `areaName`。
- **取代的老写法**：`localStorage`（service worker 里不可用，且无跨上下文变更通知）。
- **降级/兼容**：【广泛可用】。
- **坑点**：`sync` 配额——单项 8,192 字节、最多 512 项、总计 102,400 字节、每小时 1,800 次写、每分钟 120 次写；大数据拆多键或改用 `local`；`sync` 数据会传到云端，隐私披露要写。

## 消息传递（`runtime.sendMessage` / `onMessage` / `connect`）
- **场景信号**："弹窗和后台通信""内容脚本拿后台数据""offscreen 把结果交回来"。
- **现代做法**：
  - 一次性消息用 `sendMessage`；需要异步回复时监听器里用 IIFE 并 `return true` 保持通道。
  - 持续/流式通信用 `runtime.connect({ name })` 端口，接收端按 `port.name` 过滤。
  - 向内容脚本发消息用 `tabs.sendMessage(tabId, ...)`，包 `try/catch`：脚本未注入或页面已跳转会抛错。
  - 内容脚本启动后主动发 `CONTENT_READY` 握手，后台收到再下发初始数据，避免在 `tabs.onUpdated` 里抢发。
  - 同一消息类型只让一个监听器回复，其余监听器对不处理的消息返回 `undefined`。
- **取代的老写法**：`.then(sendResponse)` 却忘了 `return true`（回复永远到不了）。
- **降级/兼容**：监听器直接返回 Promise 需 Chrome 99+【广泛可用】，仅在 `minimum_chrome_version` ≥ 99 时用；绝不能与 `sendResponse`/`return true` 混用。
- **坑点**：多个监听器都调 `sendResponse` 只有第一个生效；offscreen 文档仅有 `runtime.sendMessage/onMessage/getURL` 与标准 Web API，没有 `downloads`、`tabs`、`action` 等，所有 `chrome.*` 工作交给 service worker，两边靠消息桥接。

## 声明式网络拦截（`declarativeNetRequest`）
- **场景信号**："拦广告/追踪器""重定向请求""改请求头"。
- **现代做法**：
  - 申请 `declarativeNetRequest`，manifest 的 `declarative_net_request.rule_resources` 指向静态规则 JSON；运行时用 `updateDynamicRules({ addRules, removeRuleIds })`。
  - 规则含 `id`（唯一整数）、`priority`、`action.type`（`block/redirect/allow/modifyHeaders/allowAllRequests/upgradeScheme`）、`condition.urlFilter` 与 `resourceTypes`。
  - `urlFilter` 用 `||域名` 锚定域名起始，`*` 通配，`^` 分隔符。
  - 调试用 `onRuleMatchedDebug`（需 `declarativeNetRequestFeedback`，只在未打包加载时有效）；生产环境统计拦截数需用 `webRequest` 观察（仅观察，需主机权限）自行计数。
- **取代的老写法**：`webRequestBlocking` 的阻塞式拦截。
- **降级/兼容**：【广泛可用】。
- **坑点**：配额——静态规则每扩展保证 30,000 条，另有 300,000 条共享池；动态规则 30,000；会话规则 5,000。不写 `resourceTypes` 时默认不含主框架。
