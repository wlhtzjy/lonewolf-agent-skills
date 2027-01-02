# 效果与技法选型目录（310 条）

做页面、场景、插画、游戏、短片前先查表选型：按适用信号找候选，挑最接近目标的一个先跑、对照效果看差在哪，不要一次叠一堆。★ 为已深蒸馏条目，方法与参数见 `references/design-effects.md`（网页/3D/插画/游戏）与多模态创作的程序化短片层（剪辑/电影）。未标 ★ 的条目只有选型信息，真要用时先取其原文细则再实施，不凭目录一行字硬编实现。

## 网页设计 web-design（60）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| add-mouse-driven-orbit | 给 Three.js 首屏加克制的鼠标轨道与视差深度，阻尼指针目标并分配到相机平移、注视与物体小幅旋转 | 电影感 3D 首屏、不想用 OrbitControls 的被动交互 |
| add-shader-cursor-trail | 加 Shaders WebGPU 鼠标特效：白色闪烁半调网点光标轨迹，带色差涟漪、胶片颗粒与多重降级 | 半调光标轨迹、WebGPU 交互首屏/联系区背景 |
| agency-grid-layout-minimal | 极简机构设计系统：克制的编辑网格、超大排版、安静的大写功能标签与收敛的图片块 | 机构官网、极简编辑排版 |
| align-diagonal-guides | 把竖直引导线对齐响应式内容边缘，用镜像 SVG 对角线、居中描边方块连接 | 结构线装饰、网格引导线对齐 |
| ambient-section-particles | 在单个区块内加克制的粒子氛围，可配形状、密度、重力、风、摇摆与指针扰动，带减动效降级 | 花瓣/落叶/雪/火花等区块氛围粒子 |
| animate-ink-landscapes | 滚动时以不规则笔触逐笔显现山水画，最后定格成完整水墨晕染 | 插画风首屏/页脚背景 |
| animation-on-scroll | 用 IntersectionObserver 做滚动触发动画，配 Tailwind 友好的动画类与关键帧 | 滚动显现、元素入场编排 |
| animation-systems | 产品级网页动效体系（对标 Stripe/Linear/Apple/Vercel）：动效原则、缓动时长、编排、性能与减动效 | 产品官网动效规范与落地 |
| atmosphere-background | 深色氛围背景：漂移的竖直光褶、滤色叠加辉光与集中的亮角/下缘光晕 | 深色首屏氛围背景 |
| background-grid-webgl | 透视 WebGL 背景网格：渐隐线条、细微粒子雾、缓慢前移与轻柔相机视差 | 科技感网格背景 |
| beam-glow-states | 用 border-beam 包给 React 的加载/处理中/选中/聚焦等状态加动画边缘辉光 | 卡片按钮输入框的流光边框状态 |
| beautiful-shadows | 用精确的 Tailwind 任意值阴影做精致的分层中性高程感，不用默认阴影档位与彩色染色 | 卡片/弹层/模态的精修阴影 |
| blue-cloudy-clean-modern | 干净现代设计系统：明亮蓝天氛围、柔和漂移云光、极简白框与宁静高级排版 | 清爽现代浅色站 |
| blue-laser-clean-glass-layout | 干净深色玻璃布局系统：细蓝激光氛围、磨砂高级外壳与精致仪表盘结构 | 深色玻璃仪表盘 |
| book-serif-index | 档案式图书阅读器设计系统：衬线主导页面、等宽字体索引导航、做旧纸面与页边注 | 书籍/目录/档案阅读界面 |
| bright-green-tech-system-webgl | 亮绿技术设计系统：结构化分栏布局、硬框深色面、等宽功能标签与醒目 WebGL 可视化区 | 亮绿科技风+WebGL 主视觉 |
| build-awwwards-quality-sites ★ | 艺术指导并实现 Awwwards 级动效丰富的营销/编辑/作品集/落地站，含 GSAP 编排、平滑滚动与可选 Three.js 着色器 | 高概念电影感营销站、作品集 |
| build-interactive-particle-trail | 构建光标/触摸粒子交互：按移动距离沿轨迹发射进可回收 GPU 点池，可选键盘触发爆发 | 粒子轨迹、花粉/灰尘被指针扬起 |
| build-threejs-scroll-worlds | 构建滚动控制的实时 Three.js 体验：一个持久 3D 世界随章节演进相机、光照、氛围与 DOM 故事 | 3D 滚动叙事、相机旅程、产品故事 |
| build-wireframe-scan-reveal | 用扩张的世界空间扫描显现 Three.js 几何：线框笼先行、实体面跟随再燃尽消退 | 线框扫描、全息组装、3D 模型入场 |
| cinematic-gsap-lenis-motion-system | 用 GSAP、ScrollTrigger 与 Lenis 做高级电影感网页动效系统，含视差、钉住区块、磁吸悬停与自定义光标 | 奢华编辑站、创意工作室作品集 |
| cinematic-scroll-storytelling ★ | 电影感滚动驱动落地页：Lenis 平滑滚动、GSAP ScrollTrigger、粘性卡片堆叠与滚动擦洗转场 | 高级编辑滚动体验、逐节叙事 |
| clean-minimal-beige-light-mode | 干净极简米色浅色模式设计系统：温暖中性外壳、安静流程网格与优雅低对比结构 | 米色浅色极简站 |
| cobejs | 用 cobe 加轻量交互地球仪，含画布搭建、标记、交互、性能与 React 与 Next.js 集成 | 轻量地球仪、地点标记 |
| company-logos | 用 Iconify Simple Icons 的 64x64 标志代替文字版公司 logo | 客户 logo 墙、品牌图标 |
| compose-a-woodland-landing-page | Sylva 式植物落地页：六章野外指南，交替浅色编辑版面、深色参与卡与实时林地景观 | 植物/自然主题落地页 |
| container-lines | 加带迷你角方块的竖直容器尺寸引导线，做精确结构化布局 | 容器边界线、编辑网格标记 |
| corner-diagonals | 给按钮、卡片、面板与容器外壳加斜切角与倒角边 | 科幻 UI、几何切角控件 |
| corner-lasers | 角落锚定的激光构图：细光束、明亮发射节点、辉光与氛围光晕/雾 | 角落激光装饰背景 |
| create-photo-grid-ripples ★ | 用深度扭曲三角网格让平面照片呈现 3D 感，悬停高亮、点击散点并折射照片 | 无 3D 模型的照片交互 |
| css-alpha-masking | 用 linear-gradient 做 CSS alpha 遮罩，实现水平/垂直边缘渐隐 | 边缘淡出、遮罩渐变 |
| css-border-gradient | 给高级网页表面加克制的渐变边框，精致边缘高光而不喧闹发光 | 卡片/定价面板/导航的渐变描边 |
| dark-blue-contrasting-clean | 深蓝干净设计系统：强对比、钴蓝渐变功能块、利落框式结构与克制高级辉光 | 深蓝高对比站 |
| dark-glass-clean-layout | 深色玻璃布局系统：磨砂高级外壳、干净多栏工作区、浮动数据卡与克制氛围深度 | 深色玻璃工作台布局 |
| design-neoclassical-pages | 把绘画与版画参考转成响应式新古典落地页：纸面、编辑排版与可用的 HTML 控件 | 新古典/版画风落地页 |
| dither-ascii-ink-hover | 用交叉 CSS 遮罩在插画上于指针下显现暖色抖动点与 ASCII 标记，一次扫描的印刷全息检视感 | 插画悬停检视特效 |
| dither-background | 深色单色程序化背景：放大方像素与可见 Bayer 有序抖动，宽幅有机波浪/云团 | 近黑抖动氛围背景 |
| dither-laser-dark-mode | 深色高级设计系统：近黑表面、细微有序抖动纹理与细的强调色激光氛围 | 抖动+激光深色模式 |
| documentary-brutalist-agency | 创意机构/制作工作室/建筑/文化/作品集站：招牌式排版、硬黑白章节、外露网格与纪实影像 | 粗野主义机构站、纪实拼贴 |
| editorial-portfolio-chapters | 作品主导叙事的创意工作室/机构/摄影师/艺术家作品集：深色编辑外壳、全幅媒体与彩色编码案例章节 | 作品集案例章节叙事 |
| editorial-service-booking | 预约型服务站（沙龙/理发/水疗/诊所/酒店）：温暖编辑布局、衬线身份、纪实人像裁切与按地点预约 | 服务预约站 |
| editorial-tech | 编辑杂志构图融合精密产品科技细节：不对称网格、电影感媒体带与等宽功能标签 | 杂志感科技产品页 |
| falling-leaves | 做读得出是叶子的落叶：每片绕自身轴翻滚呈现面-边-面，侧滑由翻滚驱动，含 2D 画布与实例化 3D 版 | 秋枫/樱花瓣/灰烬飘落 |
| fire-paper-loader | 燃烧纸环加载器：GLSL 火焰由 Worker 在 OffscreenCanvas 绘制，主线程被阻塞也不冻结，带进度计数 | 预加载屏、余烬环 loader |
| fold-origami-lettering | 把首屏标题变成折纸字形，沿真实折痕动画选定刻面 | 折纸字标、纸质标题 |
| framed-grid-layout | 极简框式网格布局：细可见边界线、L 形角括号、细微对角线纹理与严格区块对齐 | 中性精确的编辑/技术布局 |
| framed-tech-dark-border-gradient | 框式深色技术设计系统：渐变边框外壳、不对称网格面板、等宽功能标签与克制单色氛围 | 深色技术框式布局 |
| funky-purple-container-tech | 深色容器主导技术设计系统：紫红紫色强调、分层圆角外壳、利落框线与俏皮未来感焦点物 | 紫色科技容器风 |
| generate-ledger-logo-register | 在 Seedream 联系表上生成一组原创虚构字标，提取透明素材并呈现为合作伙伴/工作室 logo 登记册 | 虚构 logo 组、logo 墙素材 |
| glass-dark-mode-clock | 深色玻璃设计系统：磨砂外壳、柔和光束网格、圆形时钟式校准刻度盘与精密科幻仪表框 | 科幻仪表/刻度盘玻璃风 |
| glass-dark-ui | 深色模式玻璃拟态界面：可读对比、磨砂表面与伪元素遮罩渐变边框 | 玻璃卡片、深色磨砂首屏 |
| globe-gl | 用 globe.gl 做 3D 地球数据可视化：点、弧线、多边形、标签等数据层，纯 HTML 或 React 集成 | 地球数据可视化 |
| globe-particles | 地球状 3D 粒子可视化：致密发光球核加较薄轨道环/扁平盘，真实 WebGL 与 Three.js 粒子 | 行星/轨道数据地球特效 |
| gooey-blob-system | 用 SVG 滤镜做黏性团块系统：多形状经高斯模糊与颜色矩阵融合成分离的流体形态 | 有机融合团块动画 |
| gradient-border-flashlight ★ | 指针驱动的手电筒扫过卡片组，同时点亮表面与每张卡渐变边框的最近一段，跨间隙邻卡也亮 | 卡片组悬停光照 |
| gsap-scrolltrigger-storytelling | 用 GSAP ScrollTrigger 做电影感粘性产品叙事：渐进 UI 显现、滚动同步动画与沉浸区块转场 | 粘性产品滚动叙事 |
| gsap | 用 GSAP 添加/调试专业网页动画：时间线、ScrollTrigger、交错、变换，含性能与常见坑 | GSAP 动画实现与排错 |
| high-contrast-skeuomorphic-clean | 高对比干净拟物设计系统：模压深色表面、利落浅色分隔、触感内凹深度与克制信号强调 | 拟物深色界面 |
| horizontal-scroll-scenes | 逐场景章节在固定舞台上随竖直滚动向左推进，原生滚动为唯一输入，纯函数把 scrollY 映射为场景 | 横向滚动叙事、多场景产品巡游 |
| html-demo | 在网页上用 HTML 实时绘制演示应用而非录屏：Mac 式窗口逐步播放，每帧是单一时钟的纯函数 | 产品演示、替代录屏/GIF 的活 HTML |

