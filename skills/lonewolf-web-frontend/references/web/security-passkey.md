# Web 安全与身份认证参考·Passkey 全流程

覆盖：Passkey 总览 · Passkey 注册 · Passkey 条件创建 · Passkey 登录 · 页内快速登录 · Passkey 重新验证 · Passkey 管理与 Signal 同步

---

### Passkey 总览（WebAuthn 前提与分流）
- **场景信号**："加 passkey/无密码登录""WebAuthn 怎么接"。
- **现代做法**：
  - 前提：安全上下文（生产 https，开发 `http://localhost`）。
  - RP ID 必须等于或为当前域的可注册后缀（`example.com` 可用于 `login.example.com`），或通过 `/.well-known/webauthn` 的 Related Origin Requests 授权，否则 `SecurityError`。
  - 客户端任何用到 `rpId` 的地方（含 Signal 调用）一律读服务器下发的选项（`publicKey.rp.id` / `publicKey.rpId`）或接口返回值，**不要**用 `window.location.hostname`。
  - AAGUID 只能用于 UX 展示（提供方名称/图标），不可用于安全或准入决策——平台 passkey 没有可信证明，可被伪造。
  - 服务端用成熟 FIDO2 库做选项生成与验签，不手写密码学；客户端直接调原生 WebAuthn API，不用库的 `startRegistration`/`startAuthentication` 封装。
  - 场景分流：注册 / 登录后静默创建 / 登录（autofill+按钮）/ 页内快速登录 / 管理 / 敏感操作重新验证，各见下列小节。
- **取代的老写法**：自写挑战与签名校验；客户端猜 `rpId`。
- **降级/兼容**：【广泛可用】核心 WebAuthn；`getClientCapabilities`、`parse*FromJSON`、`toJSON` 见后续小节的 polyfill 方案。
- **坑点**：RP ID 配成父域时，客户端 hostname 与之不一致，是 Signal 调用静默失败或 `SecurityError` 的常见根因。

---

### Passkey 注册（`navigator.credentials.create` + `parseCreationOptionsFromJSON`）
- **场景信号**："让用户创建 passkey""登录后提示升级为 passkey""设置页添加安全密钥"。
- **现代做法**：
  - 库表至少存：Base64URL 凭据 `id`、用户 ID、`credentialPublicKey`、设备类型（单设备/多设备）、是否已备份、`aaguid`、名称/图标、`transports`、`registeredAt`、`lastUsedAt`、`counter`。
  - 选项端点：`rp.id` 用常量；挑战高熵随机并存会话；`excludeCredentials` 填该用户已有凭据（含 `transports`）以防重复；`residentKey:'required'` 且 `requireResidentKey:true`（可发现凭据）；`pubKeyCredParams` 含 -7 与 -257；`userVerification` 用 `preferred`（金融/医疗合规用 `required`）。
  - 附着方式：登录后推广流程设 `authenticatorAttachment:'platform'`（避开外接密钥提示）；设置页管理流程则**省略**该字段以允许安全密钥；用一个 `promotion` 标志复用同一端点。
  - 验证：核对会话挑战；确认 UP 标志为真；若选项为 `preferred`，验证库须 `requireUserVerification:false`，否则无屏锁设备会误报失败。
  - 客户端：页面加载时 `getClientCapabilities()`，`passkeyPlatformAuthenticator` 或 `conditionalGet` 缺失则禁用/隐藏"创建 passkey"按钮并回落到密码/MFA；用 `parseCreationOptionsFromJSON` 解码，创建后 `credential.toJSON()` 再提交。
  - 异常：`InvalidStateError`=已存在匹配 passkey；`NotAllowedError`=取消/超时；`AbortError`；`SecurityError`=非 https 或 RP ID 不符。
  - 服务端验证 `fetch` 单独 `try/catch`：`!response.ok` 或网络异常时调 `PublicKeyCredential.signalUnknownCredential({rpId: publicKey.rp.id, credentialId: encoded.id})` 清理孤儿凭据（先判断该方法存在）；用户主动取消**不要**发信号。
- **取代的老写法**：把 `ArrayBuffer` 手动 base64 编码；`create` 失败一律报错弹窗。
- **最小示例**：
```js
const publicKey = PublicKeyCredential.parseCreationOptionsFromJSON(optionsJSON);
const cred = await navigator.credentials.create({ publicKey });
await fetch('/register/verify', { method:'POST', body: JSON.stringify(cred.toJSON()) });
```
- **降级/兼容**：`parseCreationOptionsFromJSON`/`toJSON`【新近可用】，引入 `webauthn-polyfills` 补齐（自托管或固定版本 CDN，第三方 URL 加 SRI）。Signal API【实验性·默认不用 → 仅作渐进增强，Chromium 与 Safari 有，Firefox 无】，用 `if (PublicKeyCredential.signalUnknownCredential)` 门控，缺失时跳过即可。
- **坑点**：创建选项里漏掉 `rp.id` 会让客户端 `publicKey.rp.id` 为 undefined，后续 Signal 调用拿不到 `rpId`。

---

