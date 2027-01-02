# 表单与输入控件参考·表单通用规范、校验时机与 IME 提交

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：表单通用规范 · 校验时机矩阵 · 必填字段反馈 · 下拉必选的交互后校验 · 交互后校验 · 回车提交对 IME 安全

---

### 表单通用规范（`<form>` / `autocomplete` / `inputmode` / `enterkeyhint`）
- **场景信号**：「写个表单」「做搜索/筛选区」「审查表单可访问性」「多步骤向导」「移动端键盘遮挡输入框」。
- **现代做法**：
  - 控件必须包在 `<form>` 内，每个控件有 `name`；页面有多个表单时用 `aria-labelledby` 指向各自标题；搜索/筛选区外包 `<search>`；不得嵌套 `<form>`。
  - 变更数据用 `method="POST"`，幂等查询（搜索）才用 `GET`；敏感数据绝不走 `GET`。
  - 辅助按钮显式写 `type="button"`，否则默认是提交；主提交按钮不要写 `type="button"`；按钮文案用动作（"保存更改"、"支付 ¥100"，写明金额）。
  - 选择控件决策：1 个二元项→`checkbox`；2–5 个互斥项→`radio`（全部可见）；6+→`<select>`；10+ 或动态大集合→`<input list>` + `<datalist>`；多选→`checkbox`。
  - 标签：`<label for>` 对应 `id`；文本类控件标签在上方，复选/单选标签紧跟其后；标签与控件间距小于分组间距；格式要求（如"3-12 个字符"）放在标签或常驻提示中，用 `aria-describedby` 关联，不能只靠 `placeholder`。
  - 必填项既要有可见标识又要有 `required`；自定义校验失败设 `aria-invalid="true"`，修复后清除；动态错误用 `aria-live`；文档根 `<html>` 设 `lang`。
  - 输入提示：`autocomplete` 写准具体 token；PIN 用 `inputmode="numeric"`；Enter 键标签用 `enterkeyhint`（多页用 `previous`/`next`，最后一项 `done`，搜索 `search`）；标识类字段（用户名、邮箱、URL、验证码、搜索）加 `autocorrect="off"` + `autocapitalize="none"` + `spellcheck="false"`，自由文本保持默认。
  - 校验：优先原生约束（`required`/`minlength`/`maxlength`/`pattern`）+ `:user-invalid`；`setCustomValidity` 给出"怎么改"的文案，并在 `input` 时清空；提交失败时把焦点移到第一个无效字段或错误汇总。客户端校验只是体验，安全靠服务端。
  - 布局排版：单列；控件 `font: inherit; font-size: max(1rem, 1em)`（≥16px 避免 iOS 缩放）；点击目标 ≥48px，可用 padding 配负 margin 扩大热区而不挪位；用 `rem`、无单位 `line-height`、逻辑属性（`margin-inline-start`）。
  - 样式：输入框边框对比度≥白底上 `#767676`；保留 `:focus-visible` 轮廓；自绘复选框时隐藏原生 input 用 `clip-path: inset(50%)` + 1px 尺寸的 visually-hidden 配方，不能用 `display: none`。
  - JS：AJAX 提交 `preventDefault()` 并用 `role="status"`/`aria-live` 播报结果；动态展开用 `aria-expanded` + `aria-controls`；服务端必须有无 JS 兜底。
  - 密码：登录 `current-password`、注册 `new-password`；允许粘贴；显示密码开关用 `<button type="button" aria-pressed>`。
  - 安全：全站 HTTPS；变更类请求带反 CSRF 令牌；注入 DOM 前清洗；开放表单用无障碍验证码或蜜罐（`tabindex="-1"` + `aria-hidden="true"`）；不要写内联 `onclick`（CSP）。
  - 多步骤：用 `aria-current="step"` 或 `<progress>` 展示进度；前后切换不丢数据；动态换步时焦点移到新步标题（`tabindex="-1"`）或首个输入；非活动步骤用 `hidden`/`inert` 移出 Tab 序和无障碍树；键盘弹出时别遮住输入和按钮（`scroll-padding`）。
  - 分析：按设备/浏览器/纯键盘/模拟障碍测试；埋点只记离散事件，不把敏感个人数据写进事件标签。
