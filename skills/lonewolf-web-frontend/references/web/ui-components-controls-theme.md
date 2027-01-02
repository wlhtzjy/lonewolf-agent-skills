# UI 组件现代做法·复选框、复制按钮与深色模式切换

覆盖：复选框样式 · 复制按钮 · 深色模式切换

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 复选框样式（`accent-color` / `appearance: none`）
- **场景信号**：“自定义复选框外观”“品牌色勾选框”“全选的半选状态”。
- **现代做法**：
  - 始终用原生 `input[type=checkbox]` 并配 `<label>`（嵌套或 `for`）。
  - 只想换色：`accent-color` + 相对单位尺寸（`inline-size: 1.25em; aspect-ratio: 1`），保留原生渲染与焦点。
  - 完全自绘：`appearance: none; display: inline-grid; place-content: center`，自己设 `--checkbox-size`/`--checkbox-icon-size`（图标要小于框），`::before` 用 mask 对勾/横线图标，`scale: 0 → 1` 做出现动画（放进 no-preference），`:checked` 与 `:indeterminate` 切换 `--checkbox-icon`；`forced-colors` 下 `background-color: CanvasText`。
  - 半选只能由 JS 设 `checkbox.indeterminate = true`，且要与已选/未选视觉区分。
  - 焦点用 `:focus-visible`，不要 `outline: none`，焦点环与选中色对背景均 ≥3:1；`:disabled` 降低透明度 + `cursor: not-allowed`。
  - 点击区（checkbox 或其 label）≥44×44px：`label { display:inline-flex; align-items:center; min-block-size:44px }`，视觉框仍用相对单位。
- **取代的老写法**：隐藏原生 input 再用 div/伪元素模拟；`:focus` 样式。
- **降级/兼容**：`accent-color`【新近可用】，不支持则被忽略用系统默认色；CSS mask【广泛可用】。
- **坑点**：Safari 对 `accent-color` 的勾色处理不同——可能保持白（亮）/黑（暗）勾并改底色，对比度未必够，重要色值要在 Safari 亮/暗两种方案下实测。

### 复制按钮（`command="--copy"` + Async Clipboard）
- **场景信号**：“代码块右上角复制按钮”“复制 token/ID”“选中文字弹出复制”。
- **现代做法**：
  - 标记：`<button type="button" command="--copy" commandfor="目标id" aria-label="Copy CSS code">`（自定义命令必须以 `--` 开头）；确认气泡是紧跟按钮的兄弟元素 `<span role="status">`，平时为空——**不要放进按钮内部**（按钮子节点是展示性的，live region 不可靠）。按钮 `min-inline-size/min-block-size` ≥24px；图标按钮用 `aria-label`，有可见文字则文字即名称，不再写不同的 label。
  - 逻辑集中到一个 `copy(button, target, command)`：表单控件取 `.value`，其余取 `innerText.trim()`（保留换行）；`await navigator.clipboard.writeText()`，成败都反馈。`command` 事件不冒泡，在 document 上捕获监听，`event.source` 是被点按钮，`event.target` 是 `commandfor` 元素。
  - 反馈：按钮上设 `data-copied`/`data-failed`，气泡文案“Copied”/“Copy failed”；气泡同时是可见反馈与 live region，保证视障与明眼用户信息一致；用 `opacity` 显隐（`display:none`/`visibility:hidden` 会让它离开无障碍树不再播报）；约 2 秒后清理属性与文本；重复点击清旧定时器并重启动画；**不要在反馈期间禁用按钮**（丢焦点、误报不可用、失败后无法重试）；图标 复制→对勾 非仅靠颜色；`prefers-reduced-motion: reduce` 下改为淡入淡出。
  - VoiceOver 对同一 region 连续相同消息会跳过：用页面级变量记上一条，重复时追加 `\u00A0`；不要用 `ariaNotify()` 解决这个。
  - 选中文本复制（可选，仅长文）：`popover="manual"` 浮层，里面按钮 `command="--copy-selection"`；`selectionchange` 防抖，拖选时等 `pointerup`；选区为空或不在容器内则不显示；三击选区尾部会落到下一个元素，需把范围裁剪到容器，裁剪后文本相同才接受；位置取裁剪范围的 `getBoundingClientRect()`，内联轴居中、置于选区上方；仅 `matchMedia('(pointer: fine)')` 启用（触屏有原生复制菜单）；显示时把选中文本存入变量（点按钮会让选区消失）；浮层 `pointerdown` 里 `preventDefault()` 保住选区（这也让按钮不获得焦点，所以用标志位而非 `:focus-within` 判断“正在按压”）；Escape 或选区折叠（且焦点不在浮层内）才隐藏；**不要**在反馈超时后隐藏浮层（键盘用户焦点会掉到页面顶部）；Escape 关闭时若焦点在内，先给容器临时 `tabindex="-1"` 移焦，blur 后移除（常驻会让 Firefox 点击文本后 Tab 跳过复制按钮）。
  - 重复出现的复制元素：默认用“仅悬停可见”减噪，但要同时在 `:focus-within`、按钮 `:focus-visible`、`[data-copied]/[data-failed]` 时可见，且只在 `@media (hover: hover)` 内隐藏；隐藏只用 `opacity`（`display:none`/`visibility:hidden`/`aria-hidden`/`inert`/`hidden` 都会让键盘与读屏用户够不到）；`(hover: none)` 设备保持可见并在流内排布；给 `<pre>` 加 `padding-inline-end`，按钮用高不透明背景+边框。
