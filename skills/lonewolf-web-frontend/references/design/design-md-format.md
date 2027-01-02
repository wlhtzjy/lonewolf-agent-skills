# 设计系统文件格式（DESIGN.md）

把一个品牌/产品的视觉身份写成一份自包含纯文本：人能读、模型能照着执行、跨会话不漂移。适合长期维护的页面、系列页、交接给他人或生成工具时用；一次性小页用设计计划四行即可，不必上全套。格式仍在演进（alpha 阶段），只取稳定子集，字段增删时以本文件口径为准，不追外部版本。

## 双层结构

- **令牌层（规范值）**：YAML 写死数值——颜色、字体、间距、圆角、动效、组件属性。冲突时以令牌为准。
- **散文层（应用语境）**：Markdown 正文讲为什么、怎么用。描述色名（如「午夜松绿」）对应系统令牌名（如 `primary`），散文负责语境，令牌负责数值。
- 令牌两种嵌入：文件头 front matter，或散文各节内交错的 ```yaml 块；可混用，多块合并成一棵令牌树。**每个顶层键全文档至多定义一次**，重复定义是错误。

## 令牌规则

- **引用**：`{path.to.token}` 点路径引用另一令牌。一般须指向原始值（如 `{colors.primary}`）；`components` 内可引复合值（如 `{typography.label-md}`）。
- **分组**：颜色/字体/圆角/间距可嵌套子映射（如 `light`/`dark`、`sm`/`md`/`lg`），内部 flatten 成点路径，嵌套别超过必要深度。扁平名与分组名撞车（如 `primary-light` 与 `primary.light` 生成同一 CSS 变量）必须改名，校验应报错。
- **明暗主题**：品牌语义角色（primary、on-primary、error）放顶层；随模式变的 surface / on-surface 等分 `light`、`dark` 子映射。
- **响应式令牌**：字体、间距可按断点分组（sm/md/lg/xl），与断点无关的值留顶层。
- **颜色**：接受 hex、rgb/hsl、oklch/lab、`color-mix()` 等 CSS 颜色；做对比度检查时内部转 sRGB 算 WCAG 比值，展示与导出保留原格式。推荐默认 hex，工具兼容最好。
- **动效令牌**：按用途命名（state-change / surface-enter / surface-exit），含 duration（ms）、delay、timingFunction。编排：进入减速、离开加速、驻留对称曲线；小改快于大改；**什么故意不动也要写明**。交互过渡数值门见 `process.md` 量化反模板门。
- **字体层级分工**：系统层可备 9–15 级语义命名全集（display/headline/body/label/caption × small/medium/large），供多页面取用；**单页实际用量**另有上限（正文 ≤3 档，见量化门）。全集是库存，用量门是单页纪律，两者不冲突。
- **省略声明**：故意不写的节用 `omitted` 列出，可带理由（如「品牌手册规定无圆角」），抑制缺节警告，也让读者知道是决定不是遗漏。

## 十节固定顺序

出现的节按此序排列，缺节可省（或用 omitted 声明）：

1. Overview（品牌与风格：性格、受众、情绪目标）
2. Colors（调色板与语义角色；至少定义 primary）
3. Typography（字族、阶梯、字重、行高、字距）
4. Layout（栅格、间距基数、页面边距、断点）
5. Elevation（层级手段；扁平设计也要写明替代手段：边框/色对比）
6. Shapes（形状语言命名+数值，如「建筑式锐利+4px」）
7. Motion（动效令牌与编排）
8. Voice（文案语气：2–3 个形容词及排除项、大小写统一、术语表正名+禁用同义词、按钮动词短语、空/加载/错误文案、数字日期单位格式）
9. Components（组件令牌与变体）
10. Do's and Don'ts（护栏，如主色只给每屏最重要动作、圆角锐角不混用、单屏 ≤2 字重）

## 组件写法

- 变体用并列键命名：`button-primary`、`button-primary-hover`、`button-primary-active`，取用方自行挑选状态。
- 属性令牌表：backgroundColor / textColor / typography / rounded / padding / size / height / width，值可为字面量或令牌引用。
- 组件贴纸册：`components/` 下每组件一个 HTML 文件，含 `<!-- COMPONENT: name -->` 标记；用某组件前先读它的文件，不凭记忆重造。

## 外部引用

- 散文里行内代码段整段匹配 `@路径#片段` 才算引用（路径用 `/`、无空格、带扩展名）；`@media`、`@font-face` 这类无扩展名的不是引用。
- 片段含义按目标类型：Markdown 目标=标题 slug；HTML 目标=元素 id 或 COMPONENT 标记名；不认识的片段忽略、用全文件，不算断链。
- 所有引用以 DESIGN.md 所在目录为基准解析，不相对引用它的文件；以 `/` 开头或解析后越出该目录是错误。断链分级：越界=error，目标文件或锚点缺失=warning，其他类型片段=info。

