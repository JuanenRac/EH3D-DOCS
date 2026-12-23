# 退出码与故障排除

[English](TROUBLESHOOTING.md) · [Español](TROUBLESHOOTING_spa.md) · [Deutsch](TROUBLESHOOTING_deu.md) · [Français](TROUBLESHOOTING_fra.md) · [Italiano](TROUBLESHOOTING_ita.md) · [日本語](TROUBLESHOOTING_jpn.md) · [中文](TROUBLESHOOTING_zho.md) · [Português](TROUBLESHOOTING_por.md)

*本译文未经母语者审校。*

## 命令行工具的退出码

| 代码 | 含义 |
|---|---|
| `0` | 完成 |
| `1` | 未完成：检查发现了问题或无法判定，或文件无法读写 |
| `2` | 用法错误：未知的选项或命令，或缺少内容 |
| `3` | 完成但有警告（例如 `eh3d-camdebug`，或 `phoenix` 导入时遗漏了部分内容） |
| `10` | 有事可做（更新器：有可用更新） |

并非所有程序都已遵循此表；[CONVENTIONS.md](../CONVENTIONS.md) 列出了差异。**请阅读输出的最后几行**，其中说明了什么失败了。在脚本中，把 0 以外的任何代码（若可接受警告，则 3 除外）视为停止。

## 程序

| 现象 | 原因与处理 |
|---|---|
| 因缺少 `EH3D-...` 文件夹而构建失败 | 把该仓库克隆到本仓库旁边（[GETTING_STARTED.md](GETTING_STARTED_zho.md)） |
| 钻孔文件被拒绝：没有数字格式 | 文件没有说明数字的写法。向生成它的程序核实，并给出 `--drill-format`（`mils`、`inch-2.4-tz`、`inch-2.4-lz`、`metric-3.3-tz`、`metric-3.3-lz`）；选错会使孔位移动 |
| 错误指出设置文件中的某一行 | 未知、重复或超范围的键：修改该行 |
| `check` 或 `simulate` 以 1 结束但没有列出问题 | 结果无法定论：文件的一部分无法检查 |
| 输出文件已存在 | 有些程序从不覆盖文件：换一个名称，或在程序支持时使用 `--force` 或 `--overwrite` |
| 作业运行但机器不动 | 没有机器文件，或 `connection = demo`：那是模拟器 |
| 中文或日文显示为空方块 | 安装 CJK 字体 |
| Linux 上没有窗口 | 窗口需要 X11 或 Wayland；通过 SSH 时使用 DRILLPRO 或 ROUTEPRO 的 `console` 版本 |
| 项目提示已过时 | 生成结果后作业发生了变化：重新生成结果 |

## 服务器

API 错误的格式为 `{"error": "code", "detail": "..."}`。

| 现象 | 原因与处理 |
|---|---|
| 其他电脑无法连接 | 默认只监听本机：见 `listen` 和 `network_open` |
| 启动时以 1 退出 | 端口被占用或无法打开数据文件夹 |
| 以 2 退出 | 某项设置或文件未通过检查：运行 `eh3d-server --check` |
| `403 https_required` | 客户端不在私有网络中：使用 HTTPS 代理 |
| `429 throttled` | 错误密码过多：请等待 |
| `403 forbidden` / `forbidden_scope` | 角色过低 / 令牌缺少该权限范围 |
| 手机或新浏览器无法启动作业 | 它不是已注册的工作站（[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_zho.md)） |
| `409 machine_busy` | 一台机器同一时间只能有一个作业 |
| `422 wrong_machine` | 该类作业不能发往该类连接 |
| `409 question_changed` | 作业现在询问别的问题：重新阅读并回答它 |
| `422 paths_changed` | 作业创建后机器设置已更改：查看新路径后重新启动 |
| `422 no_work` | 所有刀具或孔都被排除了 |
| `grbl` 机器上的 G 代码作业立即失败 | 服务器构建时没有 `--features serial` |
| `/api/v1/health` 的 `status` 为 `degraded` | 磁盘无法写入文件，或某个线程失败：查看日志并重启 |

服务器的所有代码列在 EH3D-SERVER 的 `docs/error-codes.json` 中，套件的代码族见 [ERROR_CODES.md](../ERROR_CODES.md)。

## 节点

| 现象 | 原因与处理 |
|---|---|
| 节点拒绝控制 | 未设置令牌或令牌错误 |
| 面板返回 `409 machine_armed` | 某个程序正占用机器：在其释放前不保存设置 |
| 忘记了密码 | 上电后前三十秒内按住 BOOT 八秒：设置和用户被清除（EH3D-NODE-BUNGARD） |
| 节点再次开启 `EH3D-SETUP-...` | 一段时间未获得地址：重新设置网络 |

这些内容来自固件文档，固件未在电路板上运行过。

## 校验失败的下载

不要运行它。从仓库的发行页面重新下载，并核对你使用的密钥（[INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_zho.md)）。

## 报告问题

在相应程序的仓库中提交 issue，附上版本、命令、输出以及能重现问题的小型虚构文件。不要粘贴真实的电路板、令牌或密码。安全漏洞请私下报告（仓库的 `SECURITY.md`）。
