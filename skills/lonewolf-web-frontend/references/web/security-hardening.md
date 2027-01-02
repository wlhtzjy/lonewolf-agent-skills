# Web 安全与身份认证参考·综合加固、Trusted Types、Origin 校验与邮箱验证

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：综合安全加固 · Trusted Types · Origin 比较与校验 · 邮箱所有权验证

---

### 综合安全加固（CSP、Cookie、隔离、头策略的分阶段落地）
- **场景信号**："给网站做安全加固/审计""加 CSP""防 XSS/点击劫持/CSWSH""要不要上 COOP/COEP"。
- **现代做法**（分三阶段）：
  - **阶段一·零风险修复**：
    - HTTPS + `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`；上线先从 `max-age=300` 起逐步加大，配错长期 HSTS 会让站点在已缓存的浏览器上长期不可达。
    - 避开危险 sink：用 `textContent`；不可信 HTML 用 `setHTML()`；不要 `innerHTML`/`setHTMLUnsafe`/`document.write`/`eval`/字符串 `setTimeout`/动态 `script.src`；用 `createElement` 而非拼 HTML 字符串。
    - Cookie：单域会话 `__Host-` 前缀（`Secure; Path=/`，无 `Domain`）；不适合则 `__Secure-`；会话类加 `HttpOnly`，显式 `SameSite=Lax`；被第三方嵌入用 `SameSite=None; Secure; Partitioned`，不依赖未分区的 `None`。
    - 点击劫持：不被嵌入用 `frame-ancestors 'none'` + `X-Frame-Options: DENY`；仅同源嵌入用 `'self'` + `SAMEORIGIN`；指定跨域嵌入只用 `frame-ancestors 'self' https://partner`，**不要发** `X-Frame-Options`（`ALLOW-FROM` 已废弃，`DENY`/`SAMEORIGIN` 会误拦）。
    - `postMessage`：接收端对 `event.origin` 做严格相等白名单（不用 `*`/子串），发送敏感数据时指定目标源，校验载荷字段后再入 DOM sink，无需手动 JSON 序列化。
    - WebSocket：浏览器不对握手做 CORS 且会带上符合条件的 Cookie，必须在握手处理里服务端校验 `Origin`（缺失/不符回 `403`）；公网用加密的 `wss:` 协议；不依赖 `Sec-Fetch-*`（并非所有浏览器在升级请求发送，`same-site` 还放行不可信子域）；令牌不放 URL 查询或 `Sec-WebSocket-Protocol`，改用加固的会话 Cookie（注意 `__Host-` 不会发到独立 WS 子域）或连接后首条消息认证并设超时；`ws` 库用 `noServer` 并自处理 `upgrade`，给 `socket` 加 `error` 监听防崩溃。
  - **阶段二·先观测**：盘点现有安全头、内联脚本/样式、第三方脚本源、弹窗依赖流程（OAuth/支付/SSO，约束 COOP）、跨域嵌入关系、所需浏览器特性、是否有静默更新的第三方脚本、跨站入口（Webhook/SSO 回调，约束 Fetch 厂商data）。先发 Report-Only 版本（`Content-Security-Policy-Report-Only`、`Cross-Origin-Opener-Policy-Report-Only`、`Cross-Origin-Embedder-Policy-Report-Only`、`Document-Policy-Report-Only`），配 `Reporting-Endpoints`（建议含名为 `default` 的端点），跑数天到数周真实流量。`script-src` 加 `'report-sample'` 以带回前 40 字符。过滤旧浏览器、扩展注入、爬虫、杀毒软件造成的噪声与低频报告；报告和日志里不得带 PII、令牌、会话 ID、含密钥的查询串。DevTools 的 Issues 面板可自动列出拦截项。`'strict-dynamic'`、`https:`、`'unsafe-inline'` 并列是向下兼容阶梯：新浏览器只认 `strict-dynamic`，旧的逐级回落。
  - **阶段三·强制执行**：
    - CSP：`script-src 'nonce-…' 'strict-dynamic' 'report-sample'`（静态 HTML 用 `sha256-` 哈希）、`object-src 'none'`、`base-uri 'none'`、`frame-ancestors`、`require-trusted-types-for 'script'`、`report-to`，可选 `form-action 'self'`。nonce 每请求用 `crypto.getRandomValues` 生成 ≥16 字节并注入模板。
    - 第三方脚本用 nonce + `strict-dynamic`，**不要**把域名加进白名单（开放重定向、JSONP 可绕过）；内联脚本多就先上 nonce/哈希。
    - 不要用正则对已渲染 HTML 批量给 `<script>` 盖 nonce——会把注入的恶意脚本一并授权。
    - COOP：默认 `same-origin-allow-popups`，确认无跨域 `window.opener` 依赖前不要直接 `same-origin`。
    - CORP：内部响应 `same-origin`，同 eTLD+1 跨子域 `same-site`，仅公共/可嵌入资源 `cross-origin`。
    - 跨源隔离（仅在需要 `SharedArrayBuffer` 时）：COOP `same-origin` + COEP `require-corp`（或 `credentialless`），此时所有跨域子资源须有 CORP 或 CORS 才能加载，跨域 iframe 也要发 CORP 并执行 COEP；仅 Chromium 的 `Document-Isolation-Policy: isolate-and-credentialless`（或 `isolate-and-require-corp`）可在文档级隔离且不切断 `window.opener`、不要求嵌入方部署 COEP【新近可用/较新】。
    - Fetch 厂商data：在认证/鉴权**之前**拒绝可疑跨站请求；发 `Vary: Sec-Fetch-Dest, Sec-Fetch-Mode, Sec-Fetch-Site`；缺 `Sec-Fetch-Site` 的旧浏览器放行；放行 `same-origin`/`same-site`/`none` 以及非 `object`/`embed` 的跨站 `navigate GET`；若某子域托管 UGC 或旧应用，去掉 `same-site`；不覆盖 WebSocket 握手。
    - 伴随策略：`X-Content-Type-Options: nosniff`（并保证 Content-Type 正确）、`Referrer-Policy: strict-origin-when-cross-origin`、`Permissions-Policy: camera=(), geolocation=(), microphone=()`（委托给 iframe 时头与 `allow` 属性都要配，屏蔽前审计第三方挂件）、SRI（仅用于不可变版本资源）、CORS（动态回写具体来源而非 `*`；带凭据时不能 `*`；处理 `OPTIONS` 预检）、登出端点发 `Clear-Site-Data: "cookies", "storage", "cache"`（缺一项就留下对应残余）。
