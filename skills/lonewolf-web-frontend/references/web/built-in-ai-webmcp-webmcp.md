# 浏览器内置 AI 与 WebMCP·WebMCP：向代理暴露页面工具

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：WebMCP 总览 · 声明式表单工具 · 命令式 JS 工具

---

### WebMCP 总览（`document.modelContext`）
- **场景信号**：“让网页被浏览器里的 AI 助手调用”“把站内功能暴露成 agent 工具”“给页面加 MCP”“让助手代用户操作网站”。
- **现代做法**：
  - 选型：复杂/动态逻辑用命令式 `document.modelContext.registerTool()`；标准、自包含的表单用声明式 `<form toolname tooldescription>`。
  - 框架项目：React 用 `use-webmcp-tool` 的 `useWebMCP`，Angular 用 `provideExperimentalWebMcpTools` / `declareExperimentalWebMcpTool`，Vue 用 `@vueuse/core` 的 `useWebMCP`；**不要在组件里直接调 `registerTool()`**。
  - 命名用精确动词（`create-event`，不用 `start-event-creation-process`）；描述写“做什么、何时用”，用正向表述，不重复参数名/类型/枚举/默认值/上限（这些放 schema，非显然参数在其自身 description 里解释）。
  - 参数接收用户原始输入，别让 agent 先做换算；约束在代码里校验并返回可重试的描述性错误；处理限流；等 UI 状态更新完再返回。
  - 工具要原子、可组合、互不重叠；不要写“调用 A 后别调 B”之类流程控制，交给 agent；随页面/路由动态注册与注销；只读工具标 `annotations.readOnlyHint: true`；注销一律靠 `AbortSignal`。
  - 工具跑在客户端：密钥不进前端，后端数据走安全 API 层，重计算用 Worker/WASM/WebGPU。
- **取代的老写法**：给 agent 做屏幕抓取/模拟点击；起后端 MCP 服务再桥接页面。
- **最小示例**：见“命令式 JS 工具”。
- **降级/兼容**：【实验性·默认不用】早期预览，仅 Chromium 146.0.7672.0+，且需开启 `#enable-webmcp-testing` 实验标志；规范仍是社区草案。必须在 HTTPS 安全上下文。用 `'modelContext' in document` 检测，不支持则什么都不注册，页面照常工作。
- **坑点**：WebMCP 只支持 Tools，**没有** Resources/Prompts；不走 HTTP/SSE/stdio，页面本身就是工具注册表；对删除等不可逆操作，除非 UI 另有不受 agent 控制的人工确认，否则不要允许自动提交；数据变化快于 agent 反应时会拿到过期上下文。

---

### 声明式表单工具（`toolname` / `tooldescription` / `toolautosubmit`）
- **场景信号**：“把这个搜索/筛选表单开放给 AI 助手”“表单让 agent 自动填”“不写 JS 就变成工具”。
- **现代做法**：
  - 在 `<form>` 上加 `toolname`（唯一）、`tooldescription`（做什么/何时用，不列字段与限制，浏览器会据表单控件合成 JSON Schema）、可选 `toolautosubmit`。
  - 参数描述解析顺序：`toolparamdescription` → 关联 `<label>` 的文本 → `aria-description`。`toolparamdescription` 写取值含义/示例（如 `e.g., 330i`），不复述选项和限制；给单选组等一组控件加描述时，放在最近的父 `<fieldset>` 上。
  - 提交监听里 `event.preventDefault()`；若 `event.agentInvoked` 为真，用 `event.respondWith(promise)` 把结果直接回给 agent（无需跳转）；校验失败也要用它返回带字段名的错误文本。
  - 生命周期事件 `toolactivated`、`toolcancel`（带 `toolName`）：Chrome 156 起派发在 `document.modelContext`，更早版本在 `window`，用 `` `on${type}` in document.modelContext `` 检测后选目标。
  - 视觉反馈：`form:tool-form-active`（agent 正在使用的表单）、`button:tool-submit-active`（省略 `toolautosubmit` 时浏览器等待用户复核的提交按钮）。
  - `toolautosubmit` 只用于只读查询与低风险可撤销动作（搜索、过滤、加购物车、应用优惠码、存草稿）；删除、支付/下单、群发消息/发布内容、改密码/权限/账单信息一律不加，保留人工确认。
- **取代的老写法**：为同一表单再手写一套 `registerTool`（会重复注册）；用脚本模拟填表。
- **最小示例**：
```html
<form toolname="search-cars" tooldescription="按品牌与型号搜索车辆" toolautosubmit>
  <label for="m">品牌</label><input id="m" name="make" required>
  <input name="model" toolparamdescription="例如 330i、F-150" required>
  <button>搜索</button>
</form>
```
- **降级/兼容**：【实验性·默认不用】但声明式属性本身可放心写——不支持的浏览器会忽略 `tool*` 属性，表单照常工作，无需特性检测。
- **坑点**：字段间有联动（选项/可见性依赖其他输入）、自定义控件（canvas、富文本）、多步向导不适合声明式，改用命令式；Angular Signal Forms **不要**加 `toolname`/`tooldescription`，改为在应用 providers 加 `provideExperimentalWebMcpForms()`，并在 `form()` 传 `experimentalWebMcpTool: { name, description }`，否则同一表单被注册两次。

