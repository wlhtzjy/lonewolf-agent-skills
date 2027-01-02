# UI 动效库清单（2026-12-31 蒸馏，half @halfxai 帖）

口径：咱们空间多为单文件 HTML，React 库不能直接装；价值在选型与效果模式——React 项目直接用，单文件空间照效果用原生 CSS/JS 复刻核心动效，不为一个动效引入整套框架。引入前核各仓库当前许可与包体，动效加多了页面变重是真代价（评论区已有人质疑），只挑页面真正需要的一两个。

| 库 | 仓库 | 解决什么 | 咱们怎么用 |
|---|---|---|---|
| Liquid Glass React | rdev/liquid-glass-react | 液态玻璃折射、苹果式质感 | 单文件用 backdrop-filter + SVG 折射滤镜近似 |
| Motion | motiondivision/motion | 弹簧动画、布局变化平滑让位 | 模式参考：布局动画 FLIP 思路原生可复刻 |
| NumberFlow | barvian/number-flow | 数字逐位滚动、符号对齐 | 额度/统计类空间数字变化时原生复刻 |
| dnd kit | clauderic/dnd-kit | 拖拽排序、相邻项提前让位 | 清单类空间拖拽排序的交互模式参考 |
| Animate UI | imskyleen/animate-ui | 开关回弹、按钮等待/完成状态 | 按钮状态机模式：等待→完成带回弹 |
| React Bits | DavidHDev/react-bits | 标题逐字入场、低速动态背景 | 文字入场模式，背景动效保持低速不抢戏 |
| Magic UI | magicuidesign/magicui | 复制按钮、进度条等微交互组件 | 微交互清单参考，开箱模式照抄交互不抄代码 |
| Bézier Easing | gre/bezier-easing | 贝塞尔缓动曲线调节奏 | 缓动参数参考：起步与减速分开调 |

选型判据：先问页面缺哪种反馈（数字变化/拖拽/状态切换/入场），只补那一种；「苹果官网水准」是话术，动效数量不等于质感，缓动节奏和克制才是。