## 网页设计（续）（57）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| image-first-grid-layout | 以全幅摄影为主导的网格设计系统，配结构引导线、锚定内容块与克制的技术感叠层 | 图片主导、编辑式网格 |
| image-to-code ★ | 先自生成设计图并深挖分析，再照图实现网站，强调分区块大图与干净可读的 Hero | 视觉还原、图转代码 |
| ink-brush-heading | 制作手绘干笔水墨与书法标题，抠成无光晕透明素材并配无障碍 HTML 与编辑排版 | 水墨标题、书法字、sumi-e |
| landing-page | 设计或重写高转化单品落地页，涵盖结构、版式、转化策略、文案与 SEO/AEO | SaaS/应用/服务落地页 |
| light-mode-paper-technical | 浅色技术感设计系统，暖纸面、深色外框、细斜纹与精确括弧几何、克制强调信号 | 浅色纸感、技术风 |
| light-threejs-backgrounds | 真 Three.js 背景，定向光、大气纵深与克制指针视差，前台标题控件保持可读 | 电影感落地页背景 |
| liquid-metal-border | 用 React metal-fx 调动画液态金属 WebGL 边框，处理预设、辉光、反射、SSR 与性能 | 按钮/卡片金属边框、选中态 |
| marquee-loop | 用复制元素实现无缝无限跑马灯循环 | 无缝滚动条、Logo 带 |
| masked-reveal | 用 GSAP ScrollTrigger 做遮罩式逐词交错显现，文字滚入视口时逐词露出 | 标题逐词显现、编辑文案 |
| matterjs | 用 Matter.js 实现 2D 物理交互，含引擎/世界、渲染运行、刚体约束与滚动友好画布 | 2D 物理、碰撞拖拽场景 |
| mesh-gradient-dark-blue-clean | 深蓝网格渐变高级设计系统，近黑藏青底、程序化蓝色网格氛围与克制极简结构 | 深蓝科技感、基础设施/行星纵深 |
| neoclassical-ledger-ui | 羊皮纸编辑界面，新古典静物画、账簿排版与印刷细线 | 作品集、金融展示、案例研究 |
| nested-container-clean-agency | 嵌套容器式干净代理商设计系统，外层编辑壳、内嵌深色区块与圆角高级卡片 | 代理商官网、克制强调色 |
| nested-container-frames | 容器套容器版式，外框定全局边界与角标，内框内缩分层并以边框背景区隔层级 | 框中框布局、边界线 |
| number-details | 添加 01、02、03 装饰性数字细节标记 | 编号点缀、章节标记 |
| operational-enterprise-ai | 企业 AI/自动化/安全/运营产品页，讲清系统边界、审批、审计、异常与回滚 | 企业级产品页、安全证明、Demo 转化 |
| orange-clean-paper-saas | 干净纸色 SaaS 设计系统，暖中性色、橙色强调信号、圆角高级形态与产品插画面 | 纸感 SaaS、橙色点缀 |
| paint-ink-on-scroll ★ | 透明背景绘画首次进入视口时动画绘制，主体专属笔路、不规则笔触与湿到干墨迹 | 地图/建筑/插画滚动描绘 |
| painted-product-showcase | 在大面积绘画风景上做交互 HTML 产品演示，半透明中性面板、示例数据与有状态图表/发票/预算 | 绘画背景上的产品 Demo |
| paper-cinder-transition | 纸张燃烧转场，锯齿余烬线扫过画面、烧焦旧页并实时露出下一幕，单次 WebGL 合成 | 章节切换、烧纸/余烬转场 |
| pointer-trail-emitter | 按移动距离而非定时发射粒子的光标轨迹，任意手速都保持等距连续缎带 | 光标火花/魔法轨迹/彗尾 |
| pollen-pointer-trail | 林地场景上指针洒出稀疏等距的空中花粉轨迹，带纵深漂移、短寿命与粒子上限 | 花粉轨迹、自然场景 |
| pricing-page | 设计或重写高转化 SaaS 定价页，含结构、套餐设计、文案、SEO/AEO、FAQ 与实验 | SaaS 定价页 |
| product-proof-saas | 以真实工作流、界面或确定性 Demo 为核心证明的 SaaS/AI 落地页，含提示到产出叙事与诚实定价对比 | 产品即证明、Hero 内嵌 UI |
| progressive-blur | 多层 backdrop-filter 遮罩叠出顶部或底部渐进模糊，营造纵深与柔和感 | 渐变模糊叠层、边缘虚化 |
| project-scan-ui ★ | 激光式光学扫描从 Three.js 主体扫入玻璃 UI，共享显现边缘、方向运动模糊与定时文字 | 扫描显现、玻璃面板 |
| rain-on-controls | 让雨真实打在按钮、胶囊与导航上，在弧边汇聚并以移动水滴释放 | 雨打 UI 控件、几何接触 |
| refract-rain-glass ★ | 移动场景上的液态玻璃按钮与面板，湿边、色散折射、按压响应与可读 HTML 标签 | 液态玻璃、折射真实背景 |
| relight-windblown-portraits ★ | 用 Seedream 5.5 生成人像并抠真透明 PNG，随指针移动重打光、动画风吹发丝且发根锚定 | 交互人像 Hero、角色图 |
| render-depth-snow | 小而被风吹的 Three.js 雪，带光学纵深、不规则半透明冰、散景与快门拖影 | 写实雪景、修复扁平大雪花 |
| reveal-hover-effect | 光标跟随聚光显现，软径向遮罩露出第二张对齐图像，底层去色/浮雕图仍可见 | 悬停上色、前后对比、X 光 |
| reveal-ink-on-hover | 指针下局部墨迹显现，绘画或透明抠图对齐呈现、软笔触边缘，含触摸与键盘替代 | 悬停显墨、绘画交互 |
| scroll-mesh-survey | 窄拓扑扫描随滚动扫过可见 3D 物体及其配套编辑图，双向滚动都披露表面结构 | 3D 表面扫描、滚动勘测 |
| scroll-progress-timeline | 把有序流程做成数据驱动的纵/横滚动故事，基线、进度填充、激活态与减动效回退 | 入门/结账/路线图/案例流程 |
| scroll-scrubbed-object-handoff | 分层插画间可逆的滚动交接编排，手持物变形成多个移动部件并落入第二场景 | 物件交接、滚动变形 |
| scroll-scrubbed-visual-sequence ★ | 可逆的滚动控制视觉变换，固定/粘性舞台与归一化进度，支持视频/图序/画布/SVG/DOM | 产品组装、物体旋转、图序 |
| scroll-scrubbed-word-reveal | 随滚动进度逐词显现标记文本，保留语义链接、强调、响应式换行与减动效可读性 | 宣言/引言逐词读 |
| scroll-world-storytelling | 把文章/案例/品牌叙事做成电影感滚动落地页，可选擦洗视频、实时 Three.js 世界或语义 HTML/SVG | 滚动世界、飞越式叙事 |
| shaders-cursor-ripples | 用 Shaders 库在现有图像上加光标跟随的流体 WebGPU 扭曲水波纹 | Hero/画廊水波纹鼠标效 |
| skeuomorphic-ui | 拟物 Web UI 表面，层叠渐变、内外阴影、反光渐变边框、微纹理与浮雕文字图标 | 拟物、触感、软塑料/软金属 |
| solar-duotone-bold | 使用 Iconify Solar Duotone Bold 图标风格 | 双色粗体图标 |
| split-layout-technical | 技术感分屏设计系统，双面板、细框线、等宽元数据、安静编辑排版与高级内嵌面 | 分屏技术风 |
| staggered-word-reveal | 微妙的编辑式逐词显现，每词进入视口时淡入上浮 | 高级作品集标题、Hero 文案 |
| sylva-field-guide-layout | 植物学编辑 UI，连续竖线、稀疏斜向引导、大号轻字重排版与对齐的章节标签标本说明 | 植物图鉴、田野指南 |
| tailwindcss | 用 Tailwind CSS 设计实现 UI，含布局、排版、响应式、主题与组件模式的速查配方 | Tailwind 布局与组件 |
| tech-green-dark-mode-modern | 现代深色技术设计系统，哑光黑面、祖母绿信号强调、等宽系统标签与克制辉光 | 深色仪表盘、绿强调 |
| technical-wireframe-info-layout | 单色技术线框设计系统，爆炸式 3D 结构、连接线标注、稀疏信息标签与精确深色诊断框 | 线框图、结构标注 |
| thinking-orbs | 用 React thinking-orbs 加无障碍 AI 加载与智能体状态指示，区分工作/搜索/求解/聆听等语义态 | AI 思考动画、替代转圈 |
| threejs-landscape | 安静衬托主体的实时 Three.js 风景，噪声高程、坡度湿度着色、实例化 GPU 草与昼夜交叉淡变 | Hero 背景、产品舞台、滚动世界 |
| threejs-towers | 程序化生成 Three.js 建筑并拍摄其组装过程，参数化宝塔城堡穹顶尖塔与裁剪面建造动画 | 程序化地标、建筑片头 |
| threejs-weather | 给 Three.js 场景加可读的天气，视锥内雨、风暴、闪电雷声、暴雪积雪、湿地水洼与无缝环境音 | 场景天气切换、氛围 |
| threejs | 用 Three.js 构建或调试网页交互 3D 场景，含场景相机渲染、光照材质、GLTF 加载、控制与性能 | 3D 场景开发调试 |
| unicorn-studio | 嵌入并定制 Unicorn Studio 交互动画，含响应式尺寸、性能、与 UI 分层及回退 | Unicorn Studio 动画嵌入 |
| vantajs | 用 Vanta.js 加动画 WebGL 背景效果，含设置、参数、缩放、性能与 React 与 Next.js 集成 | Vanta 动态背景 |
| webgl-3d-object | 真 3D WebGL 物体，几何网格纵深、物理材质、定向与环境光、透视相机、微旋转漂浮 | 切面 3D Hero 物体 |
| webgl-landing-steering | 制作或打磨 WebGL 重型落地页时向特定视觉结果导向，平衡转化清晰度、性能与实现复杂度 | WebGL 落地页方向把控 |
| webgl-laser | 固定全屏 WebGL 激光背景，细白热竖芯、克制品牌色光晕与柔和烟雾 | 激光背景专用 |