## 未知内容消费者行为（向前兼容）

读 DESIGN.md 时：未知节保留不报错；未知令牌名只要值合法就接受；重复节标题、重复顶层键报错并拒绝该文件；未知组件属性接受但带警告。这样新字段加入时旧读者不崩，硬错误仍拦得住。

## 推荐令牌名（非规范，起步用）

- 颜色：primary / secondary / tertiary / neutral / surface / on-surface / error
- 字体：display-lg / headline-md / body-md / label-md / caption-sm
- 圆角：none / sm / md / lg / full；间距：xs / sm / md / lg / xl
- 动效：state-change / surface-enter / surface-exit
- 主题组：light / dark；断点组：sm / md / lg / xl

令牌裁到实际用量：整套照抄几十个颜色令牌而单应用用不满，是膨胀反例；没用到的不进文件。

## 把设计系统喂给生成工具

- **缺失评估**：动手前查六元素——平台、页面类型、结构、视觉风格、颜色、组件；缺什么补什么，补不了的关键项才问用户。
- **系统块注入**：已有 DESIGN.md 时，把令牌抽成系统块（平台/主题/背景/强调/文字）随需求一起给出并标明必须遵守；没有则先建一份再生成，防风格漂移。
- **输出结构**：一行目的与氛围 + 系统块 + 编号页面结构。
- **模糊词翻译**：把口语说法译成组件词（如「顶上的菜单」→ 带标志与菜单项的导航栏）；圆角用自然语言梯度描述（微柔边 → 柔和圆角 → 大圆角 → 胶囊形）。
- **形容词约束**：氛围形容词（极简/专业/俏皮/高端/暗色/有机）只能作方向，**必须落到具体数值或结构**（留白量、字号档、色值、布局）才算数；只堆形容词正是模板感来源。
- **定向编辑格式**：改一处时逐项写清位置/样式/图标/占位/行为/尺寸，并加上下文句「只改这一处、保留其余全部」；一次一改，不打包无关修改，不过度设计简单需求。

## 空模板（复制填空）

```markdown
---
version: alpha
name: <系统名>
description: <一句话定位>
colors:
  primary: "#______"
  secondary: "#______"
  neutral: "#______"
  light: { surface: "#______", on-surface: "#______" }
  dark:  { surface: "#______", on-surface: "#______" }
typography:
  headline-md: { fontFamily: <字族>, fontSize: 32px, fontWeight: 600, lineHeight: 1.15, letterSpacing: -0.02em }
  body-md:     { fontFamily: <字族>, fontSize: 16px, fontWeight: 400, lineHeight: 1.6 }
  label-md:    { fontFamily: <字族>, fontSize: 14px, fontWeight: 500, lineHeight: 1.4 }
rounded: { sm: 4px, md: 8px, lg: 16px, full: 999px }
spacing: { xs: 4px, sm: 8px, md: 16px, lg: 32px, xl: 64px }
motion:
  state-change:  { duration: 180ms, timingFunction: "cubic-bezier(0.22, 1, 0.36, 1)" }
  surface-enter: { duration: 240ms, timingFunction: "cubic-bezier(0.22, 1, 0.36, 1)" }
  surface-exit:  { duration: 140ms, timingFunction: "cubic-bezier(0.4, 0, 1, 1)" }
components:
  button-primary: { backgroundColor: "{colors.primary}", textColor: "#FFFFFF", rounded: "{rounded.md}", padding: "12px 20px" }
omitted: []
---

## Overview
<性格、受众、情绪目标 2–3 句>

## Colors
- **Primary（#______）：** <描述名>，<角色与使用边界>

## Typography
<字族选择理由、阶梯分工>

## Layout
<栅格、边距、断点>

## Elevation
<层级手段；扁平则写替代手段>

## Shapes
<形状语言命名+数值>

## Motion
<编排原则；什么故意不动>

## Voice
<语气形容词与排除项、术语表、按钮与状态文案口径>

## Components
<核心组件与变体说明>

## Do's and Don'ts
- Do：<护栏>
- Don't：<护栏>
```
