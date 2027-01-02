# 微动作贴脸特写法（@KairoJiang逐帧拆解，2026-12-21全量吸收）
## 原理
5秒=一个情绪瞬间，循环播放拉完播。脸占画面70%+贴脸近景，眼睛锁住观众；宁可近不要远。假不假80%看眼睛：瞳孔高光点、睫毛根根分明、眼神微移不乱飘。评论补充：贴脸容错最低，先锁眼神与自然眨眼节奏再谈近。
## 五坑与对策
脸动就崩→微动作克制；塑料皮肤→保留毛孔/微痣/油光等真人证据，过度磨皮=塑料；眼睛无光→catchlights；头发耳饰手指破绽→面部修复+超分；动作太大无高级感→只做微动作。
## 提示词（原文）
首帧图："close-up portrait of a beautiful East Asian woman, long dark brown hair, pearl earrings, glossy lips, detailed iris with catchlights, natural skin texture with a small mole on cheek, grey knit sweater, hand gently touching face, soft cinematic lighting, warm and cool contrast, shallow depth of field, photorealistic, 8k"
微动作："subtle head tilt, gentle blinking, slight smile, soft breathing, hair moving slightly, camera slowly pushes in"（5秒，动作强度调低宁小勿大）
关键词组：catchlights in eyes, detailed iris, natural blinking / glossy lips, lip texture, subtle lip movement / soft cinematic lighting, warm and cool contrast, shallow depth of field / subtle head tilt, gentle breathing, slight smile
## 开源工具链（本地GPU才跑得动，无卡用云端免费额度替代）
ComfyUI底座 + Wan2.2图生视频 + LivePortrait表情驱动 + 口型同步工具口型同步 + GFPGAN面部修复（强度别拉满防塑料）+ Real-ESRGAN超分1080p+补帧30fps。
## 流程
高质量首帧→图生视频微动作→固定种子批量抽卡挑眼不飘耳饰不变形→面部修复→超分补帧→轻音乐+一句话字幕留白→发布标注AI生成、不冒充真人不用他人肖像。

## 手机举放节拍法（@kor772，2026-12-21吸收）
前置摄像头举起贴脸/放下中景交替制造节拍：中近景身体律动→突然举机贴脸（眼鼻唇满框、垂眼抿唇再抬眼锁镜头）→放下撩发转头→再举贴脸抓表情变化→贴脸特写收尾。无云台随机手持抖动，无对白口型。
脏画质约束（反精致）：抖音美颜滤镜感而非干净高清母带；保留细颗粒、色度噪点、运动拖影、短暂失焦、焦点呼吸、果冻效应、曝光/白平衡泵动、降噪涂抹、平台压缩块；720p，禁无噪点/全锐/HDR/棚拍修图/云台平滑。提示词越细完成度越高（作者实测），但注意生成额度消耗。

## 生活感关键词（@SUOHA_AI实测，2026-12-21吸收）
别写「高清、唯美」，AI理解不了。生活感六词：不看镜头、真实重量感、手持微抖、场景连贯、保留毛孔碎发、纯环境音。视频生成模型2代同提示词脸/穿搭/道具全程稳、最长30秒音画同步；代价是额度消耗比上一代快得多（作者评论），生成前算额度。复刻路线（参考图+提示词）效果优于纯文生人。
