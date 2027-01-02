# 无障碍、用户体验与杂项（隐私 / PWA / Wasm）参考·PWA 安装、源迁移与 WebAssembly

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：安装 Web 应用 · 迁移已安装应用的源 · C/C++ 编译为 WebAssembly

---

### 安装 Web 应用（`<install>` / `navigator.install()`）
- **场景信号**：「加一个安装按钮」「应用目录里安装另一个 PWA」「自定义安装 UI」。
- **现代做法**：
  - 选型：想要浏览器自带、受信任的按钮且无需 JS，用 `<install>`（但外观受限、每页数量受反滥用上限）；需完全自定义或应用目录很大时用 `navigator.install()`（需 HTTPS；首次会弹 `web-app-installation` 权限提示再弹确认框）。
  - 前提：文档链接 `<link rel="manifest">`，清单显式声明与文档同源的稳定 `id`，含 `name`、`start_url`、`display`、图标。安装其他应用时：清单 URL 需 HTTPS、无凭据、无重定向、返回 JSON MIME，且与其 `start_url` 同源。
  - `<install>`：无属性即安装当前应用；装其他应用写 `manifest="…"`；若目标清单没有 `id`，必须补 `manifestid`（绝对或相对均可，需与清单处理后的 ID 一致）。清单无 `id` 时的回退 ID = `start_url` 相对于清单 URL 解析、去掉片段但保留查询串。用 `installresult` 事件的 `event.result` 处理：`success`（已安装，或已安装应用被用户批准打开，二者无法区分）、`aborted`、`invalid-data`。
  - `navigator.install()`：必须在点击处理函数里直接调用，延迟会失去瞬时用户激活；可传 `{manifest, manifestId}`。按钮默认 `hidden`，检测到 `typeof Navigator.prototype.install === "function"` 才显示；进行中用 `aria-disabled` 而不是 `disabled`（避免焦点丢失）。
  - 错误：`AbortError`（用户取消、权限拒绝、环境不支持、并发安装、安装过程中发生导航）视为正常选择，保留按钮可重试；`DataError`（清单缺失/不可达/重定向/非 JSON/缺必填字段/`start_url` 不同源/缺 `id` 且没给 `manifestId`/不匹配）；`NotAllowedError`（无用户激活）；`TypeError`（`manifest` 缺失或无法解析）；`InvalidStateError`（分离文档、子框架、fenced frame）；`SecurityError`（`web-app-installation` 权限策略被禁或文档被沙箱）。
- **取代的老写法**：只靠 `beforeinstallprompt`、自绘仿浏览器样式的安装按钮。
- **最小示例**：
```html
<install></install>
<install manifest="https://app.example/manifest.webmanifest"
         manifestid="https://app.example/"></install>
```
```js
btn.addEventListener("click", async () => {
  try { await navigator.install(); } catch (e) { if (e.name !== "AbortError") console.error(e); }
});
```
- **降级/兼容**：`<install>` 与 `navigator.install()`【实验性·默认不用】，主流浏览器尚未原生支持。`<install>` 内部子内容仅在不支持时渲染，可放安装帮助页链接，或留空。`beforeinstallprompt`【实验性·默认不用】（仅 Chrome/Edge）：捕获并 `preventDefault()`，保存事件，此时才显示自定义按钮；该事件一次性，先取出并清空再 `prompt()`，再等 `userChoice`；它只能安装当前应用。web app manifest 在 Firefox 不支持，核心功能不能依赖安装。两种机制都不可用时隐藏按钮，不要放永远可见的假按钮，也不要写没有维护的浏览器专属步骤说明。
- **坑点**：不得模仿、覆盖或变形浏览器自带的 `<install>` 控件；优先用 `navigator.install()`，两者同时可用时不要重复显示按钮。

### 迁移已安装应用的源（`migrate_from` / `migrate_to`）
- **场景信号**：「PWA 换域名」「旧应用自动迁到新地址，不要用户重装」。
- **现代做法**：
  - 新旧源必须 same-site（同一可注册域，如 `app.example.com` → `new.example.com`，或同域不同路径）；不同可注册域（`.com` → `.org`）不允许。
  - 新应用清单必须有 `id`，并加 `migrate_from: [{ "id": "<旧应用 id>" }]`。
  - 旧源在 `/.well-known/web-app-origin-association` 放 JSON，以新应用 `id` 为键设 `{"allow_migration": true}` 作授权，防止源被劫持。
  - 可选：旧清单加 `migrate_to: { id, install_url }`，让浏览器无需等用户访问新站就能发现迁移。
  - 可选：新清单的 `migrate_from` 项加 `"behavior": "force"` 强制迁移。
