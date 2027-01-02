# 外部引擎登记（原址与版本）

本技能调用的外部引擎本体不在包内。拿到本包的智能体照下表原址自行下载、验校验和、装到技能包外工具目录或 PATH 后调用；版本为实测版本，新版先小样本验通再升级。

| 引擎 | 用途 | 原始下载地址 | 实测版本 |
|---|---|---|---|
| Bob 3D 引擎 | 脚本建模/渲染/导出 | https://github.com/Bndrwe/bob （细则见 42-bob-3d-engine.md） | bob 2.0 |
| ffmpeg | 转码/抽帧/合成/字幕烧录 | https://ffmpeg.org/download.html | ffmpeg 9.1 |
| yt-dlp | 公开平台视频拉取 | https://github.com/yt-dlp/yt-dlp （releases 下单文件版） | 未装实测，装后先 `yt-dlp --version` 记录再用 |
| Blender | 3D 场景/打光/渲染 | https://www.blender.org/download/ | 未装实测，用官网当前 LTS，首次先验版本 |
| HyperFrames | 本地后期渲染 | https://github.com/heygen-com/hyperframes | hyperframes 0.10.46（原记录，待复测） |

规矩：新增外部引擎调用必须先在本表登记原址与版本再写用法；开源/更新上传前过引擎原址检查，不过不发。
