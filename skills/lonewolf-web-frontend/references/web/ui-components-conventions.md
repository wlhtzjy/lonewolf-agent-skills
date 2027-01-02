# UI 组件通用降级约定

读任何 UI 组件分卷前先读本文件。

通用约定（多处复用，下文不再逐条重复）：
- Popover 降级：先检测 `Object.hasOwn(HTMLElement.prototype, "popover")`，缺失才动态加载 popover polyfill；polyfill 不能定义真 `:popover-open`，样式写成 `:is(:popover-open, .\:popover-open)`；polyfill 加载前别用 `popover` IDL 属性，改用 `setAttribute`。
- Invoker 降级：`command`/`commandfor` 不支持时（检测 `"commandForElement" in HTMLButtonElement.prototype` 或 `"CommandEvent" in window`），退回 `popovertarget` 或 click 监听，二者只注册其一。
- Anchor Positioning 降级：不支持时 popover 会居中于视口，脱离触发器。要么用 `@supports (position-area: block-end)` 包住定位规则、另在 `@supports not` 内给 JS 算坐标（`position: fixed; inset: auto; margin: 0` + `left/top`），要么加载 anchor polyfill（此时必须显式 `anchor-name` + `position-anchor`，不能用隐式锚点，不能把规则包进 `@supports`，且用 `anchor()` 写 inset 而非 `position-area`+fallbacks）。
- 所有动画包进 `@media (prefers-reduced-motion: no-preference)`；`transition-behavior: allow-discrete` 单独写在 `transition` 之后，不要塞进简写。
- `toggle`、`command`、`beforematch` 等事件不冒泡：在 document 上监听必须用捕获 `{ capture: true }`。
## 最小示例（特性检测与优雅降级）

```html
<div id="panel" hidden="until-found">可被页内查找命中的面板</div>
<script>
  const el = document.getElementById("panel");
  // 检测特性而非嗅探浏览器；不支持 until-found 时退回普通 hidden
  if (!("onbeforematch" in el)) el.hidden = true;
  // 命中查找时同步展开状态；旧浏览器不会触发该事件，行为等同普通隐藏
  el.addEventListener("beforematch", () => { el.hidden = false; });
</script>
```

约定：先写无 JS 也能用的基线结构，再用特性检测叠加增强；实验性特性一律当增强处理，不做 polyfill 承诺。
