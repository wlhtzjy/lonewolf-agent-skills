# 浏览器内置 AI 与 WebMCP·内置 AI：语言检测、语言模型、摘要、翻译

> 兼容断言截至 2026-12-03，以 MDN Baseline 与浏览器官方文档当期状态为准；发布前复核目标环境。

覆盖：语言检测 · 语言模型基础 · 语言模型会话与工程实践 · 摘要 · 翻译

## 通用前提（内置 AI 各 API 共享）
- 设备门槛：桌面端（Windows 10/11、macOS 13+、Linux、Chromebook Plus），空闲磁盘 22 GB（低于 10 GB 时模型会被清除），16 GB 内存、4+ 核 CPU；用 GPU 时显存 4 GB+（音频输入必须）。仅首次下载模型需联网；移动端不支持。
- 凡 `availability()` 为 `'downloadable'` / `'downloading'`，`create()` 会触发下载，**必须在用户手势（点击）回调里调用**，否则 `NotAllowedError`。`'unavailable'` 不要调用 `create()`。
- 以上 API 均**不能在 Web Worker 中使用**；跨域 iframe 需在 `<iframe allow="...">` 里显式授权（见各节）。
- 不要使用已废弃的 `window.ai.*` 命名空间。

---

### 语言检测（`LanguageDetector`）
- **场景信号**：“先识别用户输入是什么语言再翻译”“给内容自动标 `lang`”“按输入语言切换界面”“不想调云端检测接口”。
- **现代做法**：
  1. 遇到检测需求先 `await LanguageDetector.availability()`，非 `'unavailable'` 才继续。
  2. 在按钮点击里 `LanguageDetector.create({ monitor(m){ m.addEventListener('downloadprogress', e => …e.loaded) } })`。
  3. `await detector.detect(text)` 返回按置信度排序的数组，元素含 `detectedLanguage`（BCP 47）与 `confidence`（0–1）。
  4. 把结果写到对应元素的 `lang` 属性，供读屏正确发音。
- **取代的老写法**：为检测语言引入体积较大的第三方检测库，或每次都请求服务端。
- **最小示例**：
```js
if ('LanguageDetector' in self && await LanguageDetector.availability() !== 'unavailable') {
  btn.onclick = async () => {
    const d = await LanguageDetector.create();
    const [top] = await d.detect(text);
    el.lang = top.detectedLanguage;
  };
}
```
- **降级/兼容**：【新近可用】仅 Chromium 系（Chrome 138+、Edge 148+），Firefox/Safari 无。`'LanguageDetector' in self` 检测；不支持时回退到服务端/云端检测接口，或禁用相关按钮并给出说明，不得抛未处理异常。
- **坑点**：极短文本/单词准确率骤降，应设最小长度或结合置信度阈值；跨域 iframe 需 `allow="language-detector"`。

---

### 语言模型基础（`LanguageModel`，即 Prompt API）
- **场景信号**：“在浏览器本地跑大模型”“离线聊天/改写/分类”“不想付服务端推理费”“让用户数据不出设备”“传图片/音频问模型”。
- **现代做法**：
  1. `await LanguageModel.availability()`；`'available'` 直接 `create()`；`'downloadable'/'downloading'` 把 `create()` 放进点击回调。
  2. 下载进度用带可访问名称的 `<progress max="1">` 展示（不只是 console），完成后在 polite 实时区域播报；若触发按钮随后被隐藏，把焦点移到带 `tabindex="-1"` 的状态文本。
  3. 短输出用 `prompt()`，长输出用 `promptStreaming()` 并自行拼接各块（每块是独立片段，不是累计值）。
  4. 输出容器在页面加载时就存在并设 `aria-live="polite"`，流式期间设 `aria-busy="true"`，结束置回 false；流式期间不要移动焦点。
  5. 输出语言与页面不同，给输出元素设 `lang`（取自 `expectedOutputs` 声明的语言）。
  6. 多模态：创建时声明 `expectedInputs: [{type:'text'},{type:'image'}]`，提示用 `{role:'user', content:[{type:'text', value}, {type:'image', value: canvas/img/视频帧}]}`。
