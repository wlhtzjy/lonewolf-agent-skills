# 视觉设计（滚动条、颜色、文字排版、遮罩与 HTML-in-Canvas）·HTML-in-Canvas

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：HTML-in-Canvas 通用接入 · 对 HTML 应用 WebGL 着色器 · 将 HTML 导出为图片或视频 · 向浏览器功能暴露画布内容 · 3D 场景中的可交互 HTML

---

### HTML-in-Canvas 通用接入（`content="drawable"`、`drawable`、`onpaint`）
> 以下四节共享同一套接入规则，此处统一说明，后面各节只写差异。
- **场景信号**：「把真实 DOM 画进 canvas」「canvas 里的文字要能被读屏/查找/翻译」。
- **现代做法**：
  1. 特征检测：`'content' in HTMLCanvasElement.prototype`。
  2. `<canvas content="drawable">` 内放 HTML，每个要绘制的元素加 `drawable`（含画布直接子元素）；带 `drawable` 的元素捕获其子树，但不含同样带 `drawable` 的嵌套后代。
  3. 用 `ResizeObserver` 对齐设备像素：优先 `{ box: "device-pixel-content-box" }` 并读取 `devicePixelContentBoxSize`，不支持时用 `contentRect * devicePixelRatio`（先检测 `ResizeObserverEntry.prototype` 是否含 `devicePixelContentBoxSize`）。
  4. 在 `canvas.onpaint` 中绘制；需要重绘时调 `canvas.requestPaint()`；用 `event.changedElements` 判断是否真有变化再重绘或重传纹理；`requestAnimationFrame` 循环里也要调 `requestPaint()`。
  5. 2D：`ctx.reset()` 后 `ctx.drawElementImage(el, x, y)`，从元素边框盒、变换前开始绘制，浏览器自动同步命中测试与读屏焦点框；同一元素多次绘制时传 `{ preserveElementGeometry: true }` 并手动 `updateElementGeometry()`。
  6. WebGL/WebGPU：见后面各节。
- **取代的老写法**：`html2canvas` 类库重建 DOM 外观；在 canvas 上手画文字再另放隐藏 DOM 供读屏。
- **降级/兼容**：【实验性·默认不用】（Chrome/Edge 157；Firefox 与 Safari 无）。可交互 HTML 的降级是用 CSS 把 HTML 叠放在画布之上；也可用 polyfill（引入 `three-html-render` 的 polyfill，调用 `installHtmlInCanvasPolyfill()`）。
- **坑点**：
  - 不支持跨源内容。
  - 不要在 `onpaint` 里创建 `ResizeObserver`（泄漏）。
  - 元素尚无绘制记录时 `captureElementImage()` 会抛错：捕获后调 `requestPaint()`，等下一次 `paint` 事件重试。

### 对 HTML 应用 WebGL 着色器（`texElementSubImage2D`、`captureElementImage()`）
- **场景信号**：「按钮/输入框/富文本加涟漪扭曲、调色、光照」「HTML 当纹理做片元/顶点着色」。
- **现代做法**（在通用接入基础上，WebGL 2 上下文）：
  1. 纹理尺寸取 `canvas.captureElementImage(el)` 的 `width/height`（画布网格像素），用 `Math.ceil()` 取整，用完 `close()`。
  2. 首次或尺寸变化时用 `gl.texImage2D(..., RGBA8, w, h, 0, RGBA, UNSIGNED_BYTE, null)` 预分配（可变存储）；设 `TEXTURE_MIN_FILTER = LINEAR`；尺寸没变不要重分配（重分配会清空纹理）。
  3. 在 `onpaint` 中 `gl.texElementSubImage2D(TEXTURE_2D, 0, 0, 0, el, { width, height })`，配置里的宽高让拷贝铺满已分配纹理，不受画布缩放影响。
  4. 同步几何：计算 `DOMMatrix` = 视口变换 × MVP × 归一化。归一化把像素缩放到单位方块并翻转 Y（CSS 向下、WebGL 向上）；视口变换把 -1..1 的裁剪空间映射回画布 CSS 像素并再翻转 Y；透视除法由浏览器完成。
  5. 调 `canvas.updateElementGeometry(el, { canvasTransform })`，使点击、选中文字和读屏焦点框落在渲染像素上。
