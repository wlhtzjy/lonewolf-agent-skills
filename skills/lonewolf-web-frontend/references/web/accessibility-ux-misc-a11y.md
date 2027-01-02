# 无障碍、用户体验与杂项（隐私 / PWA / Wasm）参考·无障碍编码与播报

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：无障碍编码总则 · 表单错误的无障碍播报 · CSS 生成内容的替代文本 · 跟随系统文字缩放

---

### 无障碍编码总则（`landmarks` / `aria-*` / `:focus-visible` / `<dialog>`）
- **场景信号**：「做个可访问的页面」「给组件加 ARIA」「键盘能用吗」「屏幕阅读器读不对」「弹窗/表单/图片/视频要合规」。
- **现代做法**：
  - 结构：内容全部放进 `header/nav/main/aside/footer`；每页仅一个 `main`、一个 `h1`；多个 `nav` 各加不同的 `aria-label`；标题层级不跳级；不要给 `section` 随意加名字（会变成 region 地标）；`summary` 里不放标题。
  - 表格用 `caption` + `th scope`；布局一律用 Grid/Flex，禁用表格布局；复杂表格拆小。
  - 长导航前放 1～2 个跳转链接；目标若不可聚焦，给首个有意义元素（如 `h1`）加 `tabindex="-1"` 作为目标，而不是给整个容器加。
  - 能用原生元素就不用 ARIA；不写冗余角色（`<nav role="navigation">`）；不要把交互角色挂在 `li` 等结构元素上，改在内部套 `span role="button"`。
  - 命名：`label for/id` 显式关联；有可见文字时用 `aria-labelledby` 而非 `aria-label`；`title` 与 `placeholder` 都不能当名称（`iframe` 的 `title` 例外）；可见文字必须原样包含在无障碍名称中（Label in Name）；同屏同名但效果不同的按钮要加区分（隐藏文字 / `aria-label` / `aria-labelledby`）；说明、错误、提示用 `aria-describedby`，别塞进名称；名称里不重复角色名和状态。
  - 文档：`html` 设 `lang`，局部外语加 `lang`；每页唯一且非空 `title`，SPA 路由切换时同步更新；每个 `iframe` 都要 `title`，且不得禁用其滚动。
  - 焦点：不用正数 `tabindex`；原生可聚焦元素不加 `tabindex="0"`；弹层打开后焦点移入、关闭后还给触发者；自绘焦点环用 `:focus-visible`，去掉默认 outline 时必须补对比度 ≥3:1 的替代，并配 `outline-offset`；目标尺寸至少 24×24 CSS px，用 `min-*` 或 padding 实现，粗指针（`pointer: coarse`）再放大。
  - 自定义按钮式控件：Enter 走 `keydown`，Space 走 `keyup`（并在 `keydown` 中 `preventDefault` 防滚动）；原生 `button/a/input` 不要再挂这类处理。
  - 图片：所有 `img` 必须有 `alt`，装饰图 `alt=""`，描述用途而非外观，不写「图片：」；内联 SVG 有意义时 `role="img"` + `<title>` 或 `aria-label`，装饰时 `aria-hidden="true"`；复杂图表配 `figure/figcaption` 或数据表。
  - 媒体：音频要逐字稿，视频要 WebVTT 同步字幕，纯视频要文字或音频描述，另配音频描述轨。
  - 可见性矩阵：仅读屏可见 → `.visually-hidden` 工具类；仅视觉 → `aria-hidden="true"`；全隐藏 → `hidden`/`display:none`。能获得焦点的元素绝不能 `aria-hidden`。
  - 实时区：紧急（会话超时、数据丢失）用 `assertive`/`role="alert"`，普通状态用 `polite`，实时字数等被动信息 `off`；全页各保留一个 polite 和一个 assertive 播报器；高频更新要防抖；不要播报「加载中」，改用 `progress`；对话框打开/`inert` 期间不要往不可达 DOM 写播报。
  - 模态：用 `<dialog>` + `showModal()`，浏览器自动让外部 inert，无需自写焦点陷阱；无法用 `dialog` 时给外部内容加 `inert`（弹层不得是其后代）、设 `role="dialog"` 并手动移入焦点。
  - 触摸手势：别用 `touch-action: none`，横滑用 `pan-y`，纵滑用 `pan-x`。
  - 表单：每个控件有 label；个人信息字段加正确的 `autocomplete`；提示放输入框上方，避免被自动补全遮住；焦点切换不得触发提交或跳页。