- **取代的老写法**：`div`/`span`/`a` 充当控件；仅 `placeholder` 当标签；`type="number"` 输入卡号/邮编/验证码；CSS 重排视觉顺序偏离 Tab 序；`select`/`radio` 变更即自动提交；禁用提交按钮来拦截校验。
- **最小示例**：
```html
<input type="text" id="u" name="u" autocomplete="username"
       autocorrect="off" autocapitalize="none" spellcheck="false" enterkeyhint="done">
```
- **降级/兼容**：【广泛可用】上述属性均可直接用；`autocorrect` 在旧浏览器被忽略，无副作用。
- **坑点**：
  - 提交按钮应在校验通过并点击**之后**才禁用（防重复提交），而不是预先禁用。
  - 不得在每次按键时触发错误或 `aria-live` 播报。
  - `type="number"` 会丢前导零并带滚轮误改。
  - 不要把一个值（验证码、电话、卡号）拆成多个自动跳格的输入框。

---

### 校验时机矩阵（`input` / `blur` / `submit`）
- **场景信号**：「什么时候显示校验错误」「输入过程中就报红很烦」。
- **现代做法**：`input` 只负责**清除**已有错误；`blur`/`focusout` 在字段被编辑过后才校验并显示错误；`submit` 作为最终闸门，拦截并把键盘/读屏焦点移到第一个无效字段或汇总。
- **取代的老写法**：`keyup` 逐字符校验并立刻弹错。
- **降级/兼容**：【广泛可用】。
- **坑点**：原生 `:invalid` 会让空必填项加载即标红，应改用 `:user-invalid`（见下文）。

---

### 必填字段反馈（`:user-invalid` + `aria-invalid` 同步）
- **场景信号**：「页面一加载必填框就红了」「空必填项什么时候报错」「读屏读不到错误」。
- **现代做法**：
  - 字段加 `required`；错误样式用 `:user-invalid`（只在用户交互后离开仍为空，或提交尝试时匹配），不依赖 `touched` 类和 `onBlur`。
  - 错误文字与样式同时出现，且带非颜色标记：每条消息以带文本替代的图标开头（如 `<span role="img" aria-label="Error">`），或统一把每条文案写成错误句式。
  - `:user-invalid` 不会自动同步 ARIA，必须用脚本维护：初始让所有字段 `aria-invalid="false"`（Firefox/Safari 会让空必填项加载即暴露为无效，Chromium 则在交互后不暴露，除非显式设 `true`）；依据 `:user-invalid`（而非 `checkValidity()`，后者在用户 Tab 过未碰字段时就为 false）切换到 `true`。
  - 错误消息的 `id` 通过字段的 `data-error` 记录，脚本仅在字段无效时把它加入 `aria-describedby`；不要在标记里静态引用，否则隐藏文本从页面加载起就会被读出。
  - 离开/修改字段时出现的错误，用页面唯一的 `aria-live="polite"` 区域在约 500ms 后播报（避免盖过下一个字段的朗读）；不要让每条错误消息自成 live region（"显示出来"而非"内容变化"不可靠）；提交失败时把焦点移到第一个无效字段，由聚焦来播报。
  - 事件覆盖：捕获阶段 `blur`、`input`（清除）、`change`（复选/单选无需失焦即可无效）、`invalid`（不冒泡，需捕获）、`reset`（之后 `setTimeout` 再同步）。脚本只管自己设的 `aria-invalid="true"`，服务端写入的不要覆盖。
  - 星号：在标签里用 `<span aria-hidden="true">*</span>`，并在表单前说明一次"标 * 为必填"（`required` 已让读屏报"必填"）。提交按钮保持可用，点击即可让浏览器给所有空必填项触发 `:user-invalid` 并聚焦第一个。
- **取代的老写法**：`:invalid` 直接标红；`touched`/`dirty` 类 + 手写 blur 处理；禁用提交按钮。
- **最小示例**：
```css
input:user-invalid { border-color: #d93025; background: #fce8e6; }
input:user-invalid + .error-msg { display: block; }
```
- **降级/兼容**：【广泛可用】（Chrome 119 / Firefox 88 / Safari 16.5）。需兜底时：选择器写 `:is(:user-invalid, .user-invalid-fallback)`（避免单个未知选择器使整条规则失效）；JS 用 `CSS.supports('selector(:user-invalid)')` 检测，不支持才启用，用 `WeakMap` 记录每个控件的"已交互/已失焦"状态，在 `blur`（已交互）和 `input/change`（已失焦）时用 `validity.valid`（不用会触发 `invalid` 事件的 `checkValidity()`）更新 `.user-invalid-fallback` 与 ARIA；`invalid` 事件视同已交互，`reset` 清除状态。
- **坑点**：色块"错误"状态不可只靠颜色；视觉隐藏 live 区域用 `.visually-hidden:where(:not(:focus-within,:active))` 配方。

---

