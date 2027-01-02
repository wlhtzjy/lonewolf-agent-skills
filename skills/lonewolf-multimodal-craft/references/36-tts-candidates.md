# 开源配音模型候选（北京话口播线）

口径：评测口播定版北京话、只选开源可部署模型；声音未定版。实测第一条挑最难样本（中文长句、多音字、情绪转折），不拿短句证明能跑。克隆声音须有授权参考音频并标注 AI 生成。

## 已判死（不重试）
- OmniVoice、CosyVoice3 北京版、ChatTTS：已听判不合格（2026-12 记忆口径）。

## 待听判
- VoxCPM2（2B）：中文 WER 3.88、相似度 74.99（IndexTTS 仓库 CV3-Eval 表，2026-12-30 查）。
- Qwen3-TTS（1.7B）：中文 WER 3.27（同表最优）、相似度 73.02。

## 新增候选：IndexTTS-2.5（2026-12-31 评测）
- Bilibili 开源，仓库 github.com/index-tts/index-tts，25.7k 星；0.8B 参数，中/英/日/西/阿五语。
- 独有控制：音色与情绪分离（参考音频定音色、情绪向量/情绪文本定情绪）、语速 duration_factor 0.5–2.0、多音字拼音标注（如 <行|XING2>）、中文参考跨语种生成。
- 官方数据：中文 WER 4.36（弱于 VoxCPM2/Qwen3-TTS）、相似度 77.10（强于两者）；4090 上 RTF 约 0.206。帖子称本机 CPU 可跑但未给配置与耗时，0.8B 自回归模型 CPU 大概率慢，未实测不承诺。
- 许可：bilibili Model Use License，商用须联系 indexspeech@bilibili.com——变现内容用它之前先核许可，不是 Apache/MIT 那种随便商用。
- 在线试用：huggingface.co/spaces/IndexTeam/IndexTTS-2.5-Demo（先在线听判，再决定下不下载模型）。
- 判定线：在线 demo 用北京腔参考音频测中文长句+多音字+情绪三样本，听判过关才进本地部署候选；不过关与已判死三家同列。
