# 联网、登录与本地模型

> 何时读：登录与外部接口（CORS、API 密钥存放、OAuth）→ 外部 API 调用、身份认证；扩展里用本地模型 → 内置语言模型。

## 外部 API 调用（`fetch` + `host_permissions`）
- **场景信号**："在扩展里调天气/翻译接口""请求被 CORS 拦了""API key 放哪"。
- **现代做法**：
  - 先判断对方是否允许跨域：带自定义 Origin 请求，看响应头 `Access-Control-Allow-Origin` 是 `*` 或该 Origin 就无需额外权限。
  - 不支持就在 `host_permissions` 里只加该 API 的域名。
  - 请求在 service worker、弹窗、侧边栏均可发；封装函数里检查 `response.ok`，`TypeError` 视为网络错误。
  - 密钥不要写死进发布包：用户自带密钥存 `chrome.storage.local`，自有后端用 `chrome.identity` 认证；占位符明确写成 `YOUR_API_KEY_HERE`。
  - 长轮询/常驻连接用 offscreen 文档，周期轮询用 `chrome.alarms`。
- **取代的老写法**：为了调一个接口声明 `<all_urls>`。
- **降级/兼容**：【广泛可用】。
- **坑点**：内容脚本里的 `fetch` 遵循"网页"的 CORS 规则，不享受扩展的主机权限，跨域请求应转交 service worker。

## 身份认证（`chrome.identity`）
- **场景信号**："加第三方账号登录""获取用户邮箱头像""接 OAuth 授权"。
- **现代做法**：
  - 第三方身份提供方：声明 `identity` 权限和 `oauth2.client_id` / `oauth2.scopes`（按所选提供方的控制台填写），用 `await chrome.identity.getAuthToken({ interactive: true })` 取令牌，再带 `Bearer` 调该提供方的 userinfo 端点。
  - 登出：`removeCachedAuthToken({ token })`，需要彻底失效再调用服务端撤销接口。
  - 第三方 OAuth：`chrome.identity.getRedirectURL()` 得到回调地址，`launchWebAuthFlow({ url, interactive: true })` 后从返回 URL 解析 `code`。
  - 错误按文案区分"用户取消 / 未授权 / 其他"给出不同提示。
  - 开发期固定扩展 ID：打包一次，从 `.crx` 的 manifest 取公钥，写入开发版 manifest 的 `"key"` 字段。
  - 交付时必须提醒：上架后用商店分配的扩展 ID 更新 OAuth 客户端。
- **取代的老写法**：回调式 `getAuthToken(cb)` 手动包 Promise。
- **降级/兼容**：Promise 版 `getAuthToken` 需 Chrome 116+【广泛可用】；低版本用回调包装。
- **坑点**：OAuth `client_id` 绑定扩展 ID；未打包加载的 ID 由目录路径推导，挪文件夹就变；商店版 ID 永久固定且与开发版不同。

## 内置语言模型（`LanguageModel`）
- **场景信号**："扩展里调用本地 AI 总结网页""Prompt API"。
- **现代做法**：
  - `LanguageModel` 在 service worker、弹窗、侧边栏等扩展上下文均可用，无需额外 manifest 权限。
  - 先 `globalThis.LanguageModel` 特性检测，再 `availability({ expectedInputs, expectedOutputs })`，为 `unavailable` 时给提示。
  - 创建会话时用 `initialPrompts` 设系统提示，`monitor` 监听 `downloadprogress` 显示模型下载百分比；流式输出用 `for await (const chunk of session.promptStreaming(...))` 并**追加**到界面；用完 `session.destroy()`。
  - 扩展独有 `await LanguageModel.params()`，返回 `defaultTopK/maxTopK/defaultTemperature/maxTemperature`（示例值 3/128/1/2），可据此设 `temperature`、`topK`。
  - 总结当前页时从侧边栏读正文，用 `tabs` + `host_permissions`，不用 `activeTab`；正文先裁剪（示例取前 4000 字并剔除 script/style/nav/footer/header）。
- **取代的老写法**：`self.ai.languageModel.create()` 旧命名空间；manifest 里已过期的 `aiLanguageModelOriginTrial` 权限（应删除）。
- **降级/兼容**：Chrome 138+ 【新近可用】；不可用时显示"此浏览器/设备不支持"，不要抛错。
- **坑点**：流式块要累加而不是覆盖；点击侧边栏按钮不触发 `activeTab`。
