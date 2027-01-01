# 服务器及其客户端

[English](SERVER_AND_CLIENTS.md) · [Español](SERVER_AND_CLIENTS_spa.md) · [Deutsch](SERVER_AND_CLIENTS_deu.md) · [Français](SERVER_AND_CLIENTS_fra.md) · [Italiano](SERVER_AND_CLIENTS_ita.md) · [日本語](SERVER_AND_CLIENTS_jpn.md) · [中文](SERVER_AND_CLIENTS_zho.md) · [Português](SERVER_AND_CLIENTS_por.md)

*本译文未经母语者审校。*

EH3D-SERVER 保存用户、机器和作业，在机器上运行作业，并向每个客户端报告进展。它是可选的。**它已针对模拟器测试过；没有任何机器通过它运行过，也没有按这些页面所述安装到真实的 CM5 上。** 参考文档在该仓库中：`docs/DEPLOY.md`（安装）、`docs/API.md`（行为）、`docs/openapi.yaml`（路由）和 `docs/AUTH.md`（登录）。

## 1. 启动

取适合你系统的软件包（[INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_zho.md)），或在 EH3D-DRILLPRO 和 EH3D-ROUTEPRO 旁用 `cargo build --release` 构建。把 `server.cfg.example` 复制为 `server.cfg` 并启动 `eh3d-server`。默认监听 `127.0.0.1:18200`：**只有本机能访问**。`eh3d-server --check` 在不启动的情况下校验设置。

要从发行版在树莓派 CM5 上安装为服务，请按 [CM5 上的服务器](../tutorials/TUTORIAL_SERVER_ON_CM5_zho.md)操作。

## 2. 创建管理员

当服务器还没有用户时，它会在控制台打印一个设置代码。

```bash
curl -X POST http://127.0.0.1:18200/api/v1/setup -H "content-type: application/json" \
     -d '{"code":"CODE","name":"NAME","password":"A-LONG-PASSWORD"}'
```

网页面板（见下文）可用表单完成同样的事。角色：**viewer** 只读；**operator** 还能准备、启动和确认作业（停止机器对任何登录开放，见第 5 步）；**administrator** 还管理用户、令牌和机器。

## 3. 添加机器

机器用 `connection.kind` 说明如何连接它：

| 类型 | 是什么 | 作业 |
|---|---|---|
| `demo` | 模拟器 | 钻孔、铣外形、G 代码 |
| `node` | 通过 EH3D-NODE-BUNGARD 连接的 Bungard CCD（节点的地址和令牌） | 钻孔、铣外形 |
| `grbl` | 服务器电脑串口上的 GRBL 控制器；需要用 `--features serial` 构建的服务器（发行包即如此构建） | G 代码 |

请从 `demo` 开始。作业先保持为 **ready**（就绪），从不自行启动。当它等待某个问题（换刀、主轴或激光开启前的确认）时，由人来回答。

## 4. 网页面板（EH3D-STUDIO）

把 Studio 软件包解压到一个文件夹，将 `server.cfg` 中的 `studio_dir` 设为该文件夹并重启。在浏览器中打开服务器地址（`http://127.0.0.1:18200/`）。

## 5. 工作站：谁能启动机器

当 `auth_start_needs_station` 开启（默认）时，只有在**已注册工作站**上进行的登录才能启动、确认、恢复或授权会运动的机器的作业；其他任何登录都按手机对待。管理员在 Studio 的 Security 页面的 Stations 卡片中注册工作站（或用 `POST /api/v1/auth/stations`）；其以 `eh3dst_` 开头的密钥只显示一次。**任何登录都可以停止机器**，无论角色或工作站。手机应用同样向任何登录提供停止操作：停止所有机器的按钮，以及停止某台机器或其作业。唯一的例外是没有自身停止接口的插件机器，其作业只有操作员能取消；此时应用会让查看者使用停止所有机器。

## 6. 电脑上的程序

为每个程序创建一个令牌（`POST /api/v1/tokens`；只显示一次；除非另行指定，有效期 90 天）。启动机器作业的程序需要按名称指定的 `jobs:start` 权限范围。

在 DRILLPRO、ROUTEPRO 和 BUNGARD-GUI 中，在机器文件里写入：

```text
connection = server
server_address = 192.0.2.10:18200
server_token = TOKEN
server_machine = ID-OF-THE-MACHINE
```

其他程序（ISOCAM、STENCILCAM、AUTOLEVEL、CAM-DEBUGGER、PHOENIX 程序）有各自的 `server_address`、`server_token` 和 `server_machine` 设置，主要用于在服务器上保存结果或发送作业。它们的 README 列出了这些设置。

## 7. 手机和触摸屏

* **EH3D-ANDROID-CONTROL**：输入服务器地址和端口 18200 后登录。它显示机器和作业，停止作业（需确认两次），准备作业并回答问题。早期版本在一部手机上安装并试过；没有任何版本针对真实服务器试过。
* **EH3D-IOS-CONTROL**：移植了相同的规则；该应用尚未构建或运行。
* **EH3D-NODE-BUNGARD-HMI 和 EH3D-NODE-HMI-GUI**：作为服务器客户端的触摸屏；其固件未在模块上运行过。

默认情况下手机不能启动机器（第 5 步）。

## 8. 从其他电脑访问

在服务器电脑上创建管理员之后，设置 `listen = 0.0.0.0:18200` 或开启 `network_open`。服务器本身不做 HTTPS：请在前面放一个代理（EH3D-SERVER 的 `docs/DEPLOY.md`，HTTPS 一节），并让它留在你自己的网络或 VPN 内。没有 HTTPS 时，密码以明文传输。不要把它开放到互联网。

## 9. 可选功能，默认全部关闭

只读监视 3D 打印机（`printers_enabled`）、贴片节点（`pnp_nodes_enabled`）、从 Studio 更新（`updates_dir`）、在网络上宣告服务器（`mdns_announce`）。`server.cfg.example` 描述每个键，Studio 会连同风险一起呈现。请备份 `data_dir`：它是服务器的全部记忆。
