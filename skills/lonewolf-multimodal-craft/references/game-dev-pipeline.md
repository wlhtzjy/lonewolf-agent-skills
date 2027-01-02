# 浏览器游戏开发管线（蒸馏增量，2026-12-28）

## 架构通则（2D/3D 共用）
- 玩法状态放在渲染框架之外：systems 拥有规则、回合、移动、战斗、背包、目标、进度；scene/渲染图只把状态适配为精灵、相机、动画、特效。渲染对象是可丢弃 view state。单一集成边界：场景读 simulation state、回发 input actions；优先确定性更新，禁在 update() 里写规则、禁可变全局对象在场景间传状态。
- 场景做薄：Boot/预加载、Menu、Gameplay、可选 overlay/debug。资产用稳定可读 manifest keys，禁文件路径散布；资产目录按 characters/environment/ui/fx/audio/data 组织。
- 文本密集 UI 用 DOM 叠加层（HUD/菜单/设置/叙事面板），canvas/WebGL 只管世界与动作可读性；禁因方便把 HUD 文本画进 canvas，禁把通用后台 dashboard 套路套进游戏 UI。
- 相机模型早期定（locked/follow/room-based/tactical-pan 或 orbit/follow/chase/rail/first-person）且与规则分离；screen shake/hit-stop/parallax 克制；菜单活跃时 gate 相机输入，pointer-lock 与菜单状态显式化。

## 2D（Phaser 类）与 3D（Three.js 类）
- 2D 默认栈 Phaser+TypeScript+Vite+DOM HUD；animation state 由 gameplay state 派生。
- 3D 默认 plain Three.js+TypeScript+Vite（非 React 优先时）；模型格式默认 GLB/glTF 2.0；真物理碰撞用 Rapier 不自造；加载管线化（GLTFLoader 起步，Draco/Meshopt/KTX2 作为管线一环非随机补丁）；先标准材质与正确光照，自定义 shader 仅视觉目标真需要时，参数由游戏状态驱动；后处理可选且可度量，不遮玩法可读性。
- 浏览器安全：显式处理 resize、WebGL context loss 与恢复、脆弱 GPU 路径降级；盯纹理尺寸、几何数、draw call、后处理成本；帧成本不明用 SpectorJS 查不猜。模块边界：simulation/render(loaders/objects/materials)/physics/ui/diagnostics。

## 精灵动画管线
- 一张已批准种子帧 + 整条 strip 一次生成，禁逐帧独立生成（易漂移），除非用户明确接受低一致性。种子帧须已体现正确剪影、色板、服装、比例。
- 透明参考画布上生成；规范化为固定帧尺寸，全 strip 一个共享 scale、一个共享 anchor（通常 bottom-center）对齐；需要时 frame 01 锁回种子帧；preview sheet 引擎内检查通过后才更新资产索引。
- 提示词不变量：同角色、同朝向、同色板族、同剪影族、脸与关键特征可读、同服装比例、透明底、exact 帧数与槽位布局、no scenery/labels/poster、像素工作要 crisp clusters、production asset 语气非概念图。
- 质量门全过才交付：跨帧比例稳定、尺寸不漂移、游戏尺度下动作可读、透明保留、锁帧一致、preview 正确。

## 游戏 UI
- 编码前定视觉方向：genre 与 fantasy、材质语言、排版、色板、动效语气；主题用 CSS variables。
- 层级：生存/战斗关键信息第一，次要工具第二，低频设置进菜单抽屉。保护 playfield：桌面常驻 HUD ≤ 约 20–25% 视口；一个主 HUD 簇加至多一个小次要簇；中心与 lower-middle 净空；长文/ lore/任务详情进抽屉；优先情境提示与瞬时 hint 而非常驻盒子面板；首屏数秒内可玩，不默认展开所有信息面。
- 3D 起步 UI 预算：一个边缘 objective chip/status strip + 一个瞬时 controls hint + 一个可选可折叠次要面。禁全宽顶栏+多卡片+全宽底栏框住场景。
- 动效少而有意义，强动效留给状态变化/奖励/危险/引导；尊重 reduced-motion；3D HUD 动效不与相机运动竞争。桌面与移动从一开始同设计，移动先折叠为窄栈/情境 chips。

## 试玩验收
- 流程：boot 确认 first actionable screen → 行使 main verbs → 代表性状态截图 → UI 层独立于渲染层检查 → findings 按严重度排序附复现步骤。
- canvas/WebGL 重的项目截图强制，DOM 断言会漏视觉回归；用截图判 playfield 遮挡与 HUD 权重。
- 2D 查：精灵对齐/基线、hit/hurt 动画可读、HUD 遮挡、命令菜单状态、tile/platform 可读、input 与回合状态反馈。3D 查：首载可玩性、常驻 overlay 权重、相机控制/重置、菜单时 pointer-lock 转换、深度可读/剪影清晰、次要面板可折叠、resize、context loss 降级、材质光照回归、资产流式卡顿、碰撞代理与物理不一致、后处理性能悬崖。响应式查：双视口、安全区、reduced-motion、键盘/指针/暂停状态。
- 每条 finding 四要素：用户看到什么、如何复现、为何重要、归哪个子系统。
