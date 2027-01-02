# 总则与权限（任何任务先读）

> 何时读：任何扩展任务开工先读「总则」；权限怎么申请 → 「权限策略」，涉及增删或解释权限、商店以权限为由驳回时同读。

## 总则：只写 MV3，先过红线（`manifest_version: 3`）
- **场景信号**：用户说"做一个 Chrome 插件""帮我改这个扩展""manifest 报错"。
- **现代做法**：
  - 遇到后台逻辑就用 `background.service_worker`；工具栏入口用 `chrome.action`；注入用 `chrome.scripting.executeScript`；`host_permissions` 与 `permissions` 分开写。
  - 遇到异步一律 `async/await`，不写 `.then()` 链。
  - 页面里不写内联脚本与内联事件，统一 `<script src>` + `addEventListener`。
  - 使用任何 `chrome.action.*`（`setBadgeText`/`setIcon`/`onClicked`）前，manifest 必须有 `"action"` 键，哪怕是 `{}`，否则 `chrome.action` 为 `undefined`。
  - 交付前自检：权限最小化、`host_permissions` 限定具体域名、异步操作有错误处理。
- **取代的老写法**：`background.scripts`、`chrome.browserAction`、`chrome.tabs.executeScript`、把主机匹配塞进 `permissions`。
- **降级/兼容**：【广泛可用】。
- **坑点**：`tab.url`/`tab.title` 没有 `tabs` 权限时静默返回 `undefined`，不报错；`chrome.windows` 没有 `.query()`。

## 权限策略（`permissions` / `host_permissions` / `activeTab` / `optional_permissions`）
- **场景信号**："权限太多被审核打回""点侧边栏按钮读不到页面""运行时申请权限报 user gesture"。
- **现代做法**：
  - `permissions` 管 API，`host_permissions` 管源；后者尽量限定具体域名，宽泛匹配会招致审核加严。
  - **先说明影响再问访问时机，不照抄“任意网站”**：对“所有网址 / 任意网站”的要求，先说明 `<all_urls>` 会让扩展有机会读取匹配网站的页面内容、权限范围很广；再只问一个决定实现的澄清：“只在你点击后读取当前页，还是需要后台自动读取所有站点？”未得到答复前不输出 manifest、权限数组或代码。
  - 当前页由直接手势触发时用 `activeTab`；只有读取或改动 DOM 才加 `scripting`。后台跨站读取先考虑 `optional_host_permissions` 并在用户触发时申请；持久宽泛权限需先解释影响、取得明确确认后才提供配置。
  - 读 `tab.url/title` 的最小权限按访问路径选：只读**当前活动页**且由直接用户手势触发 → 用 `activeTab`，不声明 `tabs`；要读**非活动页**或无手势后台读取 → 声明 `tabs`；要**跨站注入或读页面内容** → `scripting` + 明确限定域名的 `host_permissions`。能用 `activeTab` 覆盖的场景不要顺手加 `tabs`。
  - `activeTab` 的文档化触发包括执行扩展 action、context menu、`commands` 快捷键、接受 omnibox 建议。若 action 打开 popup，授权来自 action 激活；popup 内按钮本身不能被当作新的授权事件。侧边栏等未列明的入口不得推定已获得 `activeTab`，要按真实入口验证并选择权限；`permissions.request()` 则须直接放在用户手势处理器中。
  - 可选能力放 `optional_permissions`，用 `permissions.request/contains/remove` 管理。
  - 在 service worker 的 `onMessage` 里申请时，`permissions.request()` 必须是监听器的第一条语句，之前不能有任何 `await`；等待其返回值没问题。
- **权限最小化对照**（按功能选最小集，不叠加）：
  | 功能 | 最小权限路径 | 不要顺手加 |
  |---|---|---|
  | 点击图标后读/改当前活动页 | `activeTab`（+ 需要注入时 `scripting`） | `tabs`、宽泛 `host_permissions` |
  | 后台枚举/监听所有标签的 url/title | `tabs` | `<all_urls>` |
  | 只在固定几个站点注入 | `scripting` + 具体域名 `host_permissions` | `<all_urls>` |
  | 可选的额外站点能力 | `optional_host_permissions` + 运行时申请 | 安装即全量声明 |
  | 录当前标签页 | `tabCapture`（+ `offscreen`） | `tabs`、`desktopCapture` |
- **取代的老写法**：在监听器里先读存储再申请权限（手势已失效，抛 `This function must be called during a user gesture`）。
- **降级/兼容**：【广泛可用】。
- **坑点**：用户手势能随一次 `sendMessage` 跳转传到 service worker，但只在那一个同步回合内有效。
