# Web 安全与身份认证参考·出站白名单、HTML 净化与子资源保护

覆盖：出站连接白名单 · 净化不可信 HTML · 外部子资源保护

---

### 出站连接白名单（`Connection-Allowlist`）
- **场景信号**："限制页面只能连这些域名""防止数据外泄/预连接/WebRTC 泄露""比 CSP connect-src 更彻底的出站控制"。
- **现代做法**：
  - 头值是单个括号内列表（Structured Field Inner List）：`(response-origin "https://api.example.com" "https://*.cdn.example.com/*"); report-to=conn-reports`。`response-origin` 不加引号，表示自身源；其余为带引号的 URLPattern 字符串。
  - 覆盖面：`fetch`、XHR、子资源、`sendBeacon`、`<a ping>`、导航、`dns-prefetch`/`preconnect`、推测规则、`WebSocket`、`WebTransport`、WebRTC。
  - 仅 `document`/`iframe`/`worker`/`sharedworker`/`serviceworker` 的响应生效；按 `Sec-Fetch-Dest` 分流时加 `Vary: Sec-Fetch-Dest`。Dedicated/Shared Worker 脚本也要带头；Service Worker 的白名单须是其控制的所有文档白名单的**超集**。
  - 必配 `Reporting-Endpoints` 并在每条策略后加 `; report-to=<名称>`。可单发 `Connection-Allowlist-Report-Only` 试跑，或同时发强制基线与更严格的 Report-Only 候选。报告 `type` 为 `connection-allowlist`，body 含 `url`、`connection`、`allowlist`、`disposition`。
  - 默认拦截所有 `3xx` 重定向（含同源）与 WebRTC；确需时加 `; redirects=allow`、`; webrtc=allow`（初始请求仍须在白名单内）。
  - 客户端对被拦截请求（`TypeError`，`net::ERR_NETWORK_ACCESS_REVOKED`）用 `try/catch` 处理，WebSocket 处理 `error` 事件。
  - 动态拼接模式时：`ws:`/`wss:` 要改写为 `http:`/`https:`；去掉仅源 URL 的结尾 `/`（否则只匹配根路径），或显式用 `/*`。
  - 要保留的外部跳转目标（`<a href>`、`<form action>`、OAuth、支付）也要列入。
- **取代的老写法**：只靠分散的 CSP `connect-src`/`img-src`/`font-src`（管不到预连接、WebRTC 等非 Fetch 通道）。
- **最小示例**：
```http
Reporting-Endpoints: conn-reports="https://app.example.com/reports"
Connection-Allowlist: (response-origin "https://api.example.com" "https://*.cdn.example.com/*"); report-to=conn-reports
```
- **降级/兼容**：【新近可用/较新·仅 Chromium 系】，不能用 JS polyfill。叠加 CSP 作纵深防御：`default-src 'self'`，并显式写 `connect-src`（含 `wss:` 源）、`img-src`、`form-action 'self'`（`default-src` 不覆盖 `form-action`）、`worker-src 'self'`（不含 `blob:`）、`object-src 'none'`、`base-uri 'self'`；无法设响应头的静态托管用 `<meta http-equiv="Content-Security-Policy">`。
- **坑点**：
  - 格式错误（缺括号、用单引号、逗号分隔）会失败关闭，**拦截所有**出站；`Connection-Allowlist: ()` 表示有意断网（`data:`/`blob:`/`about:`/`filesystem:` 仍允许）。
  - 不要给 `response-origin` 或参数值加引号；URLPattern 里不能有正则分组 `(\d+)` 或无协议主机的相对路径。
  - `<iframe connectionAllowlist>` 属性与 `Allow-Connection-Allowlist-From` 嵌入强制头默认未启用，【实验性·默认不用】。

---

### 净化不可信 HTML（Sanitizer API：`setHTML()` / `Document.parseHTML()`）
- **场景信号**："显示用户提交的富文本/评论""去掉 script 和 onclick""innerHTML 有 XSS 风险"。
- **现代做法**：
  - 用 `el.setHTML(html)` 一步完成解析+净化+插入；默认配置移除所有 XSS 不安全的元素与属性（及不在内置白名单的如 `style`）。
  - 自定义规则：`new Sanitizer({elements, attributes, replaceWithChildrenElements})`，通过 `setHTML(html,{sanitizer})` 传入（也可传普通配置对象）。只能比默认更严，无法放宽；要放宽只能配合 `setHTMLUnsafe`/`parseHTMLUnsafe`（自担风险）。
  - 不在 `elements` 的元素连同内容被删除；想保留文字的包装元素（如 `div`）放进 `replaceWithChildrenElements`。
  - 需要先检视再插入：`Document.parseHTML(raw)`，把 `doc.body.childNodes` 用 `replaceChildren` 移入页面，**不要**序列化成字符串再 `innerHTML`（可能引入 mXSS）。
  - 若同一内容还会在别处渲染（其他客户端、服务端页面、邮件），服务端也要净化，且两端规则不冲突。
