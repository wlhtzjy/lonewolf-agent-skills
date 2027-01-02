# Obscura 无头浏览器（本地引擎）

Rust + V8 无头浏览器引擎，Apache-2.0。**原址**：https://github.com/h4ckf0r0day/obscura （releases 页下对应平台包，验 sha256 后运行）；**实测版本**：obscura 0.3.0（2026-12-30 实测通过）。拿到本技能包的智能体照原址自行下载，装到技能包外工具目录或 PATH。
二进制：`tools/obscura/obscura`（+ 同目录 `obscura-worker`，批量 scrape 依赖它，两文件不可分开）。
release 包 sha256：ec768f4ebe0148c32985e62114397a86974691e9f0364d14b24057aab4df1bdd（2026-12-27 构建）。

## 本机必备参数

云机出网走 egress 代理，Obscura 的 SSRF 守卫默认拦截代理的私网地址，**所有联网命令必须加全局参数 `--allow-private-network`**（放在子命令前）。
注意：该参数同时放行真正的私网地址，只对自己选定的 URL 使用，不拿它抓不可信来源给的 URL 列表。

## 常用命令

```bash
OB=tools/obscura/obscura
$OB --allow-private-network fetch <URL> --eval "document.title"      # 取标题/执行 JS 取值
$OB --allow-private-network fetch <URL> --dump text --output out.txt  # 渲染后正文
$OB --allow-private-network fetch <URL> --dump links                  # 链接清单
$OB --allow-private-network fetch <URL> --screenshot page.png         # 截图（render 版）
$OB --allow-private-network scrape <URL...> --concurrency 5 --eval "document.title" --format json  # 批量并发
$OB --allow-private-network serve --port 9222                         # CDP 服务，接 Puppeteer/Playwright
```

## 实测数据（2026-12-30，云机经代理）

- 单页 fetch example.com：1.6s（含代理往返）；截图 1.1s、86KB PNG。
- 批量 5 页并发 5：总 6.7s，单页 1.5–6.7s，JSON 结果带每页耗时。
- 在线单页有 settle 等待（默认上限 5s，页面静默即返回），单页正文提取不比 browser.open 快；优势在批量并发与低内存（空闲约 11MB，帖图实测）。
- `--file` 是 URL 列表批量模式，只支持 `--dump original`，渲染批量用 `scrape`。

## 适用与边界

- 适用：脚本轮询、批量扫站、清单对比、价格/页面变更检查、批量截图——替代 Chromium 省内存。
- 不适用：登录态、支付、验证码、需要真人浏览器的活，仍走 Muse 浏览器通道。
- stealth 变体（指纹/TLS 伪装）是单独 release 包，未安装；确需再下 `-stealth` 包并先静态扫描。
- 更新：从 GitHub releases 下新包，记 sha256，静态扫 strings 查钱包/凭据窃取迹象后再替换。