- **取代的老写法**：`div role="button"`、`<ul role="list">`、表格布局、`div` 冒充标题、`placeholder` 当标签、`tabindex="3"`、自写焦点陷阱、`outline:none` 不补替代。
- **最小示例**：
```css
.visually-hidden:where(:not(:focus-within, :active)) {
  position: absolute !important; clip-path: inset(50%) !important;
  overflow: hidden !important; width: 1px !important; height: 1px !important;
  margin: -1px !important; padding: 0 !important; border: 0 !important;
  white-space: nowrap !important;
}
:where(a:any-link, button):focus-visible { outline: 3px solid #ff0055; outline-offset: 3px; }
```
- **降级/兼容**：【广泛可用】`dialog`、`inert`、`:focus-visible`。以上均为标准能力，无需特性检测。
- **坑点**：Safari 在 `list-style:none` 或 `display:flex/grid` 后会丢掉 `ul/ol` 的列表语义，此时才需要显式 `role="list"`；`disabled` 会让元素退出焦点序，工具栏按钮常应改用 `aria-disabled="true"` 并在 JS 中阻止触发；自定义元素可能通过 `ElementInternals` 带有 ARIA，不能只看属性判断；自动化评分 100 不代表可用，需用键盘走查并配合主流读屏组合实测。

### 表单错误的无障碍播报（`:user-invalid` / `aria-invalid`）
- **场景信号**：「表单校验错误要让读屏读出来」「聚焦必填空字段就报 invalid」「自定义校验提示」。
- **现代做法**：
  - 视觉层用 `:user-invalid` 控制边框和错误文案显隐；无障碍层用一小段脚本把状态同步到 `aria-invalid`。
  - 所有字段初始即设 `aria-invalid="false"`，不要留空（Firefox/Safari 会把空 `required` 从加载起就暴露为无效；Chromium 在交互后不设 `true` 也不会暴露）。
  - 监听 `blur`（捕获）、`input`、`change`、`invalid`（捕获，不冒泡）、`reset`（延后一拍再同步），检查 `el.matches(':user-invalid')`。
  - 输入框用 `data-error` 指向错误元素 id；仅当无效时才把该 id 加入 `aria-describedby`。标记里不要预先写死引用，否则隐藏的文本也会被读出。
  - 离开字段后新出现的错误，通过全页唯一的 polite 播报器延迟约 500ms 播报，格式「标签: 错误文案」；不要把每条错误本身做成 live 区（被显示而非被修改的区域播报不可靠）。
  - 提交失败后把焦点移到第一个无效字段；长表单用错误摘要（标题 + 指向各字段的链接）。使用 `novalidate` 时需在提交处理里自己移焦点。
  - 只同步 `input/select/textarea`，且不覆盖非本脚本设置的 `aria-invalid="true"`（如服务端校验结果）。
- **取代的老写法**：只靠 `:invalid` 上色；在标记里静态写 `aria-describedby` 指向隐藏错误；每条错误都套 `aria-live`。
- **最小示例**：
```js
const link = (el, on) => {
  const id = el.dataset.error; if (!id) return;
  const ids = (el.getAttribute('aria-describedby') || '').split(/\s+/).filter(x => x && x !== id);
  if (on) ids.push(id);
  ids.length ? el.setAttribute('aria-describedby', ids.join(' ')) : el.removeAttribute('aria-describedby');
};
const sync = el => {
  if (!el.matches?.('input,select,textarea')) return;
  const bad = el.matches(':user-invalid');
  el.setAttribute('aria-invalid', bad); link(el, bad);
};
document.addEventListener('blur', e => sync(e.target), true);
```
- **降级/兼容**：【广泛可用】`:user-valid/:user-invalid`（Chrome/Edge 119、Firefox 88、Safari 16.5）。选择器写成 `:is(:user-invalid, .user-invalid-fallback)`，避免旧浏览器因一个不识别的选择器丢掉整条规则。用 `CSS.supports('selector(:user-invalid)')` 检测，不支持时用脚本模拟：以 `WeakMap` 记录「已交互 + 已失焦」状态（不污染 DOM），到达条件后用 `validity.valid`（不要用会触发 `invalid` 事件的 `checkValidity()`）切换 `user-invalid-fallback` 类并同步 ARIA；`invalid` 事件视为已交互；`reset` 时清空状态。
- **坑点**：`:user-invalid` 没有对应的变化事件，只能借标准表单事件轮询；复选框/单选框可在不失焦的情况下变无效，必须监听 `change`；字段被修正后要清除已播报标记及未触发的延迟播报，否则稍后读页面会读到过期错误。