## 3D 场景（51）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| 3d-cloth-material | 在Three.js做线程级织纹、光泽、褶皱不拉伸、缝边毛边与透光的逼真织物 | 亚麻/丝绸等布料特写、服装面料 |
| 3d-construction-sequence | 让已有建筑/设备从结构线框分步组装成实体，可重播 | 建造动画、制造流程、重建演示 |
| 3d-falling-leaves | 世界空间实例化落叶，独立翻滚、侧漂、共用风场与相机回收 | 秋叶/漂浮叶丛3D场景（非2D覆盖层） |
| 3d-feature-objects | 响应式功能网格中每个卡片放独立打光3D物件，悬停转动后回位 | 产品仪器/工具类HTML卡片插图 |
| 3d-floorplan-intro | 建筑场景以1:1档案平面图墨水/水彩揭示开场，折起成黏土几何再转写实材质 | 建筑/空间场景加载片头 |
| 3d-four-seasons | 不重建世界地切换春夏秋冬，融合植被、阳光、天空、地面、雪与粒子 | 季节控件、建筑漫游、户外四季过渡 |
| 3d-harbour-water | 避风水岸：深度感知码头/招牌反射、雨圈、随浪船只与转弯尾迹 | 夜港、运河、城市码头、游戏船 |
| 3d-high-poly-models | 做/接入高细节模型，平滑轮廓、倒角、特写几何并备运行时LOD与加载 | 高面数/超写实模型、建筑资产、去低模感 |
| 3d-high-resolution-textures | 做清晰物理一致高清PBR材质，管纹素密度、UV方向、mipmap、各向异性与渐进交付 | 木/石/织物/植被/建筑特写且控下载量 |
| 3d-kasumidera-ultra-realism | 按Kasumidera绘画式超写实做/指导可步行Three.js环境 | 暖色风化建筑、层叠山景、体积光、200%变焦特写 |
| 3d-metal-material | 超写实PBR金属：钢/黄铜/金/铜/铁真导体、抛光/拉丝各向异性/包浆磨损、暗HDR影棚 | 金属产品/器物特写 |
| 3d-modular-buildings | 建真人尺度实时3D建筑，模块化立面、入口、屋顶远近都成立 | 街道、水岸街区、走近镜头 |
| 3d-orbit-inspect-demo | 悬停阻尼倾斜、点击拿起全屏检视，拖拽旋转惯性、滚轮/捏合缩放、Esc放回 | 产品检视/手持查看交互 |
| 3d-paper-material | 近看像纸的纸张：和纸/棉纸/牛皮纸纤维、撕边毛边、厚度、卷角折痕、墨渗纤维 | 纸张特写、老纸边缘 |
| 3d-retina-resolution ★ | Retina/HiDPI下锐利渲染，含明确200%、同步后处理尺寸、指针坐标与质量回退 | WebGL模糊、2x渲染、高清预览 |
| 3d-sky-background ★ | 相机正确的天空背景：程序大气/全景、地平线雾、阳光对齐与环境光一致 | 建筑天空、户外背景、黄昏、昼夜过渡 |
| 3d-sky-rays | 加太阳光柱/曙暮光，靠场景遮挡、投影太阳位、前景溢光控制与可缩放后处理 | 天光射线、穿树/屋顶阳光、黄昏建筑 |
| 3d-survey-scan | 给已有场景加可重播世界空间扫描脉冲，青色扫描描边掠过实体 | 扫描器特效且相机/玩法不中断 |
| 3d-ultra-realistic-water ★ | 超写实开放海洋：Gerstner波谱逐像素、Fresnel天空/平面反射、波峰透光、HDR闪光、泡沫 | 开放海面/大洋 |
| 3d-underwater-god-rays | 体积水下光柱，半分辨率沿视线步进汇聚太阳、视差与焦散条纹、水面底闪烁 | 水下场景光束 |
| 3d-virtual-tour | 引导+交互虚拟导览：编排相机路径、房间/平面图导航、轨道检视、模式平滑切换、渐进加载 | 建筑漫游、房产、博物馆、展厅 |
| 3d-wood-lighting-scorecard | 暗室雕刻木打光：程序木纹孔隙、窗入暖主光、软影、光柱尘埃，并按量表打分迭代 | 木雕暗室氛围与渲染评分 |
| 3d-wood-material | 单个程序MeshPhysicalMaterial做木材：年轮、纹理、孔隙、髓射线、裂纹、刀痕、端纹与油蜡漆面 | 木器/木板宏观特写、无图片纹理 |
| animate-a-station-sign | Three.js房间内发光站牌，日文标题、扫动文字切换、缓存天气与空气质量 | 门/床上方灯箱或房间名牌 |
| animate-ashwyrm-moves | 在Blender把25动作Ashwyrm/Ivory Knight动作库重定向、烘焙、审计到另一HumGen角色 | 膝反转、滑脚、僵硬步态、手接触漂移等动画修复 |
| animate-procedural-birds ★ | 做并动画小鸟：可辨物种轮廓、折翼、头尾独立动、脚趾落地、特写影子 | 栖息/起飞/飞行/降落野生场景 |
| build-a-cyberpunk-room | 建紧凑可探索赛博朋克房间：实景灯光、生活化工作台、动态外景、走近交互 | 赛博房间场景 |
| build-ashwyrm-character | 用批准原画、分离Tripo网格与HumGen/Rigify绑定建/修Ashwyrm式模块化奇幻角色 | Ashwyrm/Ivory Knight II同骨骼新角色、肩/比例/接缝修复 |
| build-readable-3d-books | 交互书架：拿起实体书、读图文跨页、翻页、换册、放回书架 | 可读3D书籍/书架 |
| control-camera-lenses ★ | 给Three.js加摄影焦距、传感器适配、主体追踪与深度感知浅景深 | 镜头选择器、推拉变焦、眼部对焦、确定性电影导出 |
| endless-riding-parallax | 摩托骑行/无尽跑酷视差：近地快速掠过、远城堡/山脉慢移 | 骑行与无尽跑酷 |
| forest-floor-specimen | 动画3D植物标本：蕨叶、折叠羽片、苔藓垫、落地石块 | 轻编辑风Journey板块 |
| hover-particle-dissolve ★ | 悬停处3D表面围绕真实指针命中点碎成颗粒，离开重组 | 交互产品模型、主视觉雕塑、标本查看器 |
| inspect-game-cartridges | 收藏游戏卡带从架上抬起、360度转动、放回槽位，模塑壳/金面/印刷标签拖拽检视 | 游戏卡带收藏检视 |
| interactive-topography ★ | 历史地图细等高线+凸起浮雕，交互年份、局部悬停高亮、按压地震粒子波 | 时间线图册、地形板块背景 |
| light-a-threejs-workspace | 程序Three.js桌面内景：纹理家具、窗与百叶、阴影体积日光、联动灯光预设 | 桌面/工作空间内景 |
| light-shallow-focus-groves | 人像/产品主视觉后三维林地：阳光叶、冠层光柱晨雾、层叠视差、跟随主体浅景深 | 肖像/产品hero背景林地 |
| model-retro-consoles | 建复古主机、有线手柄与米色CRT电脑陈列，模塑塑料、标签、架面接触可近检 | 复古硬件陈列 |
| model-threejs-control-icons | 建模打光小型界面控件的精细Three.js图标，微型物件、PBR材质、可复用高密度图标图集 | 3D控件图标 |
| perching-butterfly | 小3D蝴蝶倾斜飞行、接近真实植物面、铰链翅膀停栖、受扰起飞 | 蝴蝶栖息动画 |
| project-depth-mapped-layers | 由静图与配准深度/法线/粗糙度/主体遮罩建相机投影2.5D场景 | 图片转Blender、遮挡视差、相机匹配材质 |
| relight-layers-in-blender | Blender中给相机投影场景层打光动画：移动掠射主光、鼠标驱动投影、湿反射、黏土/点扫描拆解 | 已有配准材质与深度几何后重打光 |
| relight-painted-surfaces | 用深度/法线/粗糙度图给2D绘画/精灵/全息卡加指针驱动光照，轮廓保持配准 | 插画金属/皮肤/布/纸移动高光 |
| ride-particles-and-clouds | 穿行花粉/种子/雨的前进运动，下方/上方移动3D云层与地形光线联动 | 大气粒子+云层穿行 |
| rig-modular-characters | 把已有角色设计变模块化动画3D角色：独立脸发、合身盔甲、Blender控制绑定、烘焙发/布、Three.js查看器、4K动作审阅 | 角色全建、动作库重定向、滑脚等修复 |
| scroll-3d-scene-tour ★ | 把Three.js场景变编辑式滚动多章导览：滚动滑相机、各章焦距、浅景深、昼夜氛围 morph、毛玻璃卡 | 滚动驱动3D章节导览 |
| scroll-fisheye-dolly-zoom | 滚动/捏合相机从正常镜头扩到轻鱼眼，骑手/车辆/人像保持构图 | 滚动鱼眼推拉变焦 |
| sculpt-wax-seals | 漂浮手压蜡封Logo：凹刻标记、卷边、微 morph、厚度相关阳光 | 主视觉徽章轨道/变光下成立 |
| simulate-character-cloth | 让角色腰带/围巾/披风/层叠衣在Blender与GLB查看器像布料 | 塑料褶、硬领、垂坠、风控、形状键、碰撞、暂停时阵风 |
| stage-3d-portraits | Blender与Three.js中适配打光交互肩裁3D人像，眼/独立手指/配饰经得起近检、自然眨眼、有限轨道、指针光 | 3D人像舞台 |
| woodland-chapter-cameras | 实时Three.js山谷：溪流、实例树、层叠雾，hero/故事章/页脚用不同滚动相机位 | 林地山谷滚动章节 |

