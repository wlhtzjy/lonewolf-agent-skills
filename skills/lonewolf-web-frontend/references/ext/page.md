# 页面注入与代码执行

> 何时读：改页面 DOM、注入脚本 → 内容脚本与 DOM 操作、用户脚本、CSP 与沙箱执行；运行用户代码、报 CSP 拦截同读。

## 内容脚本与 DOM 操作（`content_scripts` / `scripting.executeScript`）
- **场景信号**："高亮网页上的文字""在页面上加按钮""抓取页面正文"。
- **现代做法**：
  - 固定站点用 manifest 静态声明；点击后才注入用 `scripting.executeScript`（`files` 或 `func` + `args`），配合 `activeTab` + `scripting` 可免主机权限。
  - 大量 DOM 修改按 20 个左右一批，`requestAnimationFrame` 内改样式，批间 `await scheduler.yield()`。
  - 动态页面（SPA/无限滚动）用 `MutationObserver`；找文本用 `TreeWalker`/`createNodeIterator`；复杂注入 UI 放 Shadow DOM；自有 class 加前缀。
  - 默认 `run_at: document_idle`。
- **取代的老写法**：对 `innerHTML` 做正则替换（会破坏事件监听）；一次性同步遍历几百节点。
- **最小示例**：
```js
for (let i = 0; i < els.length; i += 20) {
  await new Promise(r => requestAnimationFrame(() => {
    els.slice(i, i + 20).forEach(e => e.classList.add('myext-hit')); r();
  }));
  if (globalThis.scheduler?.yield) await scheduler.yield();
}
```
- **降级/兼容**：`scheduler.yield` 【新近可用】，必须先特性检测，缺失时直接跳过让出。
- **坑点**：内容脚本处于隔离世界——共享 DOM 不共享 JS 变量，不受页面 CSP 约束；`document_start` 时 DOM 尚未构建。

## 用户脚本（`chrome.userScripts`）
- **场景信号**："做类似油猴的脚本管理器""让用户自己写 JS 注入网页"。
- **现代做法**：
  - 仅用于**用户运行时提供**的代码；扩展自带代码用内容脚本，一次性执行已知代码用 `scripting.executeScript`。
  - manifest：`userScripts` 权限、覆盖目标站点的 `host_permissions`，建议 `minimum_chrome_version: "120"`。
  - 使用前必须检测可用性：`try { chrome.userScripts; return true } catch { return false }`，不可用时隐藏主界面并显示开启指引。
  - 注册：`register/update/getScripts/unregister`，注册前用 `getScripts({ ids })` 判断存在则 `update`，否则 `register`（重复 id 会抛错）；`js` 每项只能 `code` 与 `file` 二选一；`id` 不能以 `_` 开头。
  - 持久化：保存脚本时把完整配置写入 `chrome.storage.local`，在 `runtime.onInstalled` 的 `update` 原因下重新注册（扩展更新会清空已注册脚本）。
  - 消息：先 `await chrome.userScripts.configureWorld({ messaging: true })`，后台监听 `runtime.onUserScriptMessage`（长连接用 `onUserScriptConnect`），不是 `onMessage`。
  - 世界：默认 `USER_SCRIPT`（与页面 JS 隔离、不受页面 CSP 约束），仅需访问页面变量时才用 `MAIN`。
  - `configureWorld` 还可设 `csp`。
- **取代的老写法**：把用户代码塞进内容脚本或 `eval`。
- **降级/兼容**：开关要求——Chrome < 138 需开启开发者模式，≥ 138 需在扩展详情页打开"允许用户脚本"【新近可用】。`worldId` 多世界、`resetWorldConfiguration`、`getWorldConfigurations` 需 133+；一次性 `userScripts.execute({ target, js, world })` 需 135+，先 `typeof chrome.userScripts.execute === 'function'` 检测，不满足退回 register 方案。
- **坑点**：未启用时是"访问属性即抛错"而非返回 `undefined`；`execute` 结果按帧返回，逐项检查 `error`；`USER_SCRIPT` 世界默认没有 `chrome.runtime`。

## CSP 与沙箱执行（`sandbox.pages` / `srcdoc`）
- **场景信号**："做代码演练场""在扩展页里 eval 用户代码""报 SecurityError / CSP 拦截"。
- **现代做法**：
  - 扩展页面的 CSP 不可放宽，`eval`、`new Function`、字符串版 `setTimeout`、内联脚本、`javascript:` 全部被禁。
  - 要运行用户代码就三选一：①首选在 manifest 声明 `"sandbox": {"pages": [...]}`，用 iframe 加载并只通过 `postMessage` 通信，沙箱页内可 `eval`；②Blob URL 作为 iframe `src`，更新时 `revokeObjectURL` 旧地址；③`iframe.srcdoc`。
  - 外部库一律打包进扩展，不加载远程脚本。
- **取代的老写法**：`iframe.contentDocument.write(...)`、直接读沙箱 iframe 的 DOM、在普通扩展页 `eval`。
- **最小示例**：
```js
iframe.contentWindow.postMessage({ html, css, js }, '*');
// sandbox 页
addEventListener('message', e => { try { eval(e.data.js); } catch (err) { /* 显示 err.message */ } });
```
- **降级/兼容**：【广泛可用】。
- **坑点**：沙箱/Blob/srcdoc 内都拿不到 `chrome.*`，且与外层是跨源关系；内嵌 `<script>` 字符串里的结束标签要写成 `<\/script>`。
