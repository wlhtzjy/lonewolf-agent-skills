# 03 · 离线与依赖自包含

## 五查

| 查什么 | 怎么查 | 命中即 |
|---|---|---|
| 非标准库导入 | 扫 `^import` / `^from`，白名单比对 | 不通过 |
| 网络调用 | 扫 `http.client` / `urllib.request` / `requests` / `socket.connect` / `curl` / `wget` | 不通过 |
| 包外绝对路径 | 扫类 Unix 家目录前缀、Windows 用户目录前缀、挂载点前缀、`~` 与盘符路径等绝对路径模式 | 不通过 |
| 外链与第三方署名 | 扫 `http(s)://`（示例占位域名如 `example.com` 属说明性内容，需人工确认） | 人工判 |
| 可执行性 | 每个脚本 `--help` 能跑、退出码 0；shebang 有；换行 LF | 不通过 |

## 标准库白名单（常用）

`argparse json os re sys pathlib shutil hashlib time datetime math random
itertools collections textwrap unittest tempfile subprocess csv io typing
difflib glob statistics string unicodedata urllib.parse`（仅解析，不做网络请求）

出现 `urllib.request`、`http.client`、`socket`、`ssl`、`requests`、`httpx` 一律视为网络依赖。

## 路径自包含

- 脚本里只允许以**自身目录**为基准的相对路径：`Path(__file__).resolve().parent`。
- 允许引用包内 `references/`；不允许指向工作区、家目录、项目目录、历史报告。
- 需要跨会话的状态文件，只在文档里以**文件名**指称，不写绝对路径。

## 离线验收流程

1. 断开网络（或明确声明不联网）跑一遍脚本主路径。
2. 跑 `--help`，确认无导入错误。
3. 把包解压到一个全新空目录再跑一遍，确认没依赖原位置的相对路径。
4. 记录：解释器版本、命令、退出码、输出摘要。

## 检查清单

- [ ] 无非标准库导入
- [ ] 无网络调用
- [ ] 无包外绝对路径
- [ ] 每个脚本 `--help` 通过
- [ ] 空目录解压后可直接跑
- [ ] 解释器版本已记录