## 游戏开发（52）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| aaa-realism-persistence | 持续打磨可玩 3D 游戏至 AAA 写实参考水准，覆盖相机、角色、光照、天气、水、植被与动作 | 画面对标高保真参考、反复视觉 QA、回归与长线抛光 |
| animate-3d-construction | 动画化 3D 可放置建筑与升级的建造过程，含脚手架、分阶段网格揭示与延时 | 建造序列须精确落到最终可玩模型状态 |
| animated-pixel-backgrounds | 让绘画、像素或程序化 2D 背景活起来：视差漂移、云雨、水面倒影、摇曳植被、光束与后期 | 标题屏、菜单背景、关卡背景需氛围感与活画感 |
| author-game-foley | 设计并接入与建造、采集、采矿等动作同步的短音效，含提示简报、变体与引擎内混音 | 需要动作拟音的录制或合成与播放整合 |
| author-game-levels | 创作或修订可读的平面世界 Three.js 关卡，含路线、碰撞导航、遭遇区、地标与目标 | 关卡布局、拾取、光照可见性与双端通关验证 |
| build-3d-character-selector | 由身份与全身参考做原创 3D 阵容、纹理 GLB 与可旋转换装的全身选角界面 | 选角屏、试衣间或可玩角色名册 |
| build-custom-car-garages | 做游戏内车库实时改车：车漆、轮毂、配件、打光预览并保存同一配置去驾驶 | 车辆个性化与配置持久化 |
| build-first-person-spellblade | 构建或修复 Three.js 第一人称剑与法术操控：鼠标视角、手臂、握持、副手法术与格挡 | 第一人称近战施法手感与命中帧对齐 |
| build-game-audio-feedback | 设计实现 Three.js 或网页游戏响应式音频反馈：动作声、战斗层、音乐状态与空间音频 | 混音优先级、静音无障碍、移动端音频解锁与性能 |
| build-game-camera-controls | 实现调优 Three.js 游戏相机：等距取景、跟随、轨道缩放、遮挡、锁定、震屏与触控 | 相机行为问题与相机回归测试 |
| build-game-changelog | 设计实现游戏内更新日志：连续版本号、部署溯源、菜单导航与响应式版本账本 UI | 新增或修订版本屏、从部署与 Git 重建发布史 |
| build-game-cooking | 为村庄建造、生存或 RPG 做烹饪系统：篝火吊锅烤箱、配方成本、定时批次与临时增益 | 做菜玩法与食物上桌、角色加成 |
| build-game-farming | 做村庄建造或生活模拟的种田：作物选择、菜地水田果园、浇水、季节生长与收获 | 工人分派、部分收获与储藏产出 |
| build-game-fishing | 做钓鱼玩法：岸边抛竿、可信咬钩、鱼种、鱼竿升级、图鉴与留放选择 | 渔获衔接烹饪系统 |
| build-game-inventory | 构建修复背包、战利品、装备、提示、拖放、持久化与成长系统 | 物品模式、堆叠规则、装备槽、原子交换与存档迁移 |
| build-game-map-editor | 构建扩展浏览器地图编辑器：大纲、图层、选择拖拽吸附、检查器与敌人仇恨巡逻覆盖层 | Three.js 或等距游戏的生产级编辑工具与安全路由 |
| build-game-monster-system | 构建整合骨骼怪物系统：资产契约、语义关节插槽、受击与攻击体积、战斗动画状态 | 怪物统一规范、LOD 与确定性评审夹具 |
| build-hybrid-game-assets | 规划审计混合资产管线，在导入网格、程序化几何、AI 参考图、精灵与 VFX 间选型 | 资产来源取舍与性能就绪的运行时交付 |
| build-isometric-arpg | 构建扩展可玩的等距动作 RPG：游戏循环、相机移动、区域、战斗、成长与存档 | Three.js 或 React 网页 ARPG 纵切面 |
| build-japanese-driving-towns | 做可驾驶的日本小镇 3D 场景：港口街道、商业区、电车临街与山坡寺庙布局 | 街道从车内看空荡或不可读时 |
| build-lens-raindrops | 加相机空间水滴、玻璃雨与挡风玻璃水珠，折射实时场景 | 雨中驾驶镜头、湿镜头开场与速度响应径流 |
| build-mobile-threejs-games | 为移动网页构建调优测试 Three.js 游戏：触控移动攻击、选目标、触控背包与安全区 | 横竖屏布局、响应式 HUD、性能电量与真机 QA |
| build-point-cloud-scan | 基于真实网格拓扑做动画 3D 扫描，点与线框沿表面行进后解析成形 | 城市测绘脉冲、建造揭示或角色切换特效 |
| build-retrofuturistic-3d-worlds | 用代码建写实复古未来 Three.js 街区：路网、时代建筑、湿材质、光照与驾驶舱呈现 | 复古未来世界从参考到可重复玩法评审 |
| build-rigged-game-assets | 创建整合生产级骨骼角色与怪物：主模型、骨架、动画库、插槽、碰撞与独立装备 | FBX 或 GLB 演员接入、动作集检查器与目录测试 |
| build-threejs-enemy-systems | 构建重构数据驱动的敌人原型与招式系统：内容模式、骨骼规范、招式时序与接触契约 | 可复用敌人体系、占位回退与通关验证 |
| build-ultra-realistic-game-interiors | 构建打磨照片级可步行第一人称室内：光照、材质与交互对标参考 | 赛博朋克破旧室内、移动相机时写实感崩坏 |
| build-vesperfall-review-assets | 为 Vesperfall 资产库做真实评审配对：透明 PNG 参考加实时模型卡与检查器 | 新增角色敌人道具装备入目录与溯源标准化 |
| build-wayfinder-hud | 设计实现响应式奇幻 HUD：罗盘小地图、角色头像与生命、技能图标与透明 Logo | Three.js 玩法覆盖层与展开地图 |
| character-rig | 组装修复验证多部件 Tripo3D、glTF 或 GLB 角色：蒙皮权重、重定向与滑步漂移 | 双手武器、布料、动物步态、蜘蛛脚与 Boss 攻击 |
| character-turnaround-sheet | 设计原创角色并产出建模用图：简报、概念、A 姿势三视图与图生 3D 所需正背面图 | 给 Tripo、Meshy 等工具备一致角度参考 |
| create-game-vfx | 创建可读且性能安全的 Three.js 特效：攻击、命中、状态、法术拖尾、粒子与预警 | 伤害反馈、着色器、质量分级与减动效替代 |
| design-action-combat | 设计实现调优可读的战术动作战斗：攻击时序、格挡闪避窗、命中接触与锁定 | 武器、Boss 阶段、战斗反馈与确定性测试 |
| design-an-environmental-mystery | 设计公平的探索解谜：实物线索推导、最终输入与可选彩蛋 | 密室、互动作品集与第一人称冒险场景 |
| design-game-encounters | 设计实现调优 Three.js 动作游戏遭遇战：竞技场、敌人构成、刷怪节奏与奖励 | 目标、Boss 阶段、难度验证与遭遇夹具 |
| design-glass-game-hud | 在移动 3D 玩法上设计半透明玻璃工具栏、锚定检查器与升级菜单 | 玻璃质感同时保证标签焦点与下层操作可读 |
| game-bosses | 设计实现调试可玩 Boss 战：可读前摇、承诺攻击、阶段变化、反制与持久奖励 | Boss 不公平、攻击穿掩体或动作提示对不上 |
| game-dev-character-model | 由描述或参考图视频做 AAA 感写实 3D 角色：纹理骨骼 GLB 与打光查看器 | 英雄 NPC 模型、眼睛皮肤特写、走跑片段与 4K 静帧 |
| game-vfx | 做写实且互相作用的法术战斗特效，把动作研究转成可玩效果 | 武器或湿表面跟随打击、元素组合与天气光声一致 |
| image-to-3d-character | 把已批准角色图转成一致多视图、纹理 Tripo 主模型与接地骨骼角色并验证待机 | 单图到 Three.js 可用角色 |
| image-to-rigged-character | 把角色正背面图转成纹理骨骼动画 3D 模型，在 three.js 播放待机走跑 | 选 Tripo 或 Meshy 路线、自动绑骨与 Mixamo 片段 |
| model-procedural-3d-cars | 在 Three.js 里由正侧后参考直接建可玩车队：车身面板、轮拱、玻璃、灯与座舱 | 同一测量底盘上多交通细节层级 |
| optimize-threejs-games | 分析诊断提升 Three.js 或 WebGL 游戏性能且不伤玩法 | 帧时掉落、绘制调用、纹理几何预算与自适应质量 |
| pixel-game-shaders | 为 2D Canvas 与像素 UI 建 WebGL2 后期链：冲击波、镜头弯曲、色差、泛光与光照图 | 像素游戏要果汁感、热浪、抖动雾与闪屏 |
| pixel-game ★ | 做浏览器 2D 像素动作游戏：分层画布、固定步长、顿帧、精灵条与魂系玩家 | 平台动作、格挡翻滚、敌人前摇与打击感 |
| procedural-dungeons | 生成修复带种子地牢层、洞穴、墓穴与大教堂，含环路、桥、Boss 房与可选奖励 | 程序化关卡、堵路坏出生点与相机切顶 |
| ship-web-games | 打包部署验证可玩 Three.js 或网页游戏：发布构建、资产交付与生产冒烟测试 | 私有或公开部署、回滚就绪与 QA 资源清理 |
| site-3d-game-structures | 做可放置房屋、城堡、墙与桥的模块化建筑套件并贴合地形 | 升级结构且视觉占地与可走空间一致 |
| test-playable-web-games ★ | 用确定性夹具与真实浏览器证据端到端测试可玩网页游戏 | 玩法 QA、回归、操控无障碍、存档与发布验证 |
| texture-3d-game-landscapes | 给可导航 3D 地貌上纹理，草甸砾石岩石水边雪地过渡自然接地 | 地形平铺重复、生态边缘假或着色器与玩法漂移 |
| tune-enemy-ai | 构建调试平衡测试战斗敌人 AI：仇恨、选目标、导航、间距、攻击选择与撤退 | Boss 行为、状态机与确定性 AI 回归 |
| video-to-animations | 把参考片段动作转成可玩骨骼动画，含定时接触、跟随、武器插槽与拖尾 | 在 Three.js 骨骼上重建动作或诊断姿势命中漂移 |