- **取代的老写法**：让用户手动卸载再安装；靠页面提示换域名。
- **最小示例**：
```json
{ "id": "/demo.html", "start_url": "/demo.html",
  "migrate_from": [{ "id": "https://old-app.example.com/" }] }
```
- **降级/兼容**：【实验性·默认不用】（仅 Chrome/Edge 149）。不支持的浏览器里用户仍留在旧安装，应在旧源显示横幅引导到新站；旧应用不会被自动卸载，设置也不会迁移。
- **坑点**：只迁移安装本身（快捷方式、图标）。LocalStorage、IndexedDB、Cookie 与通知/定位等权限均绑定源，不会迁移，需另行用跨源消息或服务端同步；`force` 不会静默删除旧应用，而是让用户在「更新」和「移除」之间二选一。

### C/C++ 编译为 WebAssembly（`emcc` / `em++`）
- **场景信号**：「把 C++ 库编到浏览器」「Wasm 渲染/物理/解析」「emscripten 参数怎么配」。
- **现代做法**：
  - 链接推荐：`-sSTRICT -sEXPORT_ES6 -sENVIRONMENT=web`（仅 Worker 用 `worker`，两者都用 `web,worker`）`-sALLOW_MEMORY_GROWTH -Werror -Wall`；`-sEXPORT_ES6` 已隐含 `-sMODULARIZE`。
  - 发布：`-O3`（求速度）或 `-Os/-Oz`（求体积），编译和链接两步都带 `-flto`；不带 `-g`、`-sASSERTIONS`；链接加 `--closure=1`（外部打包器已压缩则省略）。调试：`-g`（链接可用 `-gline-tables-only` 或 `-gsource-map`）+ `-sASSERTIONS`，不带优化和 `-flto`。
  - 命令行风格：不写默认开启的 `-sWASM`；布尔项省略 `=1`；用 `-pthread`、`-m64` 代替 `-sUSE_PTHREADS`、`-sMEMORY64`；列表用逗号分隔而非 JSON 数组（`-sEXPORTED_FUNCTIONS=_render,_malloc,_free`）；列表很长用 `@文件`；多文件项目先 `em++ -c` 生成 `.o` 再链接；把编译接入 `package.json` 的 `build` 脚本。
  - 边界效率：不要每像素/每采样/每顶点跨一次边界，入口设计成一次处理整块缓冲：`_malloc` 一块、一次调用、读出后 `slice()` 并 `_free`（放进 `finally`）。
  - 不阻塞主线程：耗时超过数毫秒的调用放进 module Worker（`new Worker(new URL('./worker.js', import.meta.url), {type:'module'})`），用可转移的 `ArrayBuffer` 回传；或用 `-pthread`；或按帧 `emscripten_set_main_loop`；同步 C/C++ 需等待异步 JS 时用 `-sJSPI`/`-sASYNCIFY`。
  - 第三方库：CMake 用 `emcmake cmake ..` + `emmake make`；Autoconf 用 `emconfigure ./configure --host=wasm32-unknown-emscripten --disable-shared`。
  - 尽量静态链接（`.a`），避免 `-sMAIN_MODULE/-sSIDE_MODULE`，除非确需运行时插件。
- **取代的老写法**：`-sWASM=1`、`-sSTRICT=1`、`-sUSE_PTHREADS`、JSON 数组形式的导出列表、单次巨型编译命令、主线程同步重计算。
- **最小示例**：
```bash
em++ -c renderer.cpp -o renderer.o -O3 -flto -Werror -Wall
em++ renderer.o -o renderer.js -O3 -flto -sSTRICT -sEXPORT_ES6 \
  -sENVIRONMENT=worker -sALLOW_MEMORY_GROWTH \
  -sEXPORTED_FUNCTIONS=_render_frame,_malloc,_free -sEXPORTED_RUNTIME_METHODS=HEAPU8
```
- **降级/兼容**：【广泛可用】Wasm 本身；`-pthread` 依赖 `SharedArrayBuffer`，需页面跨源隔离（`Cross-Origin-Opener-Policy: same-origin` 与 `Cross-Origin-Embedder-Policy: require-corp`），不具备时回退到单 Worker。
- **坑点**：启用 `-sALLOW_MEMORY_GROWTH` 后内存增长会使旧 `ArrayBuffer` 分离，调用之后必须重新读取 `wasm.HEAPU8`，不要缓存旧视图；默认栈仅 64 KB，深递归（递归光追、树遍历）会越界破坏线性内存，需改迭代或加大 `-sSTACK_SIZE=1MB`；调试用的 `-sASSERTIONS` 能提前暴露越界访问、缺失导出与 ABI 不匹配，发布前去掉；务必在真实浏览器里确认控制台无警告。

### display-mode：已安装应用的界面补位

PWA 以 standalone 启动时没有浏览器界面（无地址栏、无后退按钮），用 `@media (display-mode: standalone)` 检测并补回自备导航与返回入口；普通浏览器标签页里不重复显示。fullscreen / minimal-ui / browser 四值按需区分。兼容断言截至 2026-12-24。