### Passkey 条件创建（登录后静默推广，`mediation:'conditional'`）
- **场景信号**："密码登录成功后自动给用户建 passkey""不打断用户的 passkey 升级"。
- **现代做法**：
  - 仅在"用到密码的完整登录成功之后"触发；魔法链接、短信 OTP、联合登录不触发；有多因素则全部通过后再触发；需已有有效会话。
  - 先 `abort()` 页面上挂起的 autofill 条件 get 请求。
  - 用 `getClientCapabilities()` 检查 `conditionalCreate`，不满足直接返回。
  - `create` 传 `mediation:'conditional'`；`excludeCredentials` 填现有凭据；选项须含 `rp.id`。
  - 静默吞掉 `InvalidStateError`、`NotAllowedError`、`AbortError`，不显示任何错误 UI。
  - 服务端**仅对**条件创建产生的凭据放宽用户在场要求（`requireUserPresence:false`），显式创建仍须严格。
  - 创建成功但服务端验证失败（或网络异常）时，用 `publicKey.rp.id` 调 `signalUnknownCredential` 清理。
- **取代的老写法**：登录后弹出整页"是否创建 passkey"模态框。
- **最小示例**：
```js
loginAbort.abort();
const cred = await navigator.credentials.create({ publicKey, mediation: 'conditional' })
  .catch(e => ['InvalidStateError','NotAllowedError','AbortError'].includes(e.name) ? null : Promise.reject(e));
```
- **降级/兼容**：`conditionalCreate` 能力【新近可用/较新】，以 `getClientCapabilities()` 为准（可用 `webauthn-polyfills` 补该函数）；不支持则不做任何推广或改走常规注册入口。Signal 同上需门控。
- **坑点**：放宽 UP 只能限定条件创建，否则等于削弱所有注册的在场校验。

---

### Passkey 登录（autofill 条件登录 + 按钮登录）
- **场景信号**："登录页支持 passkey 自动填充""用 passkey 登录按钮"。
- **现代做法**：
  - 服务端选项：`rpId` 常量；挑战存会话；`allowCredentials:[]`（可发现凭据）；`userVerification:'preferred'`，且**期望值存会话**，验证端从会话读取而非信任客户端；`preferred` 时验证库传 `requireUserVerification:false`；凭据 ID 找不到时返回 HTTP `404`。
  - HTML：用户名输入 `autocomplete="username webauthn"`，密码 `current-password`；每个输入要有可见 `<label for>`（`aria-describedby` 只是描述不是名称）；仅在专用登录页/登录对话框对用户名框加 `autofocus`（嵌入大页面或非登录页不加），并保证页面标题或对话框可访问名称简洁明确，且用 `aria-describedby` 给读屏提供说明。
  - 条件流程：`getClientCapabilities().conditionalGet` 为真才启动；`parseRequestOptionsFromJSON` 解码；`navigator.credentials.get({publicKey, mediation:'conditional', signal})`；`NotAllowedError`/`AbortError` 静默忽略。
  - 按钮流程：点击时先 `abort()` 挂起的条件请求并换新 `AbortController`；取消后重新启动条件 autofill。
  - 验证响应 `404` 且用户未登录时，`signalUnknownCredential({rpId: publicKey.rpId, credentialId: encoded.id})`，`credentialId` 必须是 Base64URL 字符串而非 `rawId` 的 ArrayBuffer。
- **取代的老写法**：先让用户输入用户名再查 `allowCredentials`；只有按钮没有 autofill。
- **最小示例**：
```js
const publicKey = PublicKeyCredential.parseRequestOptionsFromJSON(opts);
const cred = await navigator.credentials.get({ publicKey, mediation: 'conditional', signal: ac.signal });
const res = await fetch('/login/verify', { method:'POST', body: JSON.stringify(cred.toJSON()) });
```
- **降级/兼容**：`getClientCapabilities`、`parseRequestOptionsFromJSON`/`toJSON`【新近可用】→ `webauthn-polyfills`；Signal【实验性·默认不用，仅渐进增强】用存在性判断；`conditionalGet` 为假则只提供按钮登录或密码。
- **坑点**：`rpId` 必须取服务端选项而非 hostname；同时存在 autofill 请求与显式请求会冲突，务必先中止前者。

---

### 页内快速登录（`uiMode:'immediate'`）
- **场景信号**："点登录/结账/收藏/付费墙时不想跳转登录页""有本地 passkey 或已存密码就一键登录，没有就走常规登录"。
- **现代做法**：
  - 在用户点击回调里（需瞬时用户激活，调用不消耗激活）、即将离开当前页之前调用：`navigator.credentials.get({ password:true, publicKey, uiMode:'immediate' })`。成功就原地完成用户意图；抛 `NotAllowedError`（无本地凭据/用户关闭）就展示常规登录或带回跳地址跳转。
  - 必须先 `getClientCapabilities().immediateGet` 为真才调用；不支持时抛 `NotAllowedError` 走统一降级。
  - 约束：`allowCredentials` 必须为空（非空即拒绝，防探测）；**不要传 `signal`**（不允许程序化关闭），已有条件 get 请求要先 `abort()`；隐身窗口一律拒绝；不可在页面加载时调用。
  - 服务端：选项端点同登录（`rpId`、会话挑战、`preferred` 存会话、不带 allowCredentials）；提供两个验证端点——WebAuthn 断言（找不到凭据回 `404`）与密码（`cred.id` 用户名、`cred.password`）；客户端按 `cred.type` 分支。
  - 无障碍：展示内联降级表单时焦点移到首个控件并用 `role="status"` 礼貌播报；登录完成隐藏触发器后把焦点还给原控件，并播报已登录状态。
  - 不要用在：专用登录页（用户可能要扫码/安全密钥，immediate 会死胡同，应用条件 UI + 常规按钮）；敏感操作重新验证（需非空 `allowCredentials`）。
