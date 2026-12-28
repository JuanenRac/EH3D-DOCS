# 生产制造：从设计到工厂再返回

[English](FABRICATION.md) · [Español](FABRICATION_spa.md) · [Deutsch](FABRICATION_deu.md) · [Français](FABRICATION_fra.md) · [Italiano](FABRICATION_ita.md) · [日本語](FABRICATION_jpn.md) · [中文](FABRICATION_zho.md) · [Português](FABRICATION_por.md)

一个 `.eh3d` 项目可以带上他人制造产品所需的内容，并把制造结果带回来。本指南说明其中放什么、谁能看到、什么会被送出。包含全部命令的操作步骤见[教程](../tutorials/TUTORIAL_FABRICATION_zho.md)，其中使用一个虚构的示例。

**仅在计算机上试验过。** 没有任何工厂、装配商、芯片烧录器或仪器参与，也没有真实批次返回。格式为 [EH3D-SPEC](https://github.com/JuanenRac/EH3D-SPEC) 的 1.1 版。这里描述的程序可能比其最新发布版本更新：请查看各自的 CHANGELOG。

## 分支

| 分支 | 内容 |
|---|---|
| `code` | 各软件项目的源码、以文本形式记录的构建命令、许可证清单 |
| `firmware` | 带大小、SHA-256 和地址的已构建镜像、烧录步骤、许可证清单 |
| `assembly` | 零件、带图片的装配步骤、拧紧力矩 |
| `test` | 测试计划：步骤、仪器、限值、测试所用固件 |
| `production` | 批次与单元：序列号、烧录和测量内容、不合格项 |
| `product` | 变体、标签、包装、手册、声明、备件、支持地址 |

项目的其他分支（电路板、制造数据、贴装位置、CAD、机床程序）不在此重复。程序打开文件并不会使分支中的任何内容被构建、运行或烧录。测试计划中的限值只是信息：它不授权施加电压或执行运动。

## 在哪里操作

| 任务 | EH3D-STUDIO 配合 EH3D-SERVER | EH3D-SUITE-LAUNCHER（无服务器） | EH3D-COMMON 的 `eh3d-project` |
|---|---|---|---|
| 编写分支 | 用于 `code`、`firmware`、`assembly`、`test`、`product` 的表单 | 仅列出 | 每个分支来自一个文件夹 |
| 制作签名包 | 可以；签名用 `eh3d-project sign-request` 生成 | 可以 | 可以 |
| 用密码加密分支 | 制作包时 | 不可以 | `encrypt-branch` |
| 导入批次结果 | 可以，需工厂的公钥 | 可以 | 可以 |
| 接受无法验证签名的结果 | 不提供 | 仅通过默认关闭的选项 | 仅使用 `--accept-unsigned` |

在 Studio 中是**设计与生产**页面的**生产制造**卡片。它需要服务器开关 `fabrication_enabled`，默认关闭，须由管理员开启；开启前服务器返回 `409 fabrication_off`。手机应用和触摸屏没有生产制造部分。

## 服务器上谁能看到什么

| 操作 | 最低角色 |
|---|---|
| 查看分支、下载其中的文件、查看包会包含什么 | 查看者 |
| 新建文件、写入分支、制作并签名包、检查和导入结果 | 操作员 |
| `developer` 配置，或勾选了源码的包 | 管理员 |
| 读取源码，或下载含源码项目的完整文件 | 管理员 |

令牌还需要 `projects:read` 或 `projects:write` 权限范围，且该人员须有权访问该项目。启动器和命令行没有角色：能读取文件的人就能读取其中所有未加密的内容。

## 源码、机密与许可证

* **源码**指 `code`、`cad` 中的设计以及 `origin/` 下导入的原始文件。仅在 `developer` 配置下，或由人为本次导出手动勾选时才会送出。
* **机密**在写入分支和制作包时会被拒绝：私钥、保存的密码和令牌。对名称和文本的检查无法发现所有机密；发送前请查看文件列表。
* **许可证：** `firmware` 没有清单不能送出。属于 copyleft 或许可证未知的组件会在警告中列出。程序不判断你是否必须提供源码。
* **加密：** 名称、大小和分支列表仍然可读。密码请通过与文件不同的途径发送。服务器不加密 `common`、`firmware` 和 `production`。
* **个人数据**不允许写入 `production`：操作员和工位使用代码。备注是自由文本，请阅读收到的备注。

## 给工厂的包

| 配置 | 包含的分支 |
|---|---|
| `pcb-fab` | `manufacturing`，以及添加时的 `pcb` |
| `assembly` | `manufacturing`、`pnp`、`assembly`，以及添加时的 `pcb` |
| `ems` | `manufacturing`、`pcb`、`pnp`、`assembly`、`3dp`、`cnc`、`laser`、`firmware`、`test`、`product` |
| `developer` | 全部分支，含源码 |
| `return` | 仅 `production`（工厂返回的内容） |

配置只取项目中已有的分支。包是一个新文件，项目本身不变。写出前会先显示内容，并在所有者的计算机上用所有者的 Ed25519 密钥签名。私钥绝不发送给服务器，浏览器也绝不索要。请通过与包不同的途径把公钥（`.pub` 文件）交给工厂。

## 批次与结果

工厂每个批次返回一个文件，用自己的密钥签名。所有者导入它：其他项目的批次被拒绝；没有能用所给密钥验证的签名的返回被拒绝；已存在但内容不同的批次仅在你明确指示时替换。导入会移除项目签名：请重新签名。

## 它不做什么

它不烧录芯片、不控制测试仪器，也不检查工厂是否按计划执行。烧录结果就是工厂填写的内容。通过线缆烧录不会检查镜像签名，除非芯片本身会检查。签名说明谁制作了文件，并不说明产品安全或符合某项标准。使用真实固件的示例是 [EH3D-NODE-BUNGARD 的制造试点](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_zho.md)；其上板测试尚未进行。
