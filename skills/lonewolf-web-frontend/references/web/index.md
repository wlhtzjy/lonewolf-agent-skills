# 分卷索引

先按情境信号定领域，再按小节名选分卷；只读命中分卷里命中的 `###` 小节。

## 无障碍·UX·隐私·PWA·Wasm
信号：无障碍总则、错误播报、跟随系统字号、隐私实践、PWA 安装与迁移、WebAssembly 编译
- `references/web/accessibility-ux-misc-a11y.md`：无障碍编码总则 · 表单错误的无障碍播报 · CSS 生成内容的替代文本 · 跟随系统文字缩放
- `references/web/accessibility-ux-misc-ux-privacy.md`：内容优先与降噪 · 多形态设备适配 · 自然交互 · Web 隐私实践
- `references/web/accessibility-ux-misc-pwa-wasm.md`：安装 Web 应用 · 迁移已安装应用的源 · C/C++ 编译为 WebAssembly

## 内置 AI·WebMCP
信号：浏览器内置翻译、摘要、语言检测、本地语言模型；给页面暴露代理工具（WebMCP）
- `references/web/built-in-ai-webmcp-apis.md`：语言检测 · 语言模型基础 · 语言模型会话与工程实践 · 摘要 · 翻译
- `references/web/built-in-ai-webmcp-webmcp.md`：WebMCP 总览 · 声明式表单工具 · 命令式 JS 工具

## CSS 布局与条件
信号：容器查询、`:has()`、内在尺寸动画、`@supports`、布局选型、兄弟序号样式、独立变换
- `references/web/css-sizing-has.md`：向内在尺寸做动画 · 对内在尺寸做数学运算 · 按 at-rule 是否受支持有条件地应用样式 · 用 :has() 按子元素状态给容器换样式 · 按内容有无切换组件布局
- `references/web/css-layout.md`：布局模式选型与布局细则 · CSS 架构总则 · 设计令牌响应式变化 · 按兄弟序号与总数计算样式 · 容器单位流式缩放 · 独立变换属性 · 精细溢出裁剪
- `references/web/css-responsive.md`：用 CSS 函数消除重复 · 响应式设计总则 · 选择器与 at-rule 条件的组合 · 尺寸感知组件 · 校验失败时给整个表单组着色 · 按使用场景切换组件变体

## 表单
信号：表单校验时机、自动填充（地址/支付/登录/注册）、短信验证码、开关、滑块、可定制下拉、输入框自适应
- `references/web/forms-validation.md`：表单通用规范 · 校验时机矩阵 · 必填字段反馈 · 下拉必选的交互后校验 · 交互后校验 · 回车提交对 IME 安全
- `references/web/forms-autofill.md`：地址表单自动填充 · 支付表单自动填充 · 登录表单 · 注册表单 · 自动填充高亮样式 · 短信验证码
- `references/web/forms-controls.md`：品牌色表单控件 · 品牌化下拉 · 下拉动画 · 网格布局下拉 · 富媒体下拉 · 范围滑块 · 开关 · 表单控件按内容自适应尺寸

## Web Components·HTML·JS·Temporal
信号：Web Components、Shadow DOM、表单关联元素、HTML 基础、现代 JS 内置能力、Temporal 日期时区与多历法
- `references/web/html-webcomponents-js-wc-basics.md`：无障碍 Web Components · 自定义元素 · 表单关联自定义元素 · Web Components 选型总览
- `references/web/html-webcomponents-js-wc-shadow.md`：自定义元素预渲染 · Shadow DOM、模板与插槽 · Web Components 样式
- `references/web/html-webcomponents-js-html-js.md`：HTML 基础规范与原生交互 · 现代 JavaScript 内置能力
- `references/web/html-webcomponents-js-temporal.md`：Temporal 时间差与时长格式化 · Temporal 无时区数据与局部日期 · Temporal 全球事件协调 · 高精度时间戳排序 · 多历法支持

## 性能
信号：LCP / INP / CLS、长任务拆分、`scheduler.yield`、图片/脚本/fetch 优先级、预加载下一页、懒加载、流式 HTML、遥测
- `references/web/performance-loading.md`：条件加载异步依赖 · 装饰性图片优化 · 后台请求降权 · 预加载下一页 · 音视频懒加载 · 图片优先级 · preload 优先级 · 脚本优先级 · 乱序 HTML 流式 · 性能通用基线清单 · 伪元素中的分辨率适配图
- `references/web/performance-responsiveness.md`：拆分长任务 · 延后渲染重内容 · 滚动结束再干重活 · 不可见时暂停后台工作 · SPA 视图缓存实现快速切换 · 无闪烁的客户端 A/B 测试 · 定位重脚本 · 定位 INP 成因 · 复杂布局里的交互隔离 · 按优先级调度任务
- `references/web/performance-telemetry.md`：分析事件防抖批量上报 · 计算页面总前台时长 · 检测页面是否在后台加载 · 全会话遥测 · 测量交互与软导航绘制

## 安全与身份
信号：Passkey 全流程、HTML 净化、Trusted Types、CSP 与出站白名单、子资源完整性、客户端加密与签名、本地网络访问、Origin 校验
- `references/web/security-crypto-network.md`：客户端加密 · 数字签名 · 本地网络访问
- `references/web/security-passkey.md`：Passkey 总览 · Passkey 注册 · Passkey 条件创建 · Passkey 登录 · 页内快速登录 · Passkey 重新验证 · Passkey 管理与 Signal 同步
- `references/web/security-content.md`：出站连接白名单 · 净化不可信 HTML · 外部子资源保护
- `references/web/security-hardening.md`：综合安全加固 · Trusted Types · Origin 比较与校验 · 邮箱所有权验证

