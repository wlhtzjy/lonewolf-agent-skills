# 表单与输入控件参考·自动填充（地址/支付/登录/注册）与短信验证码

覆盖：地址表单自动填充 · 支付表单自动填充 · 登录表单 · 注册表单 · 自动填充高亮样式 · 短信验证码

---

### 地址表单自动填充（`autocomplete="street-address"` / `address-line1`）
- **场景信号**：「做收货地址表单」「国际化地址」「用户不想重复输入地址」。
- **现代做法**：
  - 姓名用单个输入框 `autocomplete="name"`，除非业务确需拆分；校验姓名时用 Unicode 字母匹配（`\p{L}`），不得只允许拉丁字符。
  - 街道地址首选单个 `<textarea autocomplete="street-address">`，最能容纳各国格式；若数据模型必须分行，每行一个 input，分别用 `address-line1`、`address-line2`（必要时 `address-line3`），且只让第一行必填。
  - 邮箱 `type="email"`，电话 `type="tel"`；每个控件都配合适的 `autocomplete`；必填用 `required`。
  - 提交按钮文案体现下一步（"前往支付"，不是"继续/保存"）。
  - 邮编设为可选；同时收集收货与账单地址时提供"与收货地址相同"复选框，并在 `<fieldset>` 内用 `shipping`/`billing` 前缀区分 token。
- **取代的老写法**：强制「名/姓」两个框；把街道拆成无 token 的多个框；仅允许 `[A-Za-z]` 的姓名正则。
- **最小示例**：
```html
<textarea id="address" name="address" autocomplete="street-address" required></textarea>
```
- **降级/兼容**：【广泛可用】。不支持自动填充时用户手输，原生约束照常工作。
- **坑点**：token 写法是 `address-line1`（数字前无连字符）；不要对"常规地址"做假设。

---

### 支付表单自动填充（`cc-number` / `cc-exp` / `cc-csc`）
- **场景信号**：「做结账/银行卡表单」「卡号输入怎么处理」「安全码要不要遮蔽」。
- **现代做法**：
  - 卡号：`type="text"` + `inputmode="numeric"` + `autocomplete="cc-number"`，单个输入框，`maxlength="19"`，`pattern="[\d ]{13,19}"`（允许空格，提交前服务端去空格）；卡号长度范围从 14（甚至更少）到 20+，正则别写死。
  - 持卡人：`cc-name`，`pattern="[\p{L} \-\.]+"`；有效期：`cc-exp`，格式 MM/YY，`maxlength="5"`；安全码：`cc-csc`，`type="text"` + `inputmode="numeric"`，`pattern="[0-9]{3,4}"`。
  - 格式提示放在输入框**上方**可见元素中，用 `aria-describedby` 关联；`placeholder` 只能当额外提示，不可代替标签或常驻提示。
  - 账单地址默认等同收货地址，用链接或 `<details>` 收起编辑；同名字段用 `shipping address-line1` / `billing address-line1` 区分。
  - 结账各步用页面标题与描述性按钮体现进度；`enterkeyhint` 引导键盘 Enter 键。
- **取代的老写法**：`type="number"` 卡号；`type="password"` 安全码；卡号/电话拆成多段。
- **降级/兼容**：【广泛可用】（`inputmode`、`enterkeyhint`、`autocomplete` 均已 Baseline）。
- **坑点**：
  - 不遮蔽安全码：遮蔽后无法检查错位，被拒付才发现，而它本来就印在用户手上的卡上。
  - 格式提示放下方会被软键盘或自动填充弹层盖住。
  - `type="number"` 会加微调箭头并吃掉前导零。

---

