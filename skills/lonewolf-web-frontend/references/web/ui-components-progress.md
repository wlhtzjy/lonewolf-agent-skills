# UI 组件现代做法·环形/条形进度与加载转圈

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：环形进度 · 条形进度 · 加载转圈

先读 `references/web/ui-components-conventions.md`（通用降级约定）。

---

### 环形进度（`<progress>` + `conic-gradient`）
- **场景信号**：“圆形进度条”“仪表盘环形进度”“带百分比的环”。
- **现代做法**：
  - 语义用原生 `<progress value max aria-label>`；外层 wrapper 提供定位上下文；中心文本 `aria-hidden="true"`（否则重复播报）。若中心显示“3 of 5 files”等，更新时在 `<progress>` 上同步 `aria-valuetext`。
  - 先隐藏原生条：`::-webkit-progress-bar`、`::-webkit-progress-value`、`::-moz-progress-bar`、`::slider-fill` 各自写 `display:none; background:none`。
  - 环：`--value: attr(value type(<number>))`；`background: conic-gradient(var(--fill-color) calc(var(--value) * 1%), var(--track-color) 0)` + `background-clip: border-area` + `border: var(--thickness) solid transparent` + `background-origin: border-box`（`border-area` 是必须的，用来挖空中心）；`border-radius: 50%`。
  - 平滑：`@property --value { syntax:'<number>'; inherits:true; initial-value:0 }`；`transition: --value 0s`，no-preference 下改 0.4s。
  - `forced-colors: active`：`forced-color-adjust: none` + `--fill-color: CanvasText; --track-color: Canvas`，否则渐变被移除、环消失。
  - 进度更新就改 `value` 属性，同步中心文字；可选 `[value="100"]` 改绿色。圆端点可用 `radial-gradient`。
  - 不确定态用转圈（见“加载转圈”）。
- **取代的老写法**：手算 `stroke-dashoffset` 的 SVG 圆；`div[role=progressbar]` + ARIA。
- **降级/兼容**：`@property`【新近可用】，缺失则瞬间跳变（通常可接受）；一定要动画才用 rAF 循环插值。`background-clip: border-area`【实验性·默认不用】（Firefox 无）→`@supports not (background-clip: border-area) { progress.progress-ring { mask-image: radial-gradient(transparent calc(50% - var(--thickness)), black calc(50% - var(--thickness) + .5px)); border: 0 } }`（顶层 `@supports` 内必须带选择器，否则声明被丢弃）。`attr(… type())`【实验性·默认不用】（Safari 无）→`!CSS.supports("width: attr(value type(<number>))")` 时用 `MutationObserver` 监听 `value` 属性并写 `--value`。
- **坑点**：不要在 `<progress>` 标签内部放兜底文本（被所有现代浏览器和辅助技术忽略）。

### 条形进度（`<progress>` 自定义样式）
- **场景信号**：“上传/下载进度条”“自定义颜色圆角进度条”“不确定进度动画”。
- **现代做法**：
  - 用原生 `<progress>`；刻度非 0–1 用 `max`；有确定值设 `value`，不确定态省略 `value`；用 `<label for>`/`aria-labelledby`/`aria-label` 命名。空间受限或要方形比例用环形；多数不确定场景优先用转圈，不确定进度条只用于“很快会变成确定进度”的暂时状态。
  - 轻度定制只用：`accent-color`、`inline-size`、`writing-mode: vertical-lr`（竖条）、绘制后效果（`opacity/filter/clip-path/mask/transform/box-shadow`）；`block-size` 表现不一致需实测。**警告**：`border-radius/background/border` 等会静默关闭默认样式——要么全自定义，别“以防万一”地乱加。
  - 全自定义：`appearance: none; border: 0 solid; overflow: clip`（或给填充条设同样 `border-radius`，不要用 `border-radius: inherit`，它依赖影子 DOM 结构）。轨道样式写在 `progress` 自身；填充用浏览器各自的伪元素。
  - **关键**：`::-webkit-progress-value` 与 `::-moz-progress-bar` 必须分开写成两条规则，**不能**用逗号合并（整条规则会被判无效），`:is()/:where()` 也无济于事；每个伪元素只出现一次，状态差异通过 `progress` 上的自定义属性传入；`::-webkit-progress-bar` 设 `background: transparent` 让轨道透出；可给填充 `transition: inline-size .3s`（Firefox 忽略，无害）。
  - 不确定态：把填充伪元素变成短段并滑动。长度靠 keyframes 里的真实 `inline-size`（可压过 Chromium UA 内联尺寸），位移靠 `translate`，**不要**用 `scale` 做长度（会扭曲图案），也**不要**用 margin 移动（Firefox 只认物理左 margin，RTL 失效；Chromium/WebKit 在 RTL 下段落冲出轨道后会因 margin 之和超过轨道而被忽略 `margin-left`，导致跳到边缘）。`translate` 百分比相对填充自身宽度，所以让 `progress` 成为 inline-size 容器（`container-type: inline-size`）并在 keyframes 用 `cqi`；`from, to` 里带 `margin-right: auto`（让 Chromium 在 RTL 也布局在物理左侧）；`from { translate: -100% } to { translate: 100cqi }`。RTL 镜像：`progress:dir(rtl)` 里把动画设为 `reverse`。
  - 公开自定义属性 `--progress-bar-indeterminate-size`（默认 30%）、`--progress-bar-indeterminate-animation-duration`（1.5s）、`--progress-bar-indeterminate-animation`；要变长度（前缘领先后缘追上）就设两个并发动画（一个动 `translate`，一个动 `inline-size`），**不要**在同一 keyframe 列表里塑造两侧（逐关键帧的 `animation-timing-function` 作用于该帧所有属性）。`--progress-bar-animation` 同时作用于两种状态（可做确定态闪光），用 `animation: var(--progress-bar-animation, revert-rule)`。**绝不** `animation: none`（Chromium 留下零宽填充）；reduced-motion 改为放慢（如 10s）。
  - 无障碍：不要给 `<progress>` 加 `tabindex`/`.focus()`；完成时更新一个 `role="status"`（`aria-live="polite"`）；避免 `aria-busy` + 无角色 div 上的 `aria-describedby`（支持不一致/被忽略），内容未就绪就用 `hidden`/`aria-hidden`；进度条与轨道对比要足够；并行于其它内容的不确定动画对部分用户是干扰。