- **取代的老写法**：每个按钮单独 `onclick` 绑定；`document.execCommand('copy')` 作首选；按钮内放 aria-live。
- **降级/兼容**：Async Clipboard `writeText`【广泛可用】但仅安全上下文（https/localhost），被拒时 reject——`copy()` 的 try/catch 已覆盖，真正解法是上 HTTPS。仅在无法控制运行环境协议（嵌入第三方站点）时，才在 click 同步路径里用 `execCommand('copy')` 兜底：建只读 textarea（`position:fixed; opacity:0`）→ select → copy → finally 移除并恢复先前焦点。invoker commands【新近可用】，降级：`if (!('CommandEvent' in window))` 时监听 click，`closest('button[command^="--copy"]')`，尊重 `defaultPrevented`，找不到目标则不调用。popover【新近可用】仅选区浮层用到。
- **坑点**：气泡必须先清空再延一帧写入，否则读屏不播报；`void button.offsetWidth` 重启 CSS 动画。

### 深色模式切换（`<meta name="color-scheme">` + `light-dark()`）
- **场景信号**：“加个深色模式开关”“让用户覆盖系统主题”。
- **现代做法**：
  - 先判断要不要：大多数站点不需要常驻开关，默认跟随系统；真要覆盖就放进设置页/面板，不要放在页眉常驻（开发者站点的习惯不代表普通用户）。
  - 先按“深色模式”基础做法支持两种方案（根上 `color-scheme: light dark`，颜色用 `light-dark()`）。
  - 数据模型三态：无存值=跟随系统；`"light"`；`"dark"`，存 `localStorage`（回到系统时删除条目），并反映到 `<meta name="color-scheme">`（`light dark` / `light` / `dark`）。
  - **关键**：meta 只是展示性提示，作者 CSS 的 `color-scheme` 会覆盖它——只改 meta 是空操作。必须映射回 CSS：`:root { color-scheme: light dark; &:has(> head > meta[name="color-scheme"][content="dark"]) { color-scheme: dark } … light 同理 }`。根默认必须保持 `light dark`，不能硬编码单一值，无 JS 时就跟随系统。
  - 防闪烁：在 `<meta>` 之后立刻放一小段**内联同步**脚本（不是 module、不加 defer）：`meta.content = localStorage.getItem("color-scheme") ?? "light dark"`；可 try/catch（站点数据被禁时只会控制台报错）；其余切换逻辑可以晚加载。监听 `storage` 事件同步其它标签页。
  - 非颜色值（字重、`<picture>`/`<video>` 源）分支：仅跟随系统时用 `(prefers-color-scheme: dark)`；有覆盖时把媒体查询与 `:root:has(> head > meta[name="color-scheme"][content="dark"])` 组合。不要只依赖 JS 加的 `.dark` 类（JS 未加载且系统为深色时会错）。控件自身两个状态都写进标记（图标+视觉隐藏文案如 “Switch to dark theme”），用同样选择器隐藏不适用的那个，`display:none` 也让冗余选项离开无障碍树。HTML 内媒体只能放两份元素切换显隐，隐藏 `<source>` 无效。
  - 两态切换（空间紧张的常驻开关）：实质是“三态里系统当前值那一态不可达”。点击时目标=当前**渲染**方案的相反值；若目标≠系统偏好则按字面值存储；若目标=系统偏好（用户在撤销）则删除存值；再更新 meta。三态控件（设置面板）可显式列出 Light/Dark/System，并标明“System（当前为 light）”。
- **取代的老写法**：给 `<html>` 加 `.dark` 类并靠 JS 重算所有颜色；用 `matchMedia` 监听后自动清除存值。
- **降级/兼容**：`light-dark()`、`color-scheme`、`:has()` 均【广泛可用/新近可用】；JS 失败时自动退回跟随系统，无需降级。
- **坑点**：只在**存储时刻**判断是否与系统相同，事后系统改变导致相同时必须保留存值——很多系统会按时段自动切换，自动清除会让“固定某方案”变得不可能。
## 最小示例（原生控件主题与深色模式）

```html
<meta name="color-scheme" content="light dark">
<style>
  :root { color-scheme: light dark; accent-color: #2563eb; }
  /* 深色下由浏览器自动反转原生控件底色，无需手写两套 */
  @media (prefers-color-scheme: dark) {
    :root { accent-color: #60a5fa; }
  }
</style>
<label><input type="checkbox" checked> 启用通知</label>
<label><input type="radio" name="plan" checked> 月付</label>
<label><input type="radio" name="plan"> 年付</label>
<button id="copy" type="button">复制链接</button>
<script>
  document.getElementById("copy").addEventListener("click", async (e) => {
    await navigator.clipboard.writeText(location.href);
    e.currentTarget.textContent = "已复制"; // 结果不可见时给出可感知反馈
  });
</script>
```