- **取代的老写法**：域名白名单型 CSP；`X-XSS-Protection`；Cookie 无前缀无 `SameSite`；仅靠 `Sec-Fetch-*` 保护 WebSocket。
- **最小示例**：
```http
Reporting-Endpoints: main="https://reports.example/main"
Content-Security-Policy: script-src 'nonce-R4nd0m' 'strict-dynamic' 'report-sample'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; require-trusted-types-for 'script'; report-to main
```
- **降级/兼容**：CSP/HSTS/Cookie 前缀等【广泛可用】；Trusted Types 见下节；`Document-Isolation-Policy` 仅 Chromium【新近可用/较新】，其他浏览器用 COOP+COEP；`Partitioned` Cookie 需特性按浏览器测试。
- **坑点**：每个阶段先观测再执行；HSTS 与 COEP 的错误配置最难回滚；`meta` 形式的 CSP 不如响应头安全。

---

### Trusted Types（`trustedTypes.createPolicy` + `require-trusted-types-for 'script'`）
- **场景信号**："防 DOM XSS""启用 Trusted Types""innerHTML 报 TypeError 怎么迁移"。
- **现代做法**：
  - 流程：创建命名策略 → 用策略从字符串生成 `TrustedHTML/Script/ScriptURL` → 写入 sink → 用 CSP 强制。
  - 策略应委托给真正的净化器（如 DOMPurify，注意用 `RETURN_TRUSTED_TYPE:false` 返回字符串，由 `createPolicy` 包装）；只需纯文本就直接 `textContent`，它不是 TT sink。
  - 迁移期注册 `default` 策略，仅用于 `console.warn` 定位仍写字符串的 sink。
  - 主要 sink：HTML（`innerHTML`、`outerHTML`、`document.write`、`setHTMLUnsafe`、`parseHTMLUnsafe`）、Script（`<script>` 文本、`eval`）、ScriptURL（`<script src>`、`Worker`、`SharedWorker`）。`setHTML()`/`parseHTML()` 无需策略。
  - 渐进上线：先 `Content-Security-Policy-Report-Only: require-trusted-types-for 'script'`，违规归零再强制；可再加 `trusted-types sanitize-html escape-html dompurify`（若委托 DOMPurify 要放行其内部的 `dompurify` 策略，用了 `default` 也要列出），未列名的策略创建会抛错。
  - 上线前审计框架与第三方库是否产出 TT 值，否则会被打断。