- **取代的老写法**：`innerHTML = userHtml`；自写正则过滤标签。
- **最小示例**：
```js
if ('setHTML' in Element.prototype) el.setHTML(html, { sanitizer: { elements:['p','b','i'], attributes:['class'] } });
else el.innerHTML = (await loadDOMPurify()).sanitize(html, { ALLOWED_TAGS:['p','b','i','#text'], ALLOWED_ATTR:['class'], ALLOW_ARIA_ATTR:false, ALLOW_DATA_ATTR:false, KEEP_CONTENT:false });
```
- **降级/兼容**：【新近可用/较新·Safari 不支持】。用 `'setHTML' in Element.prototype` 检测，缺失时按需动态 `import('dompurify')`（代码分割，避免所有浏览器都下载）。为对齐原生行为：DOMPurify 需关 `ALLOW_ARIA_ATTR`/`ALLOW_DATA_ATTR`、`KEEP_CONTENT:false`、白名单加 `#text`；DOMPurify 无 `replaceWithChildrenElements` 等价项，需要回落的配置里避免使用它。启用 Trusted Types 时回落路径需 `RETURN_TRUSTED_TYPE:true` 并在 `trusted-types` 指令放行 `dompurify` 策略名；`setHTML()` 本身无需策略。
- **坑点**：原生默认会删 `aria-*`/`data-*`，DOMPurify 默认保留，两者行为不一致需显式对齐。

---

### 外部子资源保护（SRI + CORS + Referrer Policy，含 CSS `url()` 修饰符）
- **场景信号**："从 CDN 引入脚本/样式/字体""给第三方资源加完整性校验""防止 Referer 泄露"。
- **现代做法**：
  - 摘要在构建/发布时由已知良好的本地字节生成（`openssl dgst -sha384 -binary | base64`），写死到 HTML/CSS；绝不在运行时抓取第三方响应来算自己的 `integrity`。格式 `sha384-<base64>`（默认），也可 `sha256-`/`sha512-`。
  - 只引用不可变、带版本或内容寻址的 URL（`ui@2.4.0/…`），不用 `latest`；会原地更新的第三方脚本不加 `integrity`，改用 CSP（nonce + `strict-dynamic`）或 iframe 沙箱约束。
  - 同一 URL 可能返回多种合法载荷时，同算法多个摘要用空格分隔，匹配任一即可。
  - 跨域资源须 CORS 可读（`Access-Control-Allow-Origin`）。
  - 文档级基线：`Referrer-Policy: strict-origin-when-cross-origin`（或 `<meta name="referrer">`）。
  - `<script>`/`<link rel=stylesheet|preload|modulepreload>` 上三者同设：`integrity`、`crossorigin="anonymous"`（跨域设了 `integrity` 却缺 `crossorigin` 会被当作 no-cors 不透明响应而拦截）、`referrerpolicy="no-referrer"`。`fetch()` 对应选项：`integrity`、`mode:'cors'`、`credentials:'omit'`、`referrerPolicy`，摘要不符 reject `TypeError`。
  - CSS `url("…" cross-origin(anonymous) referrer-policy(no-referrer) integrity("sha384-…"))`：URL 必须带引号；每种修饰符至多一次；多个摘要空格分隔放在同一个 `integrity("…")` 里；`cross-origin()`/`referrer-policy()` 取无引号关键字，`integrity()` 取带引号字符串；`format()`/`tech()` 留在 `url()` 外。`background-image`、`content`、`border-image-source`、`@import` 默认 no-cors，必须配 `cross-origin(anonymous)` 才能验证；`@font-face src`、`mask-image` 默认已是 cors；外部 SVG `filter` 默认 same-origin。
- **取代的老写法**：无校验的 CDN 链接；用 `@import` 加载需要强制 SRI 的样式。
- **最小示例**：
```html
<script src="https://cdn.example.com/ui@2.4.0/bundle.min.js"
  integrity="sha384-…" crossorigin="anonymous" referrerpolicy="no-referrer"></script>
```
- **降级/兼容**：HTML 的 SRI/`referrerpolicy`【广泛可用】。CSS `url()` 的 `cross-origin()`/`referrer-policy()`【新近可用/较新·Firefox 无】，`integrity()`【实验性·默认不用，仅 Chromium】。降级：需要处处强制 SRI 就用 `<link rel=stylesheet integrity>` 而非 `@import`；Referrer 靠文档级头兜底；用**分开的多条同名声明**逐级增强（先朴素 `url()`，再带 `cross-origin()+referrer-policy()`，最后带 `integrity()`），不识别修饰符的浏览器在解析期丢弃整条声明。可用 `CSS.supports('background-image', 'url("…" cross-origin(anonymous) …)')` 检测。
- **坑点**：绝不要把"带 `integrity()` 的 url"与"不带校验的同一 url"放进同一个 `@font-face src` 逗号列表——校验失败会自动回落到无校验的那个，等于绕过 SRI。
