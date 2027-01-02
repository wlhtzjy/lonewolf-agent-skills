# Web 安全与身份认证参考·客户端加密、数字签名与本地网络访问

覆盖：客户端加密 · 数字签名 · 本地网络访问

---

### 客户端加密（`crypto.subtle` + `encapsulateKey` + AEAD）
- **场景信号**："在浏览器里端到端加密数据""给对方公钥加密一段内容""抗量子密钥协商""信封加密"。
- **现代做法**：
  - 接收方：用 `generateKey('MLKEM768-X25519', false, ['encapsulateKey','decapsulateKey'])` 生成密钥对，`extractable:false`，整个 `CryptoKeyPair` 可直接结构化克隆存入 IndexedDB，无需导出私钥。
  - 默认选混合算法 `MLKEM768-X25519`；合规要求纯 FIPS 203 用 `ML-KEM-768`；要 Category 5 用 `ML-KEM-1024`。`ML-KEM-512` 与 `X-Wing`、`X25519MLKEM768` 等别名都会抛 `NotSupportedError`。
  - 公钥尺寸（`raw-public`）：混合 1216 B / 768 为 1184 B / 1024 为 1568 B；密文胶囊分别 1120 / 1088 / 1568 B；私钥种子（`raw-seed`）混合 32 B，其余 64 B。
  - 发送方：`importKey('raw-public', bytes, alg, true, ['encapsulateKey'])` → `encapsulateKey(alg, pubKey, 'ChaCha20-Poly1305'|'AES-GCM', false, ['encrypt','decrypt'])`，得到 `{sharedKey, ciphertext}`；接收方 `decapsulateKey` 还原同一密钥。
  - 需要域分离或派生多子密钥时，`sharedKeyAlgorithm` 传 `'HKDF'`、用途 `['deriveKey']`，再 `deriveKey` 并在 `info` 中写协议标识。
  - 载荷加密：每条消息新生成 12 字节随机 `iv`，绝不复用 `(iv,key)`；用 `additionalData` 绑定记录 ID/版本等元数据，篡改则 `decrypt` 抛 `OperationError`。
  - 只有私钥想取公钥：`crypto.subtle.getPublicKey(privateKey, ['encapsulateKey'])`。
- **取代的老写法**：手写 RSA-OAEP 信封；`'raw'` 格式导入导出新算法；把私钥导出成明文存 localStorage。
- **最小示例**：
```js
const { sharedKey, ciphertext: capsule } = await crypto.subtle.encapsulateKey(
  'MLKEM768-X25519', recipientPub, 'ChaCha20-Poly1305', false, ['encrypt','decrypt']);
const iv = crypto.getRandomValues(new Uint8Array(12));
const ct = await crypto.subtle.encrypt({ name: 'ChaCha20-Poly1305', iv }, sharedKey, data);
// 发送 { capsule, iv, ct }
```
- **降级/兼容**：Web Crypto 本体【广泛可用】；ML-KEM、`ChaCha20-Poly1305`、`SubtleCrypto.supports()` 属【新近可用/较新】，务必特性检测。检测用静态方法 `SubtleCrypto.supports('encapsulateKey','MLKEM768-X25519','ChaCha20-Poly1305')`（`crypto.subtle.supports` 为 undefined）。不支持时降级：发送方生成临时 `X25519` 密钥对，导出其公钥作为"胶囊"，`deriveBits` 256 位后经 `HKDF`(SHA-256) 派生 `AES-GCM` 256 密钥；更老浏览器用 `ECDH P-256`。降级路径中公钥格式用 `'raw'`。可按公钥字节长度（1184/1216/1568）反推算法名。
- **坑点**：
  - 新算法与 `ChaCha20-Poly1305` 拒绝 `'raw'` 格式（`NotSupportedError`）；混合 KEM 只支持 `raw-public`/`raw-seed`/`jwk`，不支持 `spki`/`pkcs8`。
  - 导入 KEM 私钥用途只能是 `['decapsulateKey']`，同时给两个用途抛 `SyntaxError`；`raw`/`raw-private` 对 KEM 私钥无效。
  - `ChaCha20-Poly1305` 的 `generateKey` 不带 `length`；认证标签 16 字节附在密文尾部。
  - `supports('encrypt',…)` 探测必须带 `iv` 参数。

---