### 登录表单（`current-password` / `username`）
- **场景信号**：「做登录页」「密码管理器不弹出/不能自动填」「手机键盘遮住登录按钮」。
- **现代做法**：
  - 独立 `<form>` + 明确的 `<button type="submit">`，文案用"登录"而不是"继续/提交"；不要用 `div` + 纯 JS 提交。
  - 邮箱字段：`type="email"` 配 `autocomplete="username"`（密码管理器认这个 token），`id`/`name` 可用 `email`；密码字段：`type="password"` + `autocomplete="current-password"`；两者都 `required`。
  - 标识类输入加 `spellcheck="false"`；`autocorrect`/`autocapitalize` 对 `type="email"` 本就关闭，非邮箱用户名需显式关闭。
  - 浏览器要存储/回填凭据，需要字段有**稳定**的 `name`/`id`（不能每次加载或发布随机生成），且处于带提交按钮的 `<form>` 中。
  - 提供"显示密码"开关和"忘记密码"链接；允许粘贴；不要让用户输两遍邮箱或密码。
  - 移动端：页面顶部只放邮箱（或电话）、密码和登录按钮，其他内容放下面，避免键盘遮挡。
- **取代的老写法**：禁止粘贴密码；二次确认输入；随机化字段名/id；`div` 模拟表单。
- **最小示例**：
```html
<input type="email" id="email" name="email" autocomplete="username" required>
<input type="password" id="password" name="password" autocomplete="current-password" required>
```
- **降级/兼容**：【广泛可用】；`autocorrect` 属性【新近可用】，不支持时无副作用。不支持自动填充则手动输入，原生约束仍有效。
- **坑点**：禁止粘贴并不能避免剪贴板风险，反而促使用户使用易记（更弱）的密码。

---

### 注册表单（`new-password` / 第三方登录）
- **场景信号**：「做注册页」「浏览器建议强密码」「要不要用户名」。
- **现代做法**：
  - 与登录页同样的基础（独立 `<form>`、`username` 邮箱字段、`spellcheck="false"`、稳定 `name`/`id`、`required`），但密码用 `autocomplete="new-password"`，让管理器生成强密码而非回填旧密码。
  - 按钮文案"创建账号"/"注册"；密码强度用 `pattern` 约束并给出清晰报错；提供"显示密码"开关；允许粘贴；不让用户重复输入邮箱/密码。
  - 同时提供第三方（联合）登录：免存密码，还可拿到已验证的邮箱等资料。
  - 不要强制用户名；确需时规则别苛刻、允许修改，后端用生成的唯一 ID 作账号标识而非个人数据，并设 `autocomplete="username"`。
  - 移动端布局同登录页：关键字段和按钮置顶，避免键盘遮挡。
- **取代的老写法**：确认密码二次输入框；强制用户名；禁止粘贴。
- **最小示例**：
```html
<input type="password" id="new-password" name="new-password" autocomplete="new-password" required>
```
- **降级/兼容**：同登录表单。
- **坑点**：注册页用错成 `current-password` 会让管理器把旧密码填进去。

---

### 自动填充高亮样式（`:autofill`）
- **场景信号**：「自动填充后输入框变黄/变蓝，想改成品牌色」。
- **现代做法**：
  - 用 `:autofill` 覆盖 `input`/`select`/`textarea`；用户一旦编辑（哪怕值相同）就不再匹配；复选/单选/文件/按钮、表单关联自定义元素和 `contenteditable` 永不匹配；自定义元素 shadow DOM 内的原生控件可匹配，需在内部或通过 `::part(name):autofill` 设样式。
  - 至少加一个**非颜色**指示（如加粗的内嵌环 `box-shadow: inset 0 0 0 2px`）；不要移除焦点轮廓；若用 `outline` 做高亮，`:autofill:focus-visible` 的轮廓要在粗细/样式/偏移上与之不同；不改 `border-width`/`padding`，否则状态切换会抖动布局。
  - 尽量保留浏览器默认背景与文字色（用户已把它学成"已自动填充"的信号）。非要改：浏览器的 UA 样式对背景、`background-image`、`color` 加了 `!important`，用巨大的内嵌 `box-shadow`（`inset 0 0 0 100vmax <不透明色>`）覆盖底色，文字色用 `-webkit-text-fill-color`，同时显式设 `caret-color`。
