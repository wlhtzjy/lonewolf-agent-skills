# 标签页、窗口与屏幕捕获

> 何时读：标签页、窗口、截屏 → 标签页与窗口管理、标签页与屏幕捕获。

## 标签页与窗口管理（`tabs` / `tabGroups` / `windows`）
- **场景信号**："按域名自动分组标签""关掉重复标签""调整窗口大小"。
- **现代做法**：
  - 权限按访问路径选最小集：只读当前活动页且有直接用户手势 → `activeTab` 即可拿到该页 `url/title`，不必声明 `tabs`；要枚举/监听非活动页或后台读取 → `tabs`（敏感字段 `url/title/favIconUrl`）；分组另需 `tabGroups`。
  - 查询：`tabs.query({ active: true, currentWindow: true })` 解构首项；按 URL 模式过滤用 `url: '*://mail.google.com/*'`。
  - 分组：`tabs.group({ tabIds })` 得 `groupId`，再 `tabGroups.update(groupId, { title, color, collapsed })`；加入已有组传 `groupId`；`tabs.ungroup`。颜色可选 grey/blue/red/yellow/green/pink/purple/cyan/orange。
  - 按域名分组时，对 `new URL(tab.url)` 做 `try/catch`（无 url 的标签会抛错），同域超过 1 个标签才建组。
  - 窗口：只有 `getAll`、`getLastFocused`、`getCurrent`、`get(id)`、`create`、`update`、`remove`，加 `{ populate: true }` 才带 `tabs` 数组；`update` 可设 `left/top/width/height/state`（`normal/minimized/maximized/fullscreen`）。
- **取代的老写法**：`chrome.windows.query()`——不存在，调用抛 `is not a function`。
- **降级/兼容**：【广泛可用】。
- **坑点**：无 `tabs` 权限时非活动页的 `url` 等字段静默缺失，分组逻辑会全部落入 catch；`activeTab` 只覆盖手势命中的那一个活动页，不能替代后台枚举所需的 `tabs`。

## 标签页与屏幕捕获（`tabCapture` / `desktopCapture` / `offscreen`）
- **场景信号**："录制当前标签页""录屏""抓取标签音频"。
- **现代做法**：
  - 只录当前标签用 `tabCapture`（权限 `tabCapture`，无需选择器、不需要 `tabs`）；需要用户挑选屏幕/窗口才用 `desktopCapture`。
  - 流程：service worker 调 `chrome.tabCapture.getMediaStreamId({ targetTabId })` 得流 ID，经消息传给 offscreen 文档，在其中用 `getUserMedia`（`chromeMediaSource: 'tab'` + `chromeMediaSourceId`）取流并 `MediaRecorder` 录制。
  - `desktopCapture.chooseDesktopMedia(源数组, tab, cb)` 在 service worker 里必须传 `targetTab`，且该 tab 要带 `url`，所以需声明 `tabs` 权限；`streamId` 为空表示用户取消。
  - 保存：offscreen 无法用 `chrome.downloads`，把 Blob URL 消息发回 service worker 由其下载。
  - 防重复启动：状态机 `idle → starting → recording → stopping → idle`，存在 `chrome.storage.session`；过渡态直接忽略点击；失败要回到 `idle`，结束时用 `finally` 清角标。
- **取代的老写法**：用内存变量 `isRecording` 判重（service worker 重启即丢，且挡不住快速双击）。
- **降级/兼容**：【广泛可用】。
- **坑点**：二次捕获报 `Cannot capture a tab with an active stream`；同一时刻只允许一个 offscreen 文档，`createDocument` 也要加锁；不传 `targetTab` 报 `A target tab is required...`；tab 无 url 报 `targetTab doesn't have URL field set.`。