- **取代的老写法**：`div` 宽度百分比 + `role=progressbar`；把 webkit/moz 伪元素逗号合并。
- **降级/兼容**：`accent-color`【新近可用】（Safari 26.2 前不支持），不支持又必须着色就走自定义样式；`revert-rule`【新近可用】，不支持时 `animation: var(--x, revert-rule)` 退化为名为 revert-rule 的 0s 动画，无对应 keyframes 即无害。
- **坑点**：不要在 `<progress>` 内写兜底文本。

### 加载转圈（无 `value` 的 `<progress>`）
- **场景信号**：“加载中转圈动画”“时长未知的等待指示”。
- **现代做法**：
  - `<progress aria-label="Loading" class="loading-spinner">`（无 `value`=不确定态）；先隐藏原生条（`progress.loading-spinner:indeterminate` 下四个伪元素 `display:none; background:none`）。
  - 外观：`border-radius:50%; appearance:none`；`background: conic-gradient(from var(--_from), var(--spinner-color) calc(var(--_to) - var(--_from)), transparent 0) var(--track-color)`，其中 `--_from: calc(90deg + var(--arc-start, 0deg))`、`--_to: calc(90deg + var(--arc-end, 158deg))`；`@supports (background-clip: border-area) { background-clip: border-area; border: var(--thickness) solid transparent; background-origin: border-box }`。
  - 动画：`progress-spin`（`rotate: 1turn`）；“呼吸”弧长靠 `@property --arc-start/--arc-end`（`<angle>`）+ `progress-dash` keyframes（0→3deg、50%→100deg/358deg、360→363deg，约 3s）；用注册为 `syntax:"*"` 的 `--progress-dash-animation`（initial-value 为 `, progress-dash 3s ease-in-out infinite`）来条件性拼入 `animation` 简写：`animation: progress-spin var(--_used-spinner-duration) linear infinite var(--progress-dash-animation, )`，这样不支持 `@property` 的浏览器自动只剩旋转。
  - `prefers-reduced-motion: reduce`：同一选择器下把 `--_used-spinner-duration` 放慢到 6s（放慢而非停止，让用户知道仍在进行），`--progress-dash-animation: ;` 去掉弧长动画，并固定 `--arc-end: 158deg`。
  - `forced-colors: active`：`forced-color-adjust: none` + `--spinner-color: CanvasText; --track-color: Canvas`（渐变会被移除）。
- **取代的老写法**：border-top 着色的旋转 div；GIF/无语义的 SVG 动画。
- **降级/兼容**：`@property`【新近可用】，缺失则只剩简单旋转，无需 JS。`background-clip: border-area`【实验性·默认不用】（Firefox 无）→`@supports not (...)` 内用 `--clip-boundary: calc(100% - var(--thickness)); mask-image: radial-gradient(farthest-side, transparent var(--clip-boundary), black var(--clip-boundary)); border: 0`（注意需放在选择器规则内）。
- **坑点**：覆盖 reduced-motion 时选择器必须与主规则相同，否则优先级不够。
## 最小示例（条形进度与环形进度）

```html
<!-- 确定进度：原生 progress，自带无障碍语义 -->
<progress max="100" value="60">60%</progress>

<!-- 环形进度：conic-gradient；不支持时退回纯色圆盘 -->
<div class="ring" role="progressbar" aria-valuenow="60" aria-valuemin="0" aria-valuemax="100"
     aria-label="上传进度" style="--p:60"></div>
<style>
  .ring { inline-size: 4rem; aspect-ratio: 1; border-radius: 50%;
          background: #e5e7eb; }
  @supports (background: conic-gradient(red 0 1turn, blue 0)) {
    .ring { background: conic-gradient(#2563eb calc(var(--p) * 1%), #e5e7eb 0); }
  }
</style>
```

不确定进度（转圈）用 `aria-busy` + 文案说明，不要伪造百分比；`prefers-reduced-motion` 下停旋转改静态提示。