- **取代的老写法**：点击"登录"一律整页跳转；弹出无本地凭据时仍显示二维码的模态框。
- **最小示例**：
```js
if ((await PublicKeyCredential.getClientCapabilities())?.immediateGet) {
  const cred = await navigator.credentials.get({ password: true, publicKey, uiMode: 'immediate' });
  // cred.type === 'public-key' | 'password'
}
```
- **降级/兼容**：【实验性·默认不用】——仅在能力检测通过时启用；不能按浏览器名/版本推断。未识别 `uiMode` 的浏览器会忽略该键并弹出阻塞式模态+二维码，所以检测是强制的。`PasswordCredential` 仅 Chromium【新近可用/较新】，其余浏览器靠表单 `autocomplete` 的原生填充。
- **坑点**：忽略能力检测会在旧浏览器弹出意外的二维码对话框；`signal` 与非空 `allowCredentials` 都会直接触发拒绝。

---

### Passkey 重新验证（敏感操作前的 step-up）
- **场景信号**："改密码/转账/改收货地址前再验证一次身份"。
- **现代做法**：
  - 选项端点：`allowCredentials` 必须填该登录用户**全部**已注册凭据（`type`、`id`、`transports`）；留空会退化为可发现凭据，破坏会话安全。
  - 验证端点：必须确认返回的凭据 ID 对应存储记录的所属用户 === 当前登录用户，否则立刻拒绝（防止别人的有效 passkey 通过）。
  - 客户端按按钮触发：先 `abort()` 后台流程，`get({publicKey, signal})`；`404` 时用 `publicKey.rpId` 发 `signalUnknownCredential`。
- **取代的老写法**：复用登录端点（空 `allowCredentials`）做二次验证。
- **降级/兼容**：同登录小节（polyfill + Signal 门控）；不支持 passkey 时回落到密码/MFA。
- **坑点**：只校验签名有效而不核对凭据归属，会允许账户混用。

---

### Passkey 管理与 Signal 同步（`signalAllAcceptedCredentials` / `signalCurrentUserDetails`）
- **场景信号**："做 passkey 管理页：列表、重命名、删除""账号改名后同步密码管理器"。
- **现代做法**：
  - 服务端接口：列出（同时返回服务器 `rpId` 与用户 `passkeyUserId`）、改凭据昵称、删除、改用户 `name`/`displayName`（返回 `rpId` 与 `userId`）；写接口都要校验凭据归属，不属于当前用户返回 `404`。
  - 每行展示：提供方图标、名称（AAGUID 推导或用户自定义）、注册时间、最近使用时间、重命名、删除；空列表给出空状态文案。
  - 同步规则：页面加载时必须 `signalAllAcceptedCredentials`；删除成功后立即再同步；用户账号名/显示名修改后立即 `signalCurrentUserDetails`；**仅改 passkey 昵称不发信号**（只是服务端标签）。
  - 所有 Signal 的 `userId` 与凭据 ID 必须是合法无填充 Base64URL（字符 `[A-Za-z0-9_-]`，不含 `=`，长度 `%4 !== 1`）；调用前校验，不合法就跳过。mock/种子数据也要用真 Base64URL（如 `Buffer.from('cred-1').toString('base64url')`），`'passkey-1'` 这类占位会在页面加载时抛 `TypeError`。
  - Signal 调用包 `try/catch` 并用 `console.warn`（不要 `console.error`，避免 Lighthouse `errors-in-console` 失败）；调用前判断方法存在。
  - "创建 passkey"按钮先用 `getClientCapabilities().passkeyPlatformAuthenticator` 检测，不支持则隐藏并引导其他 MFA；省略 `authenticatorAttachment` 以支持安全密钥。
  - AAGUID 展示：注册后用 AAGUID 查社区维护的映射表得到名称与图标；全零 AAGUID（`00000000-0000-0000-0000-000000000000`）跳过查表，名称用设备名或"未知 passkey 提供方"，图标留空。仅用于展示。
- **取代的老写法**：客户端用 hostname 当 `rpId`；管理操作只改服务端不通知密码管理器。
- **降级/兼容**：Signal【实验性·默认不用，仅渐进增强；Chromium 与 Safari 有，Firefox 无，且无 polyfill】——不支持时服务端的列表/重命名/删除照常工作。`getClientCapabilities` 用 polyfill。
- **坑点**：`rpId` 来自 hostname 会导致同步指向错误 RP 或 `SecurityError`；非法 ID 格式会直接在加载时抛错。