## UI 原子
信号：响应式表格、提示框、吸顶页头、滚动进度、溢出提示、组件级明暗、图标体系
- `references/web/ui-atoms-theme-icons-text.md`：组件级明暗主题 · 图标体系 · 单行文本溢出
- `references/web/ui-atoms-scroll.md`：轮播滑块滚动特效 · 下拉显露 / 隐藏搜索栏 · 滚动位置感知浮动元素 · 滚动进度条 · 可滚动性暗示：阴影与渐隐 · 滚动收缩页头 · 吸顶状态感知页头
- `references/web/ui-atoms-positioned-table.md`：位置感知提示框 · 响应式表格 · 视口感知下拉面板

## 交互行为（一）
信号：进出场动画、顶层元素动画、跨文档转场、`command`/`commandfor`、拖拽、动态排序、兴趣触发提示、轻触关闭
- `references/web/ui-behaviors-1-animation.md`：锚点标签下划线 · 元素进出场动画 · 顶层元素进出场动画 · 兄弟元素错峰动画 · 文本范围高亮 · 指针揭示遮罩
- `references/web/ui-behaviors-1-transitions.md`：跨文档转场一致性 · 跨文档转场基础 · 方向性导航转场 · 动态排序 · 分组元素转场
- `references/web/ui-behaviors-1-commands-interest.md`：自定义按钮命令 · 声明式对话框与弹出层控制 · 兴趣触发动作预览 · 兴趣触发提示 · 对话框轻触关闭
- `references/web/ui-behaviors-1-drag-scroll.md`：二维平移 · 滚动吸附高亮 · 拖拽排序 · 浮层拖动

## 交互行为（二）
信号：视差、滚动驱动效果、弹簧缓动、模态关闭与防滚动、视图过渡、`moveBefore`、滚动吸附、可排序表格、滑动手势
- `references/web/ui-behaviors-2-motion.md`：动效通则与动画事件 · 视差滚动 · 物理感缓动：弹簧与弹跳 · 元素进出视口效果 · 滚动叙事
- `references/web/ui-behaviors-2-dom-modal-vt.md`：无状态丢失地移动 DOM · 保持顶层 UI 不关闭地重挂载 · 模态框的平台关闭请求 · 阻止模态框下页面滚动 · 同文档共享元素过渡 · 组件作用域视图过渡 · 可搜索的隐藏内容 · 可排序表格
- `references/web/ui-behaviors-2-scroll-gesture.md`：程序化滚动完成后再触发效果 · 吸附实时反馈 · 吸附状态同步：目录高亮 · 加载时的初始滚动目标 · 空间方向导航 · 滑动删除 · 滑动展开

## UI 组件
信号：手风琴、菜单栏、面包屑、卡片、轮播、上下文菜单、复制按钮、深色切换、对话框、抽屉、Toast、进度、标签页、工具栏
先读 `references/web/ui-components-conventions.md`（Popover / Invoker / 锚点定位降级、动效与事件捕获通用约定）。
- `references/web/ui-components-disclosure.md`：手风琴 · 卡片 · 轮播
- `references/web/ui-components-menus.md`：应用菜单栏 · 上下文菜单 · 弹出菜单
- `references/web/ui-components-navigation.md`：面包屑 · 响应式站点导航栏 · 导航抽屉
- `references/web/ui-components-overlays.md`：对话框 · 悬浮预览卡 · 功能导览提示 · 持久 Toast 通知
- `references/web/ui-components-controls-theme.md`：复选框样式 · 复制按钮 · 深色模式切换
- `references/web/ui-components-progress.md`：环形进度 · 条形进度 · 加载转圈
- `references/web/ui-components-drilldown.md`：滚动联动高亮 · 栈式下钻
- `references/web/ui-components-tabs-toolbar.md`：标签页 · 工具栏

## 视觉设计
信号：滚动条样式、颜色空间与对比、强制颜色、深色模式、文字换行与对齐、字体回退、遮罩与镂空、HTML-in-Canvas
- `references/web/visual-design-color.md`：高对比度偏好下的滚动条 · 自定义滚动条颜色与粗细 · 浏览器原生 UI 主题化 · 无障碍颜色与强制颜色模式 · 按背景自动选文字色 · 深色模式
- `references/web/visual-design-typography.md`：文字装饰线 · 等宽文字行海报排版 · 文字换行与可读性 · 精确文字对齐 · 字体回退视觉稳定 · 混合字体视觉一致 · 排版通则
- `references/web/visual-design-effects-masks.md`：视觉效果：阴影、混合、渐变插值与 CSS 图案 · 复杂自由形状遮罩 · 形状镂空与缺口 · 纹理遮罩 · 内容截断渐隐与付费墙模糊
- `references/web/visual-design-html-in-canvas.md`：HTML-in-Canvas 通用接入 · 对 HTML 应用 WebGL 着色器 · 将 HTML 导出为图片或视频 · 向浏览器功能暴露画布内容 · 3D 场景中的可交互 HTML