- **取代的老写法**：把 HTML 先栅格化成图片再上传；给 3D 对象做射线拾取转发事件。
- **最小示例**：
```js
const s=new DOMMatrix().translate(cw/2,ch/2).scale(cw/2,-ch/2,ch/2)
  .multiply(new DOMMatrix(Array.from(mvp)))
  .multiply(new DOMMatrix().scale(1/w,-1/h,1/h).translate(-w/2,-h/2));
canvas.updateElementGeometry(el,{canvasTransform:s});
```
- **降级/兼容**：同通用接入，【实验性·默认不用】。
- **坑点**：
  - 不要用不可变的 `texStorage2D()`，元素尺寸变化后无法重设。
  - 每次 `updateElementGeometry()` 会把元素提到命中测试顺序顶部；传 `{ preserveHitTestOrder: true }` 保持原位。
  - 隐藏元素时用 `canvas.clearElementGeometry(el)` 移出命中测试；只绘制元素局部时可传 `{ canvasClip }`（坐标系同 `canvasTransform`）限制可点击区域。

### 将 HTML 导出为图片或视频（`drawElementImage`、`toBlob()`、`captureStream()`）
- **场景信号**：「把仪表盘/带样式文档导出成 PNG」「录制带 HTML 的视频」。
- **现代做法**：按通用接入渲染后，直接用画布自带的 `toDataURL()`、`toBlob()`、`captureStream()` 导出，结果包含渲染出来的 HTML。
  - 2D：`drawElementImage`；WebGL：`texImage2D` 预分配 + `texElementSubImage2D`；WebGPU：`device.queue.drawElementImageToTexture({ source: el }, { texture, size })`。
  - WebGPU 纹理用途必须含 `COPY_DST | RENDER_ATTACHMENT`（采样再加 `TEXTURE_BINDING`），用途不对只会报验证错误而不是抛异常；传 `size` 才会缩放铺满，不传则较大的元素被裁切；纹理不能改尺寸，尺寸变化要销毁重建并重建引用它的 bind group。
  - 3D 场景需同步几何；2D 自动同步。
  - `ResizeObserver` 回调里改完画布尺寸后调 `canvas.requestPaint()`。
- **取代的老写法**：`html2canvas`、`dom-to-image` 一类逐节点解析 CSS 的库（昂贵、易错、对新式布局支持差）。
- **降级/兼容**：【实验性·默认不用】。降级用 `html2canvas`、`dom-to-image`、`snapdom` 导出；逐帧捕获 HTML 交互（如串流）可用 `rrweb` 记录 DOM 变更；或明确提示当前浏览器不支持 HTML 媒体导出。
- **坑点**：导出前确认已有绘制记录（已触发过 `paint`），否则导出的是空画布。

### 向浏览器功能暴露画布内容（读屏、查找、翻译、打印）
- **场景信号**：「canvas 里的文字要能被屏幕阅读器、页内查找、翻译、索引识别」。
- **现代做法**：
  - 按通用接入把真实 DOM 放进 `content="drawable"` 的画布，这些元素本身进入 DOM 与无障碍树。
  - 2D 用 `drawElementImage` 自动对齐命中与焦点框；WebGL/WebGPU 必须自己调用 `updateElementGeometry`，未更新几何的 `drawable` 元素仍在无障碍树里，但没有位置信息，所以点击、选中文字与读屏焦点框都会错位。
  - 二维/三维示例结构相同：画布内放 `<div drawable>`，`onpaint` 里绘制，再同步几何。
- **取代的老写法**：canvas 上手绘文字，再另放屏幕外隐藏 DOM 或 `aria-label` 做替身。
- **降级/兼容**：【实验性·默认不用】；降级为 CSS 把 HTML 叠在画布上，或 polyfill。
- **坑点**：WebGPU 与 WebGL 的纹理更新规则见上两节；不要忘记 `drawable` 要加在每个要绘制的元素上，包括直接子元素。

### 3D 场景中的可交互 HTML（Three.js `HTMLTexture`、`InteractionManager`）
- **场景信号**：「3D 立方体表面放可点击按钮/可选文字」「WebGL 场景里嵌入表单」。
- **现代做法**：
  - 原生 WebGL/WebGPU：同前两节，渲染到纹理 + 每帧计算 MVP 并 `updateElementGeometry`，用户直接点到真实 DOM，无需射线拾取与自定义事件。
  - Three.js：先特征检测；创建几何与材质；`material.map = new THREE.HTMLTexture(element)`（渲染器会把元素加入画布并设置所需属性）；然后 `const interactions = new InteractionManager(); interactions.connect(renderer, camera); interactions.add(mesh);`，并在动画循环里先 `interactions.update()` 再 `renderer.render(scene, camera)`，元素才会随网格对齐并接收输入（`InteractionManager` 从 three 的 addons 交互模块导入）。
- **取代的老写法**：CSS3DRenderer 叠层、射线拾取后手动派发事件。
- **降级/兼容**：【实验性·默认不用】；可交互内容降级为 CSS 叠放，或使用 polyfill。
- **坑点**：Three.js 路径漏掉 `interactions.update()` 时，纹理能显示但元素收不到输入。