## codex（20）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| article-prompts-to-skills | 把文章/教程/提示词包拆成一技能一能力的独立 AgentSkills，含可移植说明、示例、演示、截图、验证与画廊更新 | 手里是文章或提示词包，想沉淀成可复用技能而非散文 |
| audit-reference-originality | 对照给定参考源审计网站/数字体验的原创性与抄袭风险，区分通用视觉语法与独特抄袭并给修复建议 | 作品借鉴了参考站，需证据化排查文案/品牌/布局/动效/代码雷同 |
| audit-verify-explain-grade-5 | 审计工作、用具体证据验证结论，再用小学五年级式大白话解释结果 | 要审查/验证改动或测试结果，并讲给非技术读者听 |
| browser-video-recording | 用 Codex 内置浏览器录制精致的 60fps 4:3 4K 演示视频，含浏览器裁切、macOS 光标、点击编排与缩放跟随 | 要录浏览器操作、产品演示或 UI 灵感视频并验 ffprobe/缩略图 |
| build-daily-inspiration-sites | 把每日 UI 灵感捕获转成恰好 5 个原创落地页（每页一个独立 Codex 任务，用 Sites），并换掉源品牌/文案/数字/图片 | 已有五件套灵感提示包或 dated 灵感文章，要批量出站 |
| codex-gpt-image-2-5-flare | 用 Codex 内置生图生成/编辑图，尤其透明 PNG 装饰、游戏精灵、徽章与 UI 图形，含 alpha 验证 | 点名 GPT 2.5 Flare 或要透明底素材并接入项目 |
| daily-ui-inspiration-capture | 创建/刷新/打包/验证按日期归档的每日 UI 灵感包，含 Framer/Dribbble 落地页、动效截图视频、提示词与去重 | 要跑 articles/YYYY-MM-DD-ui-inspiration-capture/ 类日常捕获 |
| elevenlabs-tts | 用本地语音档案通过 ElevenLabs 把脚本/文本转语音，账号相关默认值只从技能外本地配置读 | 要 ElevenLabs 配音、旁白、口播音频 |
| generate-reference-inspired-brand-worlds | 从视觉参考生成多个原创品牌活动世界，控制接近程度但不抄受保护标志元素 | 给了品牌图/海报/情绪板，要同视觉家族的多个原创品牌或更贴近的 V2 |
| html-to-interaction-prompts | 把给定 HTML 页转成带截图的文章，内含多个可复用交互提示词 | 有 HTML 文件/导出页，要抽动画交互并逐条配截图成文 |
| implement-fog-of-war | 在 Three.js 动作游戏实现/调优/调试软边、墙体感知的战争迷雾与感知系统 | 正交/等距可见性遮罩、视线、敌我视野、迷雾伪影或移动端射线预算出问题 |
| iterate-until-verified | 对大任务套用与提示词无关的执行-验证循环，保留原需求直至质量门通过 | 要 fan out/子智能体/独立评审/严苛批评/盲评对比、循环到达标 |
| optimize-web-animations | 剖析优化前端性能，重点动画、内存泄漏、长会话变慢、rAF 循环、定时器/监听/观察者 | 页面动画卡、滚动掉帧、久开变慢，要离屏暂停动画 |
| performance-profiling | 用 Instruments、Xcode 诊断与 MetricKit 指导 Apple 平台应用性能剖析 | iOS/macOS 应用卡顿、高 CPU、泄漏、OOM、慢启动、耗电发热 |
| publish-project-to-github | 把本地成品打包成有意的 GitHub 仓库，写强 README 与视觉预览、安全推送并配 GitHub Pages 后验证 | 要把本地 HTML/CSS/JS 实验开源/分享并给在线演示 |
| stitched-full-page-capture | 为懒加载、滚动动画、Framer、WebGL/canvas、显现型页面捕获或修复可靠的全页截图 | 全页截图空白/灰白/内容条过小，或与滚动视频不一致 |
| video-to-superprompt | 把参考视频转成超详细的复刻/灵感提示词，拆设计、UI、动画、转场、排版、WebGL 与叙事 | 给了视频链接/文件，要逐段分析并产出复刻提示或文章 |
| web-technique-to-skill | 把已做出的视觉/交互技法隔离出核心机制，围绕它精确复现参考并打包成带演示的网页设计技能 | 自有技法已跑通，要沉淀成可复用技能并证明机制与保真 |
| write-like-meng-on-x | 以 Meng To 的说话风格写/改/审 X 帖、回复、引用、串文及 YouTube 教程脚本/口播 | 要仿 Meng 语气发帖或写长视频教程，先研同题爆帖与他的强作 |
| x-bookmark-quote-posts | 查 X 书签并转成有源可查的引用帖草稿，按用户最近 100 条原创校准语气 | 要复盘书签、刷新引用队列或跑书签引用自动化 |