- **取代的老写法**：直接把字符串赋给 `innerHTML`；直通策略 `createHTML: s => s`（等于废掉保护）。
- **最小示例**：
```js
const policy = trustedTypes.createPolicy('sanitize-html', {
  createHTML: (s) => DOMPurify.sanitize(s, { RETURN_TRUSTED_TYPE: false }) });
el.innerHTML = policy.createHTML(userInput);
```
- **降级/兼容**：【新近可用】（Chromium 83+、Safari 26+、Firefox 148+）。老浏览器用"tinyfill"：`window.trustedTypes ??= { createPolicy: (n, rules) => rules }`，净化逻辑照常执行，只是没有 sink 层强制。
- **坑点**：字符级转义策略只是把标记变纯文本，**不是**上下文感知净化——不能把它的输出插进未加引号的属性或 `href`（`javascript:` 不会被实体转义中和）；`<meta>` 形式的 CSP 必须放在 `<head>` 第一个子元素，否则之前的标签不受约束。

---

### Origin 比较与校验（`Origin.from()` / `isSameOrigin()` / `isSameSite()` / `opaque`）
- **场景信号**："校验 postMessage 的来源""验证 returnTo 重定向是否同站""判断链接是内部还是外部""沙箱 iframe 的 origin 是 null"。
- **现代做法**：
  - 精确特权边界（处理 `postMessage` 指令、决定是否带凭据）：两端都转成 `Origin` 后用 `isSameOrigin()`；子域不同即不同源。
  - 跨子域跳转/链接分类：`isSameSite()`（带协议的同站比较，`http`/`https` 不同则不同站；使用公共后缀表，`a.github.io` 与 `b.github.io`、`a.co.uk` 与 `b.co.uk` 为 false）。
  - `isSameOrigin(other)`/`isSameSite(other)` 的参数必须是 `Origin`，传字符串抛 `TypeError`。
  - `Origin.from()` 可接受：URL 字符串、`Origin`、`URL`、`<a>`/`<area>`、同源 `Window`/`WorkerGlobalScope`（`Origin.from(self)`）、浏览器派发的 `MessageEvent`。`Location`、`Document`、`Request`、`Response` 会抛错，改传 `self` 或 `.url`。无效串与序列化的 `"null"` 也抛 `TypeError`。
  - 不透明源（沙箱 iframe、`data:`、`new Origin()`）：`origin.opaque === true`；用 `Origin.from(event)` 取真实不透明源，同一 iframe 的多次消息互为 same-origin，不同 iframe 不等；初始化时可用 `new Origin()` 作"全拒绝"哨兵，收到预期 iframe 的 `init` 消息时一次性钉住其源。重定向目标拒绝 `data:` 用 `opaque`。
  - 对不可信输入包 `try/catch`，异常即返回 `false`；合成的 `new MessageEvent('message',{origin})`（单元测试）会让 `Origin.from(event)` 抛错，可回落 `Origin.from(event.origin)`。