### 数字签名（`sign`/`verify` + ML-DSA）
- **场景信号**："在浏览器里签名/验签""校验发布产物或令牌的真实性""抗量子签名"。
- **现代做法**：
  - 默认 `ML-DSA-65`；带宽敏感且 128 位足够用 `ML-DSA-44`；Category 5 合规用 `ML-DSA-87`。旧名 `Dilithium` 抛 `NotSupportedError`。
  - 尺寸：公钥 1312/1952/2592 B，签名 2420/3309/4627 B；私钥种子统一 32 B。
  - `generateKey('ML-DSA-65', false, ['sign','verify'])`；公钥用 `exportKey('raw-public')` 分发，验证方 `importKey('raw-public', …, ['verify'])`。
  - 私钥存储用 `raw-seed`、`pkcs8`（54 B）或 `jwk`（`kty:'AKP'`）；导入私钥用途只能 `['sign']`。
  - ML-DSA 与 `Ed25519` 都不接受 `hash` 参数。
  - 需防跨场景重放时传 `{ name:'ML-DSA-65', context }`，`context` 0–255 字节，验签端必须一致；超 255 字节 `OperationError`。
- **取代的老写法**：`RSASSA-PKCS1-v1_5`/`ECDSA` 默认选型；`'raw'` 格式导入导出。
- **最小示例**：
```js
const params = { name: 'ML-DSA-65', context: new TextEncoder().encode('release-v1') };
const sig = await crypto.subtle.sign(params, priv, payload);
const ok  = await crypto.subtle.verify(params, pub, sig, payload);
```
- **降级/兼容**：ML-DSA【新近可用/较新】；`Ed25519` 签名【新近可用】。用 `SubtleCrypto.supports('sign','ML-DSA-65')` 检测，不支持回落 `Ed25519`（更老再用 `ECDSA P-256 + SHA-256`），降级路径公钥用 `'raw'`。经典算法不识别 `context` 字段（被静默忽略），需自行在载荷前加"1 字节长度 + context"的头做域分离，保证两套算法行为一致。
- **坑点**：`raw`/`raw-private` 对 ML-DSA 都抛错；导入私钥给 `['sign','verify']` 抛 `SyntaxError`；`context` 不一致只会得到 `false` 而不报错。

---

### 本地网络访问（`local-network` / `loopback-network` / `targetAddressSpace`）
- **场景信号**："网页连局域网打印机/路由器/IoT 设备""网页访问本机 127.0.0.1 上的伴侣程序""出现本地网络权限弹窗"。
- **现代做法**：
  - 仅当请求从更公开的地址空间进入更私有的空间（public → local → loopback）时才受限：`local-network` 覆盖 RFC1918、链路本地、`fc00::/7`、`.local`；`loopback-network` 覆盖 `127.0.0.0/8`、`::1`、`localhost`。
  - 页面必须是 `https://` 安全上下文，否则权限自动拒绝。
  - 先 `navigator.permissions.query({name:'local-network'|'loopback-network'})`：`granted` 直接连；`prompt` 展示用途说明并由按钮点击触发；`denied` 展示如何在站点设置里重新开启。监听 `change` 同步 UI。
  - 不要在页面加载时无条件发请求；不要在 Service Worker / Shared Worker 中发起首次触发权限的请求（无 Document，权限非 granted 即失败）。
  - 从 `https` 页访问 `http` 的本地端点，`fetch`/`Request` 加 `targetAddressSpace:'local'|'loopback'`：既在 DNS 解析前豁免混合内容，又在解析后校验 IP 是否确属该空间（不符直接 `TypeError`）。
  - `WebSocket`：构造函数第二参数只能是子协议，传选项对象抛 `SyntaxError`；明文 `ws:` 协议仅在主机为私有/回环 IP 字面量、`localhost`、`.local` 时被豁免，自定义域名要用加密的 `wss:` 协议。
  - `WebTransport`：必须 https，不接受 `targetAddressSpace`；`transport.ready` 在授权后才 resolve，本地自签证书用 `serverCertificateHashes`。
  - 跨域 iframe 默认被禁，需 `allow="local-network; loopback-network"`，并在**嵌入方顶层文档**响应头设 `Permissions-Policy: local-network=(self "https://…"), loopback-network=(…)`。
- **取代的老写法**：依赖 `Access-Control-Request-Private-Network` / `Access-Control-Allow-Private-Network` 预检（新代码不要再加，已有设备返回它无害）。
- **最小示例**：
```js
const r = await fetch('http://192.168.1.100:8080/api/status',
  { mode: 'cors', targetAddressSpace: 'local' });
```
- **降级/兼容**：【新近可用/较新·仅 Chromium 系，Firefox/Safari 不支持】。`permissions.query` 包 `try/catch`，名称不被识别（`TypeError`）时当作 `'prompt'`，由用户点击触发连接。所有 `fetch`/`WebSocket error`/`transport.ready` 都要处理失败并给出排查提示（设备开机、同网段、权限）。
- **坑点**：
  - 绝不要查询旧的合并名 `local-network-access`——旧版 Chrome 会使渲染进程崩溃，`try/catch` 也拦不住。
  - 本地开发页面本身在 `http://localhost`（已是 loopback）不会触发检查；测试可用 Chromium 的 `--ip-address-space-overrides=127.0.0.1:8080=public,[::1]:8080=public`，或在站点设置里切换 Ask/Allow/Block。