- **取代的老写法**：把模型输出直接 `innerHTML =`；每次对话都走云端；把系统指令塞进首条 `prompt()`。
- **最小示例**：
```js
const s = await LanguageModel.create({ expectedOutputs:[{type:'text', languages:['en']}] });
outEl.setAttribute('aria-busy','true');
try { for await (const c of s.promptStreaming(q)) outEl.append(c); }
finally { outEl.setAttribute('aria-busy','false'); }
```
- **降级/兼容**：【新近可用·仅 Chrome 148 桌面】Edge/Firefox/Safari 不支持。`'LanguageModel' in self` 检测；回退为服务端/云端大模型接口，或本地 Transformers.js 之类的端侧推理；否则隐藏功能入口。
- **坑点**：模型输出一律不可信，只能 `textContent`/`append(文本)`，需要有限 HTML 时用 Sanitizer API 或 DOMPurify，且要对**合并后的完整输出**消毒（恶意片段可能跨块拆分）；iframe 需 `allow="language-model"`；`create()`、`prompt*()`、`JSON.parse()` 都可能失败，需 try/catch 并在实时区域给出通俗错误；用户主动停止产生的 `AbortError` 属正常，不当错误显示。

---

### 语言模型会话与工程实践（`LanguageModel` 进阶：clone / responseConstraint / destroy）
- **场景信号**：“多轮对话要记住上下文”“同一个角色设定开多个并行任务”“要模型只返回 JSON”“响应太慢/首字延迟高”“内存占用大”“恢复上次聊天”“允许用户中止生成”。
- **现代做法**：
  - **预热**：一旦明确用户有意使用（进入相关页面、悬停/操作周边 UI），就提前 `create()`，不要等点“生成”再创建；`initialPrompts` 只能在创建时给，所以备齐再 create。
  - **系统指令**放 `initialPrompts: [{role:'system', content}]`，不要放进首次 `prompt()`。
  - **重复任务**：先建一个只含系统指令的基座会话，每个新任务 `clone()`；克隆体任务结束立即 `destroy()`，基座在不再克隆后销毁。无关任务不要复用同一会话，也不要克隆已带多余历史的会话。
  - **结构化输出**：`session.prompt(text, { responseConstraint: schema })`，`schema` 传普通对象（不要 `JSON.stringify`），再 `JSON.parse` 结果；不要只靠“只输出 JSON”的自然语言要求。
  - **预填**：最后一条 `{role:'assistant', content:'```json\n', prefix:true}` 可引导格式。
  - **上下文配额**：用 `session.contextUsage` / `session.contextWindow` 监控；溢出时最早的消息（系统提示除外）被丢弃。
  - **恢复历史**：把存档的 `{role, content}` 数组作为 `initialPrompts` 重建；`JSON.parse(localStorage.getItem(k) || '[]')`。
  - **中止**：`AbortController` 的 `signal` 传给 `prompt()`/`promptStreaming()`，**不是**传给 `create()`；停止按钮若被隐藏，把焦点还给发起生成的控件。
  - **输入精简**：只传任务必需内容，去掉 HTML 标签、元数据；大数据给概览+少量相关条目。
  - **缓存**：对重复输入用 `sessionStorage`/`IndexedDB` 缓存，键先 trim+小写，图片等大输入用哈希作键，设保守 TTL，并允许用户重新生成。
  - **体验**：长内容流式；短内容（如替代文本）非流式更利落；结果即时到达时可人为延迟 1–2 秒并配合动画；提供撤销/历史步进，不覆盖用户原稿，用户始终是最终编辑者；流式渲染用流式 Markdown 解析器而非每块 `innerHTML`；动画需尊重减少动态偏好。
- **取代的老写法**：反复用相同系统指令 `create()`；让模型“尽量只输出 JSON”再正则抠取；常驻多个大会话。
- **最小示例**：
```js
const base = await LanguageModel.create({ initialPrompts:[{role:'system', content:'简洁回答'}] });
const t = await base.clone();
const r = JSON.parse(await t.prompt(q, { responseConstraint: schema }));
t.destroy();
```
- **降级/兼容**：同“语言模型基础”【新近可用·仅 Chrome 148】。
- **坑点**：不要在 schema 里用 `maxLength` 之类硬性字数上限——模型超限时可能改用外语或 emoji 高密度压缩而输出失真，应自然生成后在客户端截断；`localStorage` 未加密且持久，聊天记录可能含个人信息，存之前评估隐私；克隆体继承父会话的全部历史。