- **取代的老写法**：`startsWith`/`includes`/`endsWith`、按 `.` 切分主机名；直接比较两个运行时 `origin` 字符串（两个不相干的 `"null"` 会相等）。
- **最小示例**：
```js
const TRUSTED = Origin.from('https://app.example.com');
addEventListener('message', (e) => {
  try { if (!Origin.from(e).isSameOrigin(TRUSTED)) return; } catch { return; }
  // 处理可信消息
});
```
- **降级/兼容**：【新近可用/较新·Firefox 不支持】，用 `'Origin' in globalThis` 检测。回落：`new URL()` 解析后先拒绝 `origin === 'null'` 再比较 `origin` 字符串；同站比较只能对**你自己控制的已知注册域**做协议+主机名（精确或点前缀）匹配，否则用维护中的公共后缀表库；沙箱 iframe 无法区分源，改验 `event.source === 预期窗口`，或用传给 iframe 的 `MessageChannel` 端口通信。
- **坑点**：URL 带路径、端口或查询时字符串相等会失败，必须先解析规范化。

---

### 邮箱所有权验证（Email Verification：`autocomplete="email-verification-token"`）
- **场景信号**："注册/结账/找回时免发验证码确认邮箱""减少 OTP/魔法链接摩擦"。
- **现代做法**：
  - 页面：通过 `Origin-Trial` 响应头或 `<meta http-equiv="origin-trial">` 提供试用令牌；表单内放 `autocomplete="email"` 邮箱框，以及同一 `<form>` 中的隐藏输入 `autocomplete="email-verification-token"`，其 `nonce` 属性为服务端**每次渲染**新生成的随机值（≥128 位，如 `randomBytes(32).toString('base64url')`）。
  - nonce 存**服务端会话**（由 `HttpOnly; Secure; SameSite=Lax` 会话 Cookie 索引），不要直接放客户端 Cookie；页面发 `Cache-Control: no-store` 避免前进后退复用已消耗的 nonce。
  - 提交后把 `token` 当不可信输入：收到即原子地读取并删除 nonce（防重放）。令牌为空或验证失败，**立即回落**到常规 OTP/魔法链接，绝不阻断注册或登录。
  - 所有验证只在服务端做，用成熟库（Node 的 `@sd-jwt/core`、`jose` 等），不手写 JWT/SD-JWT/`sd_hash` 解析。
  - 验证链：① 解码 SD-JWT 呈现（`EVT + KB-JWT`），要求有 `kbJwt`、`iss`、`email_verified === true`，且 `email` 与表单邮箱**不区分大小写**相等；② 在访问 `iss` 之前，先查 `_email-verification.<域名>` 的 DNS TXT，确认 `iss=<主机>` 与 `https://<主机>`（无端口/路径/结尾斜杠）逐字节一致，再取 `${iss}/.well-known/email-verification`（须 HTTPS），核对 `metadata.issuer === iss` 且 `jwks_uri` 为 HTTPS；③ 用算法白名单 `['Ed25519','EdDSA','ES256']` 验 EVT 签名（`maxTokenAge:'5m'`、`clockTolerance:'1m'`），再用 `cnf.jwk` 里的临时公钥验 `KB-JWT`（`typ:'kb+jwt'`，`cnf.jwk.alg` 与 KB 头 `alg` 须在白名单内且一致，`Ed25519` 与 `EdDSA` 视作等价），并给 `sdJwt.verify()` 传 `keyBindingNonce`、`expectedKeyBindingAudience`（你的源）、`keyBindingMaxAgeSeconds:300`——不传 `keyBindingNonce` 则绑定校验不会执行。
  - 部分大型提供方的 EVT 头省略 `kid`：JWKS 有多把钥匙时 `jose` 抛 `ERR_JWKS_MULTIPLE_MATCHING_KEYS`，遍历（`for await (const key of err)`）逐把试验。
- **取代的老写法**：对每个邮箱都发送一次性验证码/魔法链接；在前端 JS 里"验证"令牌。
- **降级/兼容**：【实验性·默认不用】（需 Origin Trial，且依赖浏览器与邮箱域双方参与）。不支持的浏览器忽略该隐藏输入，提交空 `token`；域名未发布 DNS 记录或用户未登录邮箱提供方同样为空——统一走常规邮件验证。
- **坑点**：该验证只证明用户控制该邮箱账号，**不代表**收件箱可投递，欢迎邮件与退信处理照旧；`nonce` 过期、已消耗或任一校验步骤失败都应静默降级而非报错中断。