### CSS 生成内容的替代文本（`content: … / "alt"`）
- **场景信号**：「用 `::before` 加图标」「伪元素文字被读屏读出来」「装饰符号不要被朗读」。
- **现代做法**：
  - 有意义的文字（标签、状态、说明）放 DOM，不放 `content`。
  - 纯装饰文字用 `content: "→" / "";` 让读屏忽略。
  - 图片型 `content: url(...)` 本来就被视为装饰，不要再写 `/ ""`。
  - 仅当替代文本与主值不同、且 DOM 中没有同样的文字时才写 `/ "alt"`。
  - emoji 不要写与官方名称相同的替代文本；确要不同含义时才写（如 `"🎉" / "Yay!"`）。
- **取代的老写法**：用伪元素承载提示文字；按钮已有文字 `Save` 又给伪元素图标加 `/ "Save"`（会读成「Save save」）。
- **最小示例**：
```css
.more-link::after {
  content: " →";            /* 旧浏览器回退 */
  content: " →" / "";       /* 新语法，声明为装饰 */
}
```
- **降级/兼容**：【新近可用】（Chrome 77、Firefox 128、Safari 17.4）。不识别 `/` 语法的浏览器会丢弃整条声明，所以要先写一条单值 `content` 作为回退。若需要非空替代文本且必须覆盖旧浏览器，改为把文本放进 DOM（隐藏 `span` 或 `aria-label`），伪元素只用不带 `/` 的 `url(...)`。
- **坑点**：替代文本是对「装饰意外带含义」的补救，不是传达内容的正式通道。

### 跟随系统文字缩放（`<meta name="text-scale">`）
- **场景信号**：「适配 iOS 动态字体 / Android 字体大小」「系统放大字体后网页不变」。
- **现代做法**：
  - 在 `head` 加 `<meta name="text-scale" content="scale">`，浏览器会按系统设置缩放根字号（`1rem`）。
  - 字号、间距用 `rem/em`，行高用无单位数值；与文字耦合的 margin/padding 也用相对单位。
  - 不要在 `:root`/`html` 上设置任何 `font-size`（含 px、相对值、`calc`），也不要再用 `env(preferred-text-scale)` 手动乘一遍，否则双重缩放。
  - 流式字号用 `clamp(2rem, 1.25rem + 2vw, 4rem)` 这类「相对单位 + 视口单位」；不要只用 `5vw`。最大字号约不超过最小字号的 2.5 倍。
  - 文字容器不要固定 `height`、不要收紧 `max-height`，用 `min-height`；含句子的块不要 `white-space: nowrap`；卡片网格用 `repeat(auto-fit, minmax(min(100%, 16rem), 1fr))`。
  - 断点别按固定 px 假设字号不变，改用内容驱动、容器查询或 `em` 媒体查询。
  - 验收：文字放大到 200% 不丢内容；320 CSS px 宽度（约等于 1280 宽下 400% 缩放）无二维滚动。
- **取代的老写法**：`html { font-size: 16px }`；`font-size: 5vw`；固定高度的文字卡片。
- **最小示例**：
```html
<meta name="text-scale" content="scale">
```
- **降级/兼容**：【实验性·默认不用】仅 Chrome/Edge 146，Firefox/Safari 不支持。不支持时按默认 16px 显示，用户仍可手动缩放，无需额外脚本。
- **坑点**：一旦设了根字号覆盖，缩放就会静默失效。