## illustration（15）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| illustration-bold-pop | 手写 SVG 粗黑蓝描边、右下实心挤出、高饱和扁平色加排线网点的波普几何风设计/编程场景插画 | 要大胆波普、粗道具簇围瘦角色的 spot 插画 |
| illustration-flat-with-black | 无描边扁平矢量、纯黑作主色（发/裤/鞋/设备）、长腿人物做设计编程事，奶油肤与大鞋单地线 | 要黑块主导、圆眼镜腮红、星星闪光极简装饰的扁平图 |
| illustration-flat | 480x360 SVG 卡片扁平插画：无描边大形、白色细折线作阴影、长肢小头大手白鞋、单英雄道具 | 要薰衣草/靛/黄/珊瑚/薄荷配色、无地线漂浮五彩纸屑的场景卡 |
| illustration-framed-panel | 480x360 框式面板卡通：柔和粉彩卡、长春花紫面板细海军框、云朵线稿、气泡/UI 卡破框而出 | 要半写实细描边人物在框内用笔记本/屏幕的设计编程场景 |
| illustration-grainy-gouache ★ | 480x360 颗粒水粉/丝网风温馨动物 SVG 卡：热粉底、无描边、渐变塑形、边缘细颗粒、大亮眼 | 要可爱动物在笔记本/桌/窗边、秋叶与奶油闪光框景 |
| illustration-halftone-line | 手写 SVG 半调线风：自信黑线微抖、轮廓不闭合、灰调只用细半调点、无彩暖白纸 | 要双色墨、长肢橡胶人物与涂鸦的设计编程 spot 图 |
| illustration-ink-sketch ★ | 480x360 手绘墨线小怪兽/活物 SVG 卡：粗黑笔刷描边涨缩断笔、松散马克水彩溢线、斜排线阴影、大 googly 眼 | 要番茄红/叶绿/向日葵黄等鲜色演绎编程设计想法 |
| illustration-isometric-mono | 单一绿色阶真等距微缩场景：圆角米白底座、按朝向填五绿、深绿细描边、密集重复细节 | 要开发者/设计工作区等距 diorama，含机架/数据库/笔记本等 |
| illustration-isometric-v2 ★ | 原创等距技术剖面图，精细线、不透明 shaded 部件、单一工作控件绑定物理量 | 文章/文档/产品讲解要画真实机制的等距剖面 |
| illustration-line-interior | 手写 SVG 线条室内风：宽敞明亮房间/露台、统一细靛蓝描边多白填充、稀疏扁平点缀 under 7% | 要瘦写实人物在室内做设计编程、淡薰衣草背景装饰与长地线 |
| illustration-one-line | 手写 SVG 一笔画风：一条连续均匀黑线环绕回折画完整欢乐人物，珊瑚/长春花/白错版色块 | 要米纸底、无地平面、只有涂鸦卷曲速度线的动作人物 |
| illustration-outlined-cartoon | 手写 SVG 描边卡通：暖近黑墨三档线宽、扁平填充、大头巨白眼厚眉开笑腮红、透明卡 | 要单角色单英雄道具、握持手、闪光十字与彩点装饰 |
| illustration-teal-spot | 480x360 青绿白单英雄物 SVG 卡：固定斜 3/4 视角、白主面青侧面、深青硬阴影右下、无人物 | 用键盘/数据库/Git 图/收件箱等物件讲设计编程概念 |
| illustration-two-colour-brush | 480x360 双色笔刷马克风：粗抖黑线团头、薄荷绿第二墨错版滑移、黑发裤鞋、奶油纸 | 要粗壮大鼻大手脚人物编码/思考/搬运/休息场景 |
| illustration-vintage-emblem | 手写 SVG 复古徽章：七色丝印无渐变、粗墨英雄物木刻凿痕、陶土太阳盘奶油钥线、重字标加衬线标语 | 要设计编程主题的复古 emblem/badge 图 |

