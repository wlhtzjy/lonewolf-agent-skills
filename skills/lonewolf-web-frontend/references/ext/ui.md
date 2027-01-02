# 界面形态

> 何时读：弹窗、侧边栏、DevTools 面板、右键菜单、地址栏关键字、扩展图标。

## 弹窗界面（`action.default_popup`）
- **场景信号**："点图标弹出面板""点击图标不弹窗而是做别的"。
- **现代做法**：
  - manifest `action.default_popup` 指向页面；尺寸靠 body/html 的 CSS 设定，最大约 800×600。
  - 失焦即关闭，状态必须存 `chrome.storage`：输入时 `set`，`DOMContentLoaded` 时读取恢复。
  - 与后台通信用 `sendMessage` 或 `runtime.connect`。
  - 想让图标点击执行动作：去掉 `default_popup` 并用 `action.onClicked`；也可运行时 `action.setPopup({ popup: '' })` 关闭弹窗、传路径再开启。
- **取代的老写法**：用内联脚本/内联事件；依赖弹窗常驻。
- **降级/兼容**：【广泛可用】。
- **坑点**：`action.onClicked` 仅在无弹窗时触发；`localStorage` 在弹窗里可用但 service worker 里不可用，统一用 `chrome.storage`。

## 侧边栏（`chrome.sidePanel`）
- **场景信号**："做一个常驻侧边栏""点图标打开侧边栏""不同网站显示不同面板"。
- **现代做法**：
  - 声明 `sidePanel` 权限和 `side_panel.default_path`——仅声明并不能打开，必须提供触发器。
  - 触发器三选一：无 `default_popup` 时在 `action.onClicked` 里 `await chrome.sidePanel.open({ windowId: tab.windowId })`；或一行 `sidePanel.setPanelBehavior({ openPanelOnActionClick: true })`；或菜单项/`commands` 快捷键里 `open`。也可传 `tabId` 只对某标签打开。
  - 同时有弹窗和侧边栏时，在弹窗里放按钮调用 `open()`。
  - 按标签定制：`sidePanel.setOptions({ tabId, path, enabled })`；`enabled: false` 可对特定标签禁用。
  - 读页面内容：向内容脚本 `tabs.sendMessage`，或 `scripting.executeScript`，权限用 `tabs` + `scripting` + `host_permissions`。
  - 选型：需要长时间阅读/多步交互用侧边栏；快速操作和设置用弹窗。
- **取代的老写法**：只在 manifest 声明就以为能用；依赖 `activeTab`。
- **最小示例**：
```js
chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true });
```
- **降级/兼容**：【广泛可用】。
- **坑点**：属性名是 `openPanelOnActionClick`，写成 `openPanelOnActionIconClick` 会同步抛 TypeError 并悄悄中止整个 service worker；用 `setPanelBehavior` 时不要再定义 `default_popup`（弹窗优先）；侧边栏每窗口一个实例，跨标签切换保持；侧边栏按钮点击不触发 `activeTab`。

## DevTools 面板（`devtools_page` / `devtools.panels.create`）
- **场景信号**："给开发者工具加一个面板""读取被检查页面的网络请求"。
- **现代做法**：
  - manifest 设 `devtools_page`；该页面仅在 DevTools 打开时运行、不可见，职责就是 `chrome.devtools.panels.create(标题, 图标, 面板页路径, 回调)`。
  - 面板页路径**相对扩展根目录**，不是相对 devtools.js；例如面板页放在 devtools 子目录的 panel 子目录里，就写从扩展根起算的完整相对路径，而不是只写文件名。
  - 取被检查标签页用 `devtools.inspectedWindow.tabId`；执行页面脚本用 `inspectedWindow.eval`；网络用 `devtools.network.onRequestFinished` / `getHAR`。
  - 与 service worker 通信用 `runtime.connect` 长连接，并在 `INIT` 消息里带上 tabId。
- **取代的老写法**：面板路径写成相对 devtools 页的相对路径（文件找不到，最常见的 bug）。
- **降级/兼容**：【广泛可用】。
- **坑点**：`chrome.devtools.*` 只在 devtools 页和面板内可用，service worker 里没有；每个 DevTools 窗口一个实例，关闭即销毁。

## 右键菜单（`chrome.contextMenus`）
- **场景信号**："选中文字右键翻译""右键保存链接""在标签页右键加选项"。
- **现代做法**：
  - 申请 `contextMenus` 权限，在 `runtime.onInstalled` 里 `create`（需 `id`、`title`、`contexts`）；标题里 `%s` 代表选中文本。
  - 点击统一在 `onClicked` 里按 `info.menuItemId` 分发；子菜单用 `parentId`；后续用 `update/remove/removeAll` 调整。
  - 动作完成后必须给反馈：通知、角标闪烁或注入 toast，不能静默。
- **取代的老写法**：每次 service worker 启动都重复创建同 id 菜单（会报重复 id）。
- **降级/兼容**：`contexts: ['tab']`（标签条右键）仅 Chrome M150+【新近可用】；低版本不要依赖，改用 `action` 菜单或快捷键。
- **坑点**：`tab` 上下文下 `onClicked` 的 `tab` 参数是被点击的那个标签页。

## 地址栏关键字（`omnibox`）
- **场景信号**："在地址栏输入关键词搜索我的站点""地址栏联想建议"。
- **现代做法**：
  - manifest 设 `omnibox.keyword`，用户输入关键字+空格激活。
  - `onInputChanged` 里短输入（<2 字）直接返回，`fetch` 后用 `suggest([{ content, description }])` 提供建议；`description` 支持 `<url>`、`<match>`、`<dim>` 标记；`setDefaultSuggestion` 设置首条提示。
  - `onInputEntered(text, disposition)` 按 `currentTab / newForegroundTab / newBackgroundTab` 分别用 `tabs.update` 或 `tabs.create`（后者 `active: false`）。
  - 建议数据来自接口时声明对应 `host_permissions`。
- **取代的老写法**：忽略 `disposition`，一律在当前标签打开。
- **降级/兼容**：【广泛可用】。
- **坑点**：`description` 是类 XML，用户文本需转义；接受 omnibox 建议属于可触发 `activeTab` 的用户手势。

## 扩展图标（`icons` / 运行时数据 URL）
- **场景信号**："生成插件图标""通知报 Unable to download all specified images"。
- **现代做法**：
  - 引用图标就必须真实存在且尺寸与声明一致（16/48/128 各一张独立 PNG）；无法生成就整体删掉 `icons` 与 `default_icon`，浏览器会用默认图标。
  - 用脚本（Pillow 或 canvas）批量生成各尺寸 PNG；商店要求 PNG，SVG 仅供开发。
  - `notifications.create` 的 `iconUrl`、`action.setIcon`、菜单图标同理：要么真实文件，要么运行时用 `OffscreenCanvas` 生成数据 URL。
- **取代的老写法**：三个尺寸都指向同一张图；引用根本没创建的文件。
- **降级/兼容**：【广泛可用】；SVG 不适用于商店提交。
- **坑点**：引用不存在的图片会导致整个通知调用失败，而不仅是图标缺失。
