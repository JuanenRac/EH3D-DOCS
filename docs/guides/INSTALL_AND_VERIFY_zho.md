# 安装发行版并校验下载

[English](INSTALL_AND_VERIFY.md) · [Español](INSTALL_AND_VERIFY_spa.md) · [Deutsch](INSTALL_AND_VERIFY_deu.md) · [Français](INSTALL_AND_VERIFY_fra.md) · [Italiano](INSTALL_AND_VERIFY_ita.md) · [日本語](INSTALL_AND_VERIFY_jpn.md) · [中文](INSTALL_AND_VERIFY_zho.md) · [Português](INSTALL_AND_VERIFY_por.md)

*本译文未经母语者审校。*

## 发行版包含什么

| 文件 | 是什么 |
|---|---|
| 软件包 | 程序（Windows 为 `.zip`，Linux 和 macOS 为 `.tar.gz`）、固件映像（`.bin`）、Android 应用（`.apk`）、Studio 页面或源码归档 |
| `<package>.sha256` | 该软件包的 SHA-256：表明文件完整到达 |
| `<package>.sig` | 该软件包的 OpenSSH 签名：表明制作者（Android 应用没有单独的签名，由记录签名覆盖） |
| `eh3d-release.json` | 记录：仓库、版本，以及每个文件的架构、大小和 SHA-256 |
| `eh3d-release.json.sig` | 记录的签名 |
| `SHA256SUMS` | 许多发行版有（并非全部）：把发行版中其他文件的 SHA-256 列在一个清单里 |

每个软件包都有自己的 `.sha256`，记录列出全部。`SHA256SUMS` 没有签名：和 `.sha256` 一样，它只表明文件完整到达，因此不能代替下面的签名校验。记录出现之前发布的版本只有每个文件的 `.sha256` 和 `.sig`。

## 选哪个软件包

| 你的环境 | 选择以此结尾的文件 |
|---|---|
| Windows 64 位（32 位） | `windows-x86_64.zip`（`windows-x86.zip`） |
| PC 上的 Linux | `linux-x86_64.tar.gz` |
| CM5 或其他 64 位 ARM 上的 Linux | `linux-aarch64.tar.gz`（为服务器发布） |
| Apple 芯片（Intel）的 macOS | `macos-arm64.tar.gz`（`macos-x86_64.tar.gz`） |
| 节点或触摸屏 | 首次用线缆烧录用 `-complete.bin`，从节点面板升级用 `-app.bin`；文件名还标明电路板（`s3-eth`、`s3-wifi`、`p4`） |

并非每个仓库都发布所有系统。DRILLPRO 和 ROUTEPRO 还发布在终端中运行的 `console` 软件包。

## 校验

1. 把软件包和另外四个文件放进一个文件夹。
2. 把发行版公钥保存为名为 `allowed_signers` 的文件。要保存的行及其指纹见 [RELEASE_KEY.md](../RELEASE_KEY.md)。请从本仓库获取，不要从下载的文件夹中获取。
3. 简便方法：使用 Python 和 `ssh-keygen`，在本仓库的副本中执行：

```bash
python tools/verify_release.py --dir path/to/folder --signers allowed_signers
```

`VERIFY_RELEASE=PASS`（退出码 0）表示文件夹中的每个文件都有依据：与其 `.sha256` 相符、其 `.sig` 是该密钥的有效签名，并与已签名的记录一致。没有任何依据的文件（新加入文件夹的文件，或其中的子文件夹）会被点名并判为失败。记录中列出但文件夹里没有的文件，用 `--dir` 时只给出警告（`WARNING`），用 `--repo` 和 `--all` 时判为失败。退出码 1 表示有问题，每行说明是什么问题；2 表示用法错误。

4. 手动（Linux 或 macOS）：

```bash
sha256sum -c PACKAGE.sha256          # macOS: shasum -a 256 -c PACKAGE.sha256
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE
ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s eh3d-release.json.sig < eh3d-release.json
```

Windows PowerShell 没有 `<` 重定向，请使用：

```powershell
(Get-FileHash .\PACKAGE -Algorithm SHA256).Hash
Get-Content .\PACKAGE.sha256
cmd /c "ssh-keygen -Y verify -f allowed_signers -I eh3d-release -n eh3d-release -s PACKAGE.sig < PACKAGE"
```

回答必须是 `Good "eh3d-release" signature`。然后打开 `eh3d-release.json`，确认它写明了你想要的仓库和版本，以及你的文件及其 SHA-256。若有任何不符，不要运行该文件。

签名由你自己校验，而不是由操作系统校验：它不是 Windows 或 macOS 的代码签名证书。

## 安装

桌面程序不需要安装程序：把归档解压到你自己的文件夹中，运行里面的程序。请让文件夹中的文件保持在一起（有些软件包在程序旁附带 PDF 库、配置示例或指南）。

* **服务器与网页面板**：[SERVER_AND_CLIENTS.md](SERVER_AND_CLIENTS_zho.md) 和 EH3D-SERVER 的 `docs/DEPLOY.md`。
* **Android 应用**：按上述方法校验文件夹，然后允许从该来源安装并安装 `.apk`。只有两者使用相同的 Android 密钥签名时，更新才能覆盖安装旧应用。
* **iPhone 应用**：没有可安装的软件包；必须在装有 Xcode 的 Mac 上构建，而且从未作为完整应用构建或运行过。
* **节点固件**：[NODES_AND_SAFETY.md](NODES_AND_SAFETY_zho.md)。没有任何映像在电路板上运行过。

## 更新

CM5、开发电脑和现代界面的更新方法见 [UPDATING.md](../UPDATING.md)，不使用 GitHub、从发行版文件夹工作的方法见 [LOCAL_WORK.md](../LOCAL_WORK.md)。它们都还没有更新过真实的安装。
