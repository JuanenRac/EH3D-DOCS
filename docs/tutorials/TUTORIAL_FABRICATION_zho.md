# 教程：从设计到工厂再返回

[English](TUTORIAL_FABRICATION.md) · [Español](TUTORIAL_FABRICATION_spa.md) · [Deutsch](TUTORIAL_FABRICATION_deu.md) · [Français](TUTORIAL_FABRICATION_fra.md) · [Italiano](TUTORIAL_FABRICATION_ita.md) · [日本語](TUTORIAL_FABRICATION_jpn.md) · [中文](TUTORIAL_FABRICATION_zho.md) · [Português](TUTORIAL_FABRICATION_por.md)

以一个虚构的产品（小型指示面板）为例，把工厂需要的内容放入一个 `.eh3d` 文件，制作签名包，扮演工厂，再导入返回的内容。请先阅读[生产制造指南](../guides/FABRICATION_zho.md)。

**已检查的内容：** 这些步骤在计算机上使用从 EH3D-COMMON 主分支构建的 `eh3d-project`、以文件夹 [fabrication_example](fabrication_example/) 中的示例执行过，EH3D-SPEC 的 `validate.py` 接受其中保存的三个包。**没有任何工厂、芯片、烧录器或仪器参与。返回的批次是虚构的。** 固件镜像不是程序。

## 开始之前

需要 git、Rust 和 Python 3.12 或更高版本。EH3D-COMMON 的最新发布版本可能早于这些命令，因此请从主分支构建：

```bash
git clone https://github.com/JuanenRac/EH3D-COMMON
git clone https://github.com/JuanenRac/EH3D-SPEC
cargo build --release --manifest-path EH3D-COMMON/Cargo.toml -p eh3d-project
```

程序位于 `EH3D-COMMON/target/release`（或你的共享 target 文件夹）。把 `fabrication_example` 中的 `code`、`firmware`、`assembly`、`test`、`product` 和 `factory` 文件夹复制到与 `EH3D-SPEC` 并列的新空文件夹中，在那里操作。生成的密钥和包都留在该文件夹；不要发布 `.key` 文件。

## 1. 创建项目

```bash
eh3d-project new panel.eh3d --name "Indicator panel"
eh3d-project fabrication create panel.eh3d code code
eh3d-project fabrication create panel.eh3d firmware firmware
eh3d-project fabrication create panel.eh3d assembly assembly
eh3d-project fabrication create panel.eh3d test test
eh3d-project fabrication create panel.eh3d product product
eh3d-project fabrication validate panel.eh3d
eh3d-project fabrication list panel.eh3d
```

`validate` 结束时没有错误。`list` 显示五个分支。查看 `firmware/firmware.json`：它记录了镜像及其大小和 SHA-256，其 `fuse` 步骤标记为不可逆，因此烧录芯片的程序必须对每个单元向人确认。

## 2. 制作给工厂的包

```bash
eh3d-project keygen owner.key
eh3d-project export panel.eh3d factory.eh3d --profile ems
eh3d-project export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
python ../EH3D-SPEC/tools/validate.py factory.eh3d --require-project-signature --pubkey owner.key.pub
```

`keygen` 会要求输入密钥密码。第一个 `export` 只显示将送出的文件，以代码 3 结束，不写任何内容。阅读列表：`ems` 配置包含 `firmware`、`assembly`、`test` 和 `product`，不含 `code`。它警告 `example-bootloader` 属于 copyleft：是否必须提供其源码由你决定。把 `factory.eh3d` 发给工厂，`owner.key.pub` 通过另一途径发送。

## 3. 在工厂

```bash
eh3d-project verify factory.eh3d --require-project-signature --pubkey owner.key.pub
eh3d-project extract-branch factory.eh3d firmware out_firmware
eh3d-project extract-branch factory.eh3d test out_test
eh3d-project info factory.eh3d
```

工厂先检查你的签名，再取出镜像和测试计划。把 `info` 在第一行括号中显示的标识符写入 `factory/lots/lot-001/lot.json`，替换 `@PROJECT_ID@`。`units.jsonl` 和 `issues.jsonl` 是虚构的结果：一个单元通过，一个不通过。

```bash
cp factory.eh3d work.eh3d
eh3d-project fabrication create work.eh3d production factory
eh3d-project keygen factory.key
eh3d-project export work.eh3d return.eh3d --profile return --key factory.key --yes
```

工厂用自己的密钥签名，并返回 `return.eh3d` 和 `factory.key.pub`。返回件只含 `production`，不含你的设计。

## 4. 导入结果

```bash
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub
eh3d-project import-results panel.eh3d return.eh3d --pubkey factory.key.pub --yes
eh3d-project sign panel.eh3d --key owner.key --project
eh3d-project fabrication list panel.eh3d
python ../EH3D-SPEC/tools/validate.py panel.eh3d --require-project-signature --pubkey owner.key.pub
```

第一条命令显示批次、单元、签名和缺陷备注，以代码 3 结束。第二条执行导入。没有 `--pubkey` 不会导入任何内容。不要对真实结果使用 `--accept-unsigned`。导入会移除项目签名，请重新签名。

## 用窗口或服务器做同样的事

在 EH3D-SERVER 开启 `fabrication_enabled` 后，打开 EH3D-STUDIO 的**设计与生产**页面中的**生产制造**卡片：选择项目文件、编辑分支并导出包。Studio 把服务器的请求保存为 `prepare.json`，你在自己的计算机上签名：

```bash
eh3d-project sign-request prepare.json --key owner.key --source panel.eh3d --out sign.json --yes
```

然后把 `sign.json` 交回 Studio，它会下载已签名的包。参见[为已准备的包签名](https://github.com/JuanenRac/EH3D-COMMON/blob/main/docs/SIGN_REQUEST.md)。没有服务器时，EH3D-SUITE-LAUNCHER 通过窗口或命令行完成同样的事（它不编辑分支）：

```bash
eh3d-launcher fabrication list panel.eh3d
eh3d-launcher fabrication export panel.eh3d factory.eh3d --profile ems --key owner.key --yes
eh3d-launcher fabrication import panel.eh3d return.eh3d --pubkey factory.key.pub --yes
```

## 这不能证明什么

有效的文件不等于好的产品。这些检查证明文件原样到达，并用你提供的密钥签过名。这里既不烧录芯片，也不应用测试计划中的任何限值。使用真实固件的示例（尚未上板测试）是 [EH3D-NODE-BUNGARD 的试点](https://github.com/JuanenRac/EH3D-NODE-BUNGARD/blob/main/docs/FABRICATION_PILOT_zho.md)。