## ui（9）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| audit-ai-design-slop | 审计网站/应用/截图/样机/设计代码中的有害 AI 设计陈词滥调与既定 UI 缺陷，给去劣优先清理计划 | 要有证据的设计反馈/反 slop 审查，不要投机重设计 |
| black-liquid-glass | 在实时 WebGL 主视觉上做近黑、折射场景的按钮与浮层，白标玻璃控件、局部点亮边框、黏性墨在边缘聚集滴落 | 要黑色液态玻璃控件叠在活场景上 |
| design-first-ui-prompting ★ | 写设计优先、规格驱动、可扫读的 UI 生成提示，含结构/约束/变体/排版间距规则与迭代流程 | 要稳定产出一致 UI，先写提示而非直接生成 |
| moss-glass-controls | 做 Sylva 风深色玻璃行动药丸与林地卡片，内嵌边沿、浅色图标井、hover 时渐变绕边行走 | 要苔藓/林地感深玻璃控件 |
| no-ai-design-slop ★ | 在创作/修订/评审 UI 时预防并清除通用 AI 生成默认与视觉不连贯，作被动质量门且保留选定美术方向 | 日常 UI 工作防 slop，或明确要反 slop 清理 |
| refract-liquid-glass | 做锐利可拖拽液态玻璃面板，透过圆角玻璃唇弯折实时背景，含场景感知折射与弹性运动 | 要可拖玻璃面板折射活背景 |
| segmented-field-menu | 做内嵌右上导航坞：紧凑图标加标签分段、浅色选中段，配编辑型落地页的同款页脚坞 | 编辑型落地页要分段式导航菜单 |
| shade-glass-button-press | 给玻璃按钮加指尖局部按压形变与折射释放波，同步图标/文字响应 | 要按压/长按的 rim shimmer 与触感反馈 |
| slipstream-captions | 复刻 Slipstream 赛博朋克字幕 UI：JetBrains Mono、酸黄段标、切角深板、轻磨损、短打字机显现 | 视频下三分之一、Blender 拆解或紧凑网页注释要此字幕风 |

## media（7）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| aura-asset-images | 从 Aura Assets 按标签搜高质量图库式图片，给每类 5 个真实 URL 及分辨率/比例用法 | 设计样机/营销要背景、抽象壁纸、建筑、人像头图 |
| create-ai-avatar | 用自己几分钟 footage 训练 HeyGen 数字分身加 ElevenLabs 本人声音，口型同步说没录过的台词并多引擎比嘴 | 要本人 AI 头像/说话头，须同意并先与真实 footage 对比 |
| digital-twin | 建本人数字分身：真实房间里的写实静帧、说话视频、克隆声音台词，熟人能认作本人 | 要高保真本人静帧+视频+声音的成套分身工作流 |
| html-explainer-video | 把产品/功能/想法做成一分钟讲解视频：脚本、声音作时钟、HTML 场景逐帧 2x 渲染、Fil 编辑加字幕音乐音效章节 | 要任意外观与画幅（4:3/16:9/1:1/9:16）的声音主导讲解片 |
| html-reel | 把推文/视频/YouTube/落地页转成 9:16 Reel，内容与外观贴源、每切点落在词上 | 要 Reels/TikTok/Shorts 竖屏，脚本用创作者语气与源事实 |
| unsplash-asset-images | 挑选高质量 Unsplash 图并输出真实 URL 与各比例（1:1/4:5/3:4/16:9/9:16）制作说明 | 产品/设计资产要头像、头图、人像、大背景、抽象壁纸 |
| url-to-motion-design | 把 URL 上的发布片/产品视频/帖子转成 Fil HTML 动效场景，抓最佳 5-10 个镜头截图片段重建打磨到 8/10 | 分享了 X/YouTube/Vimeo/直链视频，要抓场景或把风格入库 |

## workflow（6）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| create-project-history | 从原始提示、决策、提交、工具/模型/插件/技能、音乐声音资产与所研 URL 创建或更新项目 HISTORY.md | 要还原项目如何建成、审计致谢或备有源交接给教程 |
| release-threeui-demo | 在 ThreeUI 发布交互网页项目，含直达 HTML 预览、验证过的 4K60 MP4、开源技法技能与一篇 Fil 帖及 X/Threads/LinkedIn 变体 | 交互 demo 要正式发布成套交付 |
| workflow-progress-screenshots | 不等被问就给用户看真实进度截图：捕获开始/关键时刻/结果，逐张看过再带说明发文件 | 任何可见结果任务（UI/页面/游戏/3D/图表/动效）或用户要截图 |
| workflow-score-to-target | 按清晰 rubric 打 10 分制，逐轮改进直至每项达用户指定目标分，含锚定标准与盲评 | 用户说打分/评级/做到 8 分/把 6 分以下拉到 6+ |
| workflow-ship-change | 按用户规矩交付每次变更：三段截图、独立 changelog 版本带图、测试验证、只提交自己文件、合 main 快进推送、发布并确认 | 变更收尾或用户说 ship/commit/push/merge/publish/deploy/上线 |
| workflow-threads-manager | 督管同项目其他 Claude 线程：查进展、确认已合 main/有 changelog 截图/已上线、归档真完成、重启或标记中断 | 用户问查 threads/新变更/是否合并推送/归档已完成线程 |

## mac-development（3）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| 3d-realism-with-dream-loop | 用打分循环把 three.js 场景推向写实目标：每部件 10 分卡与目标图、前后截图裁决、每轮改一部件、盲评 A/B、真实资产与帧预算 | 3D 场景要冲 8/10 质量写实且静止美、运动便宜 |
| build-mac-app-with-threejs | 建原生 SwiftUI Mac 应用，在 WKWebView 托管 three.js 场景，含 Swift 包布局、自定义 URL scheme、双向 JSON 桥与 .app 构建 | 要把 three.js 引擎嵌进 Mac 应用并可独立 demo/测试 |
| reverse-engineer-devices-and-apps | 集成前先摸清真实设备/应用如何通信：先观察、优先文档与开源路径、小探针、helper 进程边界、模拟设备与真机验证 | 要接 HomePod/Hue 类设备或应用，先逆向协议再写集成 |