---

### 摘要（`Summarizer`）
- **场景信号**：“给文章生成要点/摘要/标题/导语”“一键 TL;DR”“长文本本地压缩”。
- **现代做法**：
  1. 先定好 `options`，**同一个对象**同时传给 `Summarizer.availability(options)` 和 `Summarizer.create(options)`。
  2. 参数：`type`（`key-points`/`tldr`/`teaser`/`headline`）、`format`（`markdown`/`plain-text`）、`length`（`short`/`medium`/`long`）、`preference`（`auto`/`speed`/`capability`）、`sharedContext`（整体背景）。
  3. 必须提供 `monitor(m)` 监听 `downloadprogress`；`downloadable/downloading` 时放进点击回调（可用 `navigator.userActivation.isActive` 判断）。
  4. 一次性用 `summarize(text, { context })`，需要即时反馈用 `summarizeStreaming(text)`。
  5. 多语言：`expectedInputLanguages: ['en','ja']`、`outputLanguage: 'es'`；输出语言不同于页面语言时，摘要容器必须设 `lang` 为同一 BCP 47 代码。
- **取代的老写法**：服务端摘要接口、`window.ai.summarizer`。
- **最小示例**：
```js
const opts = { type:'key-points', format:'plain-text', length:'medium' };
if ('Summarizer' in self && await Summarizer.availability(opts) === 'available') {
  const s = await Summarizer.create(opts);
  out.textContent = await s.summarize(article.innerText);
}
```
- **降级/兼容**：【新近可用】Chrome 138+、Edge 138+，Firefox/Safari 无。回退：云端摘要接口；或禁用/隐藏按钮并提示；或社区 polyfill（会把请求转发到远端，**失去本地隐私保证并产生调用费用**，需告知用户）。
- **坑点**：`availability` 与 `create` 的选项不一致会得到不准确的可用性；iframe 需 `allow="summarizer"`；`downloadprogress` 的 `e.loaded` 为 0–1 比例。

---

### 翻译（`Translator`）
- **场景信号**：“页面/评论/聊天内容就地翻译”“不想为临时内容付云翻译费”“中英互译按钮”。
- **现代做法**：
  1. 只用全局 `Translator`，不要检查 `window.ai.translator`。
  2. `const options = { sourceLanguage:'es', targetLanguage:'fr' }`，同一对象传给 `Translator.availability(options)` 与 `Translator.create(options)`。
  3. 状态：`'available'` 直接用；`'downloadable'` 需点击后 `create()`；`'downloading'` 点击后 `create()` 会接入当前下载；`'unavailable'`（语言对或设备不支持）走降级。
  4. 创建时附 `monitor` 展示下载进度；短文用 `translate(text)`，长文用 `translateStreaming(text)`。
  5. 翻译结果容器必须设 `lang` 为目标语言代码（如 `lang="es"`）。
- **取代的老写法**：为临时内容调云翻译 API；`window.ai.translator`。
- **最小示例**：
```js
const o = { sourceLanguage:'en', targetLanguage:'fr' };
if ('Translator' in self && await Translator.availability(o) !== 'unavailable') {
  btn.onclick = async () => { const t = await Translator.create(o); out.textContent = await t.translate(src); out.lang = 'fr'; };
}
```
- **降级/兼容**：【新近可用·仅桌面】Chrome 138+、Edge 148+，移动端/Firefox/Safari 无。回退：服务端/云端翻译，或禁用控件并提示，或 polyfill（同样会丧失本地隐私并产生费用）。
- **坑点**：语言以语言对为单位下载；支持码包含 ar、bg、bn、cs、da、de、el、en、es、fi、fr、he、hi、hr、hu、id、it、ja、kn、ko、lt、mr、nl、no、pl、pt、ro、ru、sk、sl、sv、ta、te、th、tr、uk、vi、zh、zh-Hant，不在表内的语言对直接按不可用处理；iframe 需 `allow="translator"`；检测源语言可配合 `LanguageDetector`。