---

### 命令式 JS 工具（`registerTool` / `inputSchema` / `outputSchema`）
- **场景信号**：“SPA 里按路由动态开放工具”“给 agent 暴露一个函数”“工具要返回结构化结果”“工具要能被取消”“跨 iframe 共享工具”“给 WebMCP 写测试”。
- **现代做法**：
  - **角色**：页面只做生产者，调用 `registerTool()` 即可；浏览器内置助手、扩展、DevTools 会自行发现并调用。`getTools()`/`executeTool()` 仅用于页内 agent（嵌入式聊天组件、iframe）和自动化测试。
  - **注册与注销**：`registerTool(def, { signal, exposedTo })`；没有 `unregisterTool()`，组件卸载时 `controller.abort()` 即注销。注销**不会**取消已在运行的执行。
  - **定义**：`{ name, description, inputSchema(JSON Schema), execute(input, { signal }), annotations }`。浏览器**不会**按 `inputSchema` 校验入参，也不会补 `default`，必须在 `execute` 里自行校验并填默认值，非法就返回错误对象。
  - **错误处理**：`execute` 抛出的异常消息不会转给 agent（只收到通用失败）。可恢复错误以返回值给出，如 `{ error: '…', availableItems: [...] }`；只有在 `signal.aborted` 时才重新抛出。
  - **取消**：凡网络请求/长任务必须遵守 `signal`：`fetch(url, { signal })` 直传；`setTimeout`/轮询等不接受 signal 的，用 `signal.throwIfAborted()` 或监听 `abort` 并自行清理定时器；取消时回滚本次执行设置的 UI 状态。纯同步工具可忽略 signal。
  - **`outputSchema`**（Chrome 159+）：描述返回值，供多字段读/搜索工具、返回更新后状态的写工具、返回供其他工具使用的 ID 的工具；单值、仅状态确认、导航类工具省略（每份 schema 耗提示词 token）。返回值须与之匹配；若可能返回 `{ error }`，要用 `anyOf` 把错误形态也列入，否则 agent 可能看不到错误。`description` 里不要罗列返回字段。
  - **标注 `annotations`**：`readOnlyHint`（只读）、`consequentialHint`（Chrome 154+，订票/转账/发消息/删除等高风险不可逆动作，提示 agent 先向用户确认）、`untrustedContentHint`（返回用户生成或第三方内容）、`debugging`（Chrome 156+，导出内部状态、切开关、造测试数据等开发者工具，默认 false）。
  - **跨 frame**：默认仅注册文档及同源 frame 可见。`exposedTo: ['https://…']` 授权其他源；消费方还须 `getTools({ fromOrigins: [...] })` 主动指定（双向同意），否则 `getTools()` 只查同源。
  - **页内消费**：`getTools()` 返回的 `inputSchema` 自 Chrome 155 起是对象副本；`executeTool(tool, 对象, { signal })` 自 155 起可直接传对象，更早版本需 `JSON.stringify` 回退（可捕获消息以 `Failed to parse input` 开头的错误后重试）；监听 `toolchange` 追踪动态增减。
  - **工厂模式**：用 `createXxxTool(依赖)` 返回工具定义以注入 store/服务。
  - **TypeScript**：不要手写声明，安装 `webmcp-types` 并在 `tsconfig.json` 的 `compilerOptions.types` 加入；`document.modelContext` 是可选的，先 `if (document.modelContext)`；`WebMCP.ModelContextTool` 为全局类型。
  - **框架集成**：规则同前；按条件提供工具用集成的 `enabled` 选项（React/Vue），不要把 hook/composable 调用包进条件；集成可能把结果包成 `{ content, isError }`，使用前确认其错误传递方式。
- **取代的老写法**：`navigator.modelContext`（Chromium 150 起弃用）、`unregisterTool()`、`provideContext()`、`clearContext()`——均已不再支持。
- **最小示例**：
```js
const ac = new AbortController();
await document.modelContext.registerTool({
  name: 'calculate_area',
  description: '计算矩形面积，用户给出长宽时使用。',
  inputSchema: { type:'object', properties:{ width:{type:'number'}, height:{type:'number'} }, required:['width','height'] },
  execute({ width, height }) { return width * height; },
  annotations: { readOnlyHint: true },
}, { signal: ac.signal });
// 卸载时 ac.abort()
```
- **降级/兼容**：【实验性·默认不用】仅 Chromium 早期预览，需 HTTPS（`exposedTo`/`fromOrigins` 中的源也必须是 HTTPS 或 localhost，否则 `registerTool()` 以 `SecurityError` 拒绝）。用 `if ('modelContext' in document) { … }` 包住全部注册逻辑。
- **坑点**：`description` 不要重复 schema 中的参数/枚举/上限；`outputSchema` 漏写错误分支会吞掉错误信息；只靠 `consequentialHint` 不构成强制拦截，旧浏览器根本不会提示，原有应用内确认必须保留；执行未取消会向已离开的 UI 写入陈旧数据。