### 下拉必选的交互后校验（`select:user-invalid`）
- **场景信号**：「国家/类别下拉默认空值一加载就红」「必选下拉的报错时机」。
- **现代做法**：
  - `<select required>`，首项 `<option value="" disabled selected>请选择…</option>` 作占位；样式用 `select:user-invalid`（报错）和 `select:user-valid`，错误文本靠 `+ .error-msg` 显示；`data-error` + `aria-describedby` 动态关联，ARIA 同步脚本与"必填字段反馈"一节相同。
  - 交互判定：用户改过值（含改回默认无效项）后失焦，或提交时；仅加载、聚焦再失焦不算；部分浏览器会把"打开又关闭菜单而未选择"也算交互。
- **取代的老写法**：`select:invalid` 直接标红。
- **降级/兼容**：同"必填字段反馈"（【广泛可用】，同一套兜底）。
- **坑点**：移动端系统选择器的 `blur` 时机不同，必须真机测试。

---

### 交互后校验（邮箱 / 密码复杂度）
- **场景信号**：「用户还在输邮箱就提示格式错误」「密码规则校验与展示」。
- **现代做法**：
  - 邮箱：`type="email"` + `required` + `autocomplete="email"`；格式提示放输入框**上方**并用 `aria-describedby` 关联；错误文案要说明如何修复（"请按 you@example.com 的格式输入"）。
  - 样式：`:user-invalid` 报错（边框/背景变化 + 图标文字），`:user-valid` 可给成功态；一旦改对，`:user-invalid` 立即消失。
  - 密码复杂度：用 `pattern` 前瞻断言一次写全，如 `(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*[\W_]).{8,}`，配 `minlength="8"` 与 `autocomplete="new-password"`；规则列表放在输入框上方并 `aria-describedby` 关联，用 `.field:has(input:user-invalid) .rules-list` 在出错时高亮；密码必须有**独立的错误文本**（只变红不说明哪里错，读屏也感知不到）。
  - 规则达成后用 `visibility: hidden` 隐藏列表而不是折叠。
  - ARIA 同步脚本与"必填字段反馈"相同。
- **取代的老写法**：`:invalid` 样式导致输入中途就报红；JS 逐键校验。
- **降级/兼容**：同上。
- **坑点**：
  - `pattern` 是整串匹配（隐含 `^…$`），正则要覆盖整个字符串。
  - `type="email"` 校验很宽松（`user@localserver` 也通过），需更严时叠加自定义校验。
  - 折叠规则列表会使提交按钮在 mousedown 与 mouseup 之间位移，点击丢失，所以用 `visibility`。
  - 不要在密码有效前隐藏规则。
  - 提交失败时浏览器会自动聚焦第一个无效字段，`:user-invalid` 立即生效。

---

### 回车提交对 IME 安全（`KeyboardEvent.isComposing`）
- **场景信号**：「聊天框按回车发送」「中文/日文/韩文输入时回车把没选完的拼音发出去了」「搜索框/重命名框/命令面板的回车处理」。
- **现代做法**：
  - 任何对 `Enter` 做自定义处理的 `keydown`（`<textarea>` 和单行 `<input>` 都算）都要判断 `event.isComposing`；`Enter` 且非 Shift 时先 `preventDefault()`（避免 textarea 插入换行、input 触发隐式提交造成二次提交），再判断组合中就 `return`，否则 `form.requestSubmit()`。单行 input 去掉 `!shiftKey` 条件。
  - 保留显式 `<button type="submit">` 与关联的 `<label>`；`Cmd/Ctrl+Enter` 之类快捷键不与 IME 确认键冲突，无需检查。
  - 没有自定义 Enter 处理的原生 `<form>` 隐式提交无需处理（IME 吃掉按键时浏览器会抑制）。
- **取代的老写法**：只判断 `event.key === 'Enter'`；把旧的 `keyCode === 13` 改成 `key === 'Enter'` 却不加 IME 检查（旧写法本就免疫，迁移会引入提前提交）。
- **最小示例**：
```js
ta.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    if (e.isComposing || e.keyCode === 229) return;
    form.requestSubmit();
  }
});
```
- **降级/兼容**：Safari 存在事件顺序缺陷：`compositionend` 先于确认用的 `Enter keydown` 到达脚本，此时 `isComposing` 已为 false。方案一（推荐）：加 `event.keyCode === 229` 判断（IME 期间 keydown 报 229，嵌在 `key === 'Enter'` 门内，不会被移动虚拟键盘的 229 误伤）。方案二（禁用弃用 API 时）：记录 `compositionend` 的 `event.timeStamp`，keydown 与之相差 <50ms（用 `Math.abs`，因 Safari 可能时间戳倒置）就忽略；务必用 `event.timeStamp`，不用 `Date.now()`/`performance.now()`（主线程阻塞会漂移）。
- **坑点**：不要先 `return` 再 `preventDefault()`，否则 textarea 仍会换行或 input 仍会隐式提交。