## video-editing（14）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| genjutsu-scene | 用 HeyGen Avatar 6 数字分身（必要时 Higgsfield Genjutsu 动作迁移）把本人放进游戏/three.js/Blender 世界里说台词，含口型、视线、光影与盲评检查 | 要「我进到游戏/3D 场景里」、穿盔甲出镜，或修口型/眼睛/头大小/结尾 |
| landing-page-to-tutorial | 从用编码模型设计搭建落地页起，跑完 15–25 分钟 YouTube 长教程全链：策划、建页留提示词轨迹、真实演示、脚本、成片、免费包、短视频与发帖 | 做落地页/建站类长教程、「像上一条那样」、赞助建站教程，或问全链下一步 |
| long-video-to-short ★ | 把成片长视频剪成 60 秒 9:16 竖屏短视频（1080×1920/60fps/<30MB），克隆声、逐词字幕、Avatar 6 分身出镜、双结尾版本与发布前检查 | 要长视频的 60 秒版/Reels/Shorts/TikTok，或修已有短视频字幕/抠像/口型/调色 |
| making-of-film | 用已完成项目做 4–5 分钟「我是怎么做的」YouTube 片：真实 UI 全画幅演示、五年级难度脚本、克隆声、分身出镜 10–20%、4K60 与盲评 | 做教程/making-of/开发日志短长片，或其脚本、镜头、分身、渲染任一阶段 |
| plan-youtube-tutorial | 基于真实项目、首批提示词、观众问题与数据，在 Tutorial.MD 里策划/更新约 30 分钟实操教程（五章、Codex 演示、三屏拼贴、可录台词） | 先出教程大纲/分章规划，还没开始做片 |
| project-to-tutorial-film | 把已完成项目（落地页/游戏/App/3D/插件）及其提示词、提交、素材历史做成 20–30 分钟 4K60 详细教程，含事实表、HTML 场景、Blender 镜头与发布 | 要长教程/完整复盘/30 分钟拆解，或只指着文件夹说「做个教程」 |
| review-video-scenes ★ | 视频剪辑 QA：查废话、AI 味、编造说法、口音漂移、低清素材、过度变焦、画面重叠与误导演示，给带时间码的修改清单待批准 | 审粗剪/教程/镜头，要先列问题再改已有场景 |
| room-short-9x16 | 把长视频做成设在本人 3D 房间里的 60 秒 9:16 短视频：约 60% Blender 真设备演示、40% Seedance 出镜、双结尾、封面即首帧 | 要「在我房间里/书桌设备上演示」的竖屏、暗房书房质感或 Blender 演示镜头 |
| short-release | 发布已完成 9:16 短视频到 Instagram/Shorts/TikTok 并收尾：评论关键词自动私信、关联长视频、发布后核查与台账 | 说「发短视频/全平台排期/发了没/还剩什么」，短视频已做好只差发布 |
| short-twin-camera | 用训练好的 HeyGen Avatar 6 分身在演示下方重剪已完成竖屏短视频，选半屏/三分之一/全屏机位并做双平台结尾 | 替换出镜段、调分身占屏比例、准备 Instagram 与 Shorts/TikTok 不同结尾 |
| sponsored-tutorial-film | 做 20–30 分钟 4K60 赞助商 YouTube 教程：真实 App 与账号实跑、Claude Code 真提示词、分身气泡、Blender b-roll、盲评冲 9/10 | 下一条赞助视频或其脚本/话术/演示/渲染/评审任一阶段 |
| techniques-short ★ | 做 9:16「我是怎么做到的」技巧短视频：成果钩子、3–4 个编号技巧在真实页面上演示、提示词同步打字、双结尾引流长视频 | 分享制作技巧的短视频、「4 个技巧」版、把教程做成 tips 短片 |
| tiktok-post | 经 TikTok Studio 网页版发布/排期 TikTok 视频，带文案、AI 生成标识与正确设置（避开未获批 API 发帖不显示的问题） | 单发或排期 TikTok，或问「为什么 TikTok 上没显示」 |
| weekly-project-roundup | 把本周四个项目做成一条社交帖加 2×2 演示视频：用原发布帖写链接优先的描述，现有录屏拼 4K60 四宫格、缺的补录 | 周更项目合集/四项目同框展示 |

## procedural-film（9）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| animate-chrome-wordmarks | 用着色器做复古液态铬 Logo/游戏预告片尾卡动画：透明字标从金属珠生长、还原成准确字形并停留可读 | 有现成透明字标，要金属凝聚成字的片尾/Logo 动画 |
| animate-human-and-robot-hands | 绑定并修复可信的第一人称人手/手套/机械手表演：抓握接触、拇指对掌、手指过长、腕到袖口衔接 | 第一人称手部穿帮、抓握不贴、手指比例怪 |
| block-first-person-camera-motion ★ | 给 Three.js 第一人称相机做有动机的转头、桌面推近与精准落点动画 | 虚拟相机漂移、发飘、跟丢动作 |
| design-motion-for-shot-transitions | 用道具/倒影/剪影/手势驱动的动态图形与镜头转场，含匹配剪辑、方向模糊与色差 | 剪辑片要设计转场、match cut 或运动模糊衔接 |
| design-spatial-ar-readouts | 为移动的第一人称画面设计 AR 字体、测量框、准星与状态图形，标签跟踪真实物体且可读 | 标签要贴住实物跟踪、又不能糊成一团 |
| direct-procedural-short-films ★ | 围绕角色意图、视觉母题、镜头顺序与声音，策划并剪辑代码渲染的 3D 短片 | 单镜头都成立但串不成一个故事 |
| light-photorealistic-threejs-sets | 从比例、几何、材质磨损、落地感与光照把 Three.js 片场推向照片级真实 | 道具/背景表面在成片机位里显假、显合成 |
| project-surface-dot-grids | 在 Three.js 或跟踪画面里给窗/墙/地面做透视正确的点阵扫描，AR 揭示贴附环境随相机动 | 要扫描点阵贴在表面上、相机动也不脱落 |
| render-eyewear-and-lens-distortion | 构建并动画第一人称眼镜、折射玻璃与周边视觉效果，戴上眼镜可见地改变镜片后视野 | 戴眼镜主观镜头、镜片畸变/折射特写 |

## game-combat（7）

| 技能 | 用途 | 适用信号 |
|---|---|---|
| build-elemental-spells | 实现可玩的火球、连锁闪电、冰箭：索敌、飞行、命中、元素反应与同步伤害（实时 3D 游戏） | 法术要真能打中敌人并与世界互动，不只是特效 |
| fire-smoke-skill-vfx | Three.js 火焰技能整套视觉语言：光线步进火焰体积、温度色阶、火墙/火旋、炭黑烟、火星、热浪折射与地面热力图 | 火/火焰技能、火球、火浪、火环、火龙卷、燃烧地面、烟柱余烬 |
| game-dev-combat-animation | 制作/修复/评审角色战斗动画（近战、弓箭、施法、技能、怪物攻击、整套招式），逐帧在真实蒙皮网格上测，手臂手腕永不拉伸折断 | 新做或返工攻击/技能动作，或手臂手腕武器看起来拉长、怪、断了 |
| game-dev-combat-skill-polish | 给战斗技能/法术盲评打分（满分 10，时机可读性+美术），再把最弱的抬到标杆线，含定格拍摄、双评委与版本交付 | 要给技能评分/评审/打磨/重做，或说技能「看不懂/难看/要像某游戏」 |
| ice-frost-skill-vfx | Three.js 冰霜技能整套视觉：CPU 生长的枝状霜花、刻面冰刺（折射/全反射/碎裂）、冻雾、暴风雪柱与雪地 | 冰/霜技能、霜冻新星、冰刺冰墙、冰川爆发、碎冰、暴雪、冻地 |
| lightning-energy-skill-vfx | Three.js 近战能量技能整套视觉：分叉闪电树、风暴云球与等离子弧、地面雷击沿裂纹爬行、撕裂黑影、冲击帧与震屏 | 闪电拳、等离子/能量球、蓄力、残影冲刺、地面雷击、大招、打击停顿 |
| water-crystal-skill-vfx | Three.js 水与水晶技能整套视觉：光线步进水球折射、珠串水流、水鞭泼溅、涟漪雨幕、刻面水晶生长与 Voronoi 碎裂、焦散 | 水/冰晶技能、水球水泡、水鞭水柱、泼溅、潮池、雨、水晶爆发碎裂 |

> 外部引擎：Blender，原址 https://www.blender.org/download/ ，版本以官网当前 LTS 为准（本机未实测，首次使用先验版本与命令）；自行下载安装后调用。
