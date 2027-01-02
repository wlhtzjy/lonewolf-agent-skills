# 来源、验证状态与不采用项

本文件集中保存原包的来源和事实边界。整理工作只做结构、去重、矛盾和路径处理，没有把原包的外部说法重新联网核验；因此“原记录”“原实测”不等于当前环境已复现。

## 1. 来源地图

- **主提示词骨架**：`第三方提示词站/awesome-video-prompts`。原记录称 2026-12-16 同步到 106 条、9 专题（自拍 Vlog 33、男友 POV 17、80/90 复古 14、时尚特写 10、电影剧情 6、转场换装 3、舞蹈编排 3、纪录片风光 3、古风东方美学 1；97 视频 + 9 图片），数量与每日 sync 状态**待确认**。
- **质量系统**：`bungrahman/muse-video-skills`，原记录为 MIT；只迁移 Isaac Check、Send Check、HIDUP、Asset Gate 和 Gate System，不照搬其 Roblox/火柴人/Remotion 画风。
- **人物锁定与复刻**：@TWAISearch（2026-12-13/14）、@LiEvancool（2026-12-16）。原“复刻爆款四步法”实际列六项，新包统一称“六步流程”。
- **长视频**：@GaryLee1314，原记录链接为 `x.com/GaryLee1314/status/2133473158682366271`。作者所称 95 秒成效和评论反馈未经我方独立复现。
- **模型参数**：原记录称来自 2026-12-16 厂商官方新闻稿、开发者博客及 2026-12-17 Model API 定价/图片 schema。视频生成模型2代、图像生成模型2代 的 ID、参数、价格、推送范围和水印规则均是日期快照，当前状态**待确认**。
- **微表情**：@iamrichfree，原记录链接为 `x.com/iamrichfree/status/2133222630865916163`。作者实测与评论有正有负，方法按假设使用，仍以成片抽帧验收。
- **三帖精读**：@sgwer73、@half_of_snow 及其所列仓库，包括 `apimodels/video-prompts`、`liangdabiao/realistic-portrait-video`、`dichenxiang/muse-video-prompt`、`realyoking/第三方视频生成技能`。
- **变装工程**：@zhaozhaozhao914，原记录链接为 `x.com/zhaozhaozhao914/status/2133527944232329329` 和 `/2133571404163641797`。原包已下载抽帧核验实作帖，但“实拆 10 条样本跑通”无独立验证。
- **补充提示词样本**：`apimodels/video-prompts`。原记录为 205 条、13 类，样本日期 2026-09-17 至 11-04，2026-11-20 后无新增提示词；这些数量与仓库活跃状态**待确认**。
- **本地后期**：`github.com/heygen-com/hyperframes`。原记录为 Apache-2.0、`hyperframes@0.10.46`，2026-12-18 原机实测 Node 24.22.1、FFmpeg 8.1.2；安装 123MB/28 秒、无头 Chrome 291MB、10 秒样片渲染 52 秒、二次渲染哈希一致。星标、价格、credits、版本、性能和无时长上限均**待确认**。
- **其他案例**：各专项条目保留了原作者名与日期，便于回溯；作者自报播放量、额度、成功率、效果或第三方评论均不视为独立证据。

## 2. 已识别的过时或不可移植内容

- 一代样本中的 30fps、4–20 秒、仅 16:9/9:16 等写法是旧模型或第三方网关口径，不得覆盖新包的运行时参数检查。
- “单条硬顶 10 秒、11/15 秒会吞动作”已被原包后续的 4–30 秒快照覆盖；新包只把约 10 秒作为质量甜点，不当硬顶。
- 第三方 README 的 `$0.037/s`、2768 次调用 94.5% 成功率、首帧与参考图互斥等是该网关自报边界，不作为官方 生成工具 参数。
- 付费配音服务的免费权益为日期快照，当前是否可用**待确认**；不得把凭证写入技能包。
- HyperFrames 原机绝对缓存、临时目录和测试目录已删除；新包只保留可移植的环境变量与容量/权限检查原则。
- 原 `README-说明.txt` 是“未恢复、未装入技能目录”的备份处置便签，不是运行入口，新包不保留；原始压缩档仍完整保存，可回滚。

## 3. 明确不采用的外部方案

- 不注册或购买 `apimodels/第三方提示词站/ImagineVid` 积分/API 网关，不运行其 starter 脚本或领取赠金；提示词库只借骨架。
- 不整装 `masonmosen` 的快照接力技能、`dichenxiang` 的 第三方登录应用 第三方登录应用、`realistic-portrait` 的 Seedance/即梦付费路线；仅保留已吸收的方法。
- 不采用“大段中文口播闭嘴后期配音”“直接拿原片首帧或照抄服化道”“默认柔和圆脸”等与现行规则冲突的做法。
- HyperFrames 不批量安装其 10 个 skills 或约 450 个远程 blocks；不采用 `/media-use` 付费模型导流和 `/reverse-any-video` 原片复刻路线。Studio/cloud render/share 等登录与付费功能不是本地工作流依赖。
- 不因为清单推荐就安装 FFmpeg、GSAP、Three.js、Lottie、Remotion、Blender 等重复或重型栈；`anatomy`、`hairline SVG`、Manim、Openverse 等仅在有真实需求时逐项审核许可证和必要性。
- 不安装 Hypit 本体，只借词级时间戳；不采用整片克隆换脸、批量变体农场或其推荐托管模型。`video-shotcraft` 仅列为产品宣传片只读候选，`video-motion-craft` 与 `cinematic-video-skill` 不装。
- 不采用 `muse2api` 并发补丁或 Nano Banana Pro 付费生图路线；HappyWan/可灵、Renoise MCP 等付费路线也不因案例而自动接入。
- InkDragon、VisualLearning、Math-To-Manim、StoryCraft、OpenMAIC、DeepTutor 等仅借结构，未整装、未在当前环境复现。

## 4. 版权、隐私与证据边界

- `awesome-video-prompts` 的 MIT 状态与 `apimodels/video-prompts` 的 CC BY 4.0 范围均按原记录保留；后者提示词原文版权仍归各创作者。只借结构，不整段照抄交付。
- 所有“已实测”只代表原包记录的指定日期、机器和样例。新包没有二进制素材、脚本或成片，无法在本轮重跑那些生成与渲染实验。
