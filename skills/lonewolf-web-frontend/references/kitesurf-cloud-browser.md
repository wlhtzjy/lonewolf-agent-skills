# Kitesurf 云端无状态浏览器（Cloudflare）

Cloudflare 的实验性浏览器引擎，跑在 Workers 隔离环境里、没有 Chromium 进程，讲 CDP 协议。2026-12-30 评测实测通过，已备成即用工具。**原址**：https://kitesurf.dev ，文档 https://developers.cloudflare.com/browser-run/kitesurf/ ，自部署源码 https://github.com/cloudflare/kitesurf （Apache-2.0）；**实测版本**：云端服务无版本号，引擎自报 Chrome/145、CDP 1.3（2026-12-30 实测）。playground 路线免下载直接连；客户端脚本为自有小脚本，照本文命令用 Node 自行复刻即可。

## 三条接入路线

1. **公开 playground（免账号，当前主用）**：WebSocket 端点 `kitesurf.dev/devtools/browser`（wss 协议），直接 CDP 连接，无需注册/Token。现成客户端 `tools/kitesurf/kitesurf.mjs`：
   ```bash
   node tools/kitesurf/kitesurf.mjs <URL>                       # 标题+渲染后正文 JSON
   node tools/kitesurf/kitesurf.mjs <URL> --eval "<JS表达式>"    # 自定义取值
   node tools/kitesurf/kitesurf.mjs <URL> --shot out.png        # 截图落盘
   ```
2. **Browser Run 托管（要账号）**：Quick Actions / CDP 端点加 `browser=kitesurf`，需 Cloudflare 账号 ID + API Token。beta 期免费、按账号限额；Workers Free 档 Browser Run 总量 10 分钟/天、并发 3、Quick Action 1 次/10 秒。beta 后价格未公布，别按 0 成本做长期账。
3. **自部署**：开源 Apache-2.0（cloudflare/kitesurf），Docker 镜像可本地跑；部署到 Cloudflare 需 Workers Paid（Dynamic Workers），与免费-only 冲突，不走。

## 实测数据（2026-12-30，云机经代理，playground 路线）

- React TodoMVC：渲染成功，正文+截图 141KB；首连 WebSocket 冷启 69 秒（疑代理/冷启，后续正常）。
- 中文维基「云计算」：正文 12,275 字、截图 292KB，总耗时 11 秒（含固定等待 6 秒）。
- Hacker News：标题+198 链接，截图 319KB，总耗时 7.8 秒（含等待 5 秒）。
- 引擎自报 Chrome/145、CDP 1.3；Target/Page/Runtime 域可用。

## 适用与边界（官方口径 + 评论区纠正）

- 适用：一次性、无状态的页面读取/截图/PDF/HTML 提取，突发批量任务；官方称同类任务 CPU/内存比 Chromium 省 3–7 倍。
- **不适用**：视频、WebGL、需要真实 TLS 指纹的机器人挑战握手、长时登录会话（无持久状态）。帖子里「不卡验证一路绿灯」是夸张——目标站不允许 AI 抓取的照样拦，Kitesurf 不是过盾工具。
- 与 Obscura 分工：Obscura 本地跑、批量并发快（5 页 6.7 秒）、不依赖外网服务；Kitesurf 在 Cloudflare 网络上出网，本地 IP/代理被目标站拦、或本机不方便跑引擎时作第二通道。登录/支付/验证码活两者都不接，走 Muse 浏览器通道。
- playground 是公开试用端点，限额与存续无承诺；只放公开 URL，不喂带凭据/私密参数的地址。