- **取代的老写法**：`:-webkit-autofill` 配 `transition: background-color 5000s` 的黑魔法；`outline: none`。
- **最小示例**：
```css
input:autofill {
  box-shadow: inset 0 0 0 2px var(--ring), inset 0 0 0 100vmax var(--bg);
  -webkit-text-fill-color: var(--fg);
  caret-color: var(--fg);
}
```
- **降级/兼容**：【新近可用】——Firefox 仅对已自动填充的用户名/密码字段匹配，其余字段保持默认色，无解。需覆盖旧 Chrome(<110)/Safari(<15) 时写 `input:is(:autofill, :-webkit-autofill)`，不要单独逗号并列（未知伪类会让整条规则作废）。不要加 JS 兜底。
- **坑点**：
  - 该 `box-shadow` 会顶掉字段上原有的其他阴影（如用阴影做的焦点环），需在同一声明里重复写。
  - 填充色必须不透明，因为它盖在浏览器底色而非页面背景上。
  - UA 文字色 `FieldText` 浅色为黑、深色为白，填充色要保证与之可读（可用 `light-dark()`）。
  - `-webkit-text-fill-color` 只改绘制，`color`/`currentColor` 仍是 UA 值。

---

### 短信验证码（`autocomplete="one-time-code"` + `OTPCredential`）
- **场景信号**：「做短信验证码输入」「自动读取验证码」「6 格验证码框」「支付 3DS 嵌入 iframe 验证」。
- **现代做法**：
  - 单个 `<input type="text" inputmode="numeric" autocomplete="one-time-code" pattern="\d{6}" maxlength="6">`，放进 `method="POST"` 的 `<form>` 并配显式 `<button type="submit">`；提示放在输入框上方，用 `aria-describedby` 关联。
  - 想要分格外观：仍用一个 input，配 `letter-spacing` 和等宽字体；字号≥1rem（16px）以防移动端自动缩放，高度≥48px。
  - 后端短信格式：先是人能读的一句话含验证码，**最后一行**以 `@域名 #验证码` 结尾（`@` 必须是末行第一个字符；仅主机名，无协议/端口/路径；两个令牌间恰好一个空格；之后不能再有任何行或签名）。
  - WebOTP：用 `'OTPCredential' in window` 检测；`navigator.credentials.get({ otp: { transport: ['sms'] }, signal })`；该步骤出现时启动监听，点击"重新发送"时先中止旧请求再新建 `AbortController`；表单提交、组件/对话框/路由卸载时也要 `abort()`。取到 `otp.code` 后赋值给 input 并调用 `form.requestSubmit()`。
  - 跨域 iframe（如商户页内嵌银行验证）需三件套：短信末行写 `@顶层域 #码 @iframe域`；父页响应头 `Permissions-Policy: otp-credentials=(self "https://iframe域")`；`<iframe allow="otp-credentials" title="…">`。
- **取代的老写法**：六个 `maxlength="1"` 自动跳格的输入框；`type="number"`；`type="tel"`；`form.submit()`。
- **最小示例**：
```js
const ac = new AbortController();
const o = await navigator.credentials.get({ otp: { transport: ['sms'] }, signal: ac.signal });
input.value = o.code; form.requestSubmit();
```
- **降级/兼容**：WebOTP【新近可用】（Firefox 不支持），能力检测后静默跳过，不要引入第三方 polyfill（读短信需要系统级集成）。降级链：WebOTP → 支持 `one-time-code` 的系统键盘建议条（按 `@域名 #码` 校验域名）→ 手动输入数字键盘。`Permissions-Policy` 委托仅 Chromium 系支持，不支持时 iframe 内降级为键盘建议+手输，不会抛错。
- **坑点**：
  - 必须安全上下文（HTTPS 或 localhost）。
  - 用 `form.submit()` 会绕过 `submit` 监听和原生校验，务必用 `requestSubmit()`。
  - 多格输入会破坏自动填充、粘贴和读屏导航。
  - 短信验证只证明持有手机号，存在换卡/号码回收/拦截风险；首要的防钓鱼认证应优先用通行密钥。
