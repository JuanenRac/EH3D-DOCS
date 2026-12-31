# 节点、触摸屏与安全

[English](NODES_AND_SAFETY.md) · [Español](NODES_AND_SAFETY_spa.md) · [Deutsch](NODES_AND_SAFETY_deu.md) · [Français](NODES_AND_SAFETY_fra.md) · [Italiano](NODES_AND_SAFETY_ita.md) · [日本語](NODES_AND_SAFETY_jpn.md) · [中文](NODES_AND_SAFETY_zho.md) · [Português](NODES_AND_SAFETY_por.md)

*本译文未经母语者审校。*

## 原则

**本套件的任何程序、节点或屏幕都不是安全装置。** 急停、限位开关、防护罩、外壳和联锁属于机器本身，其接线应保证在所有电脑和电路板断电时仍然有效。软件力求在故障时倾向于停止和拒绝，但**这些都没有在真实硬件上得到证明**：本套件的任何固件都没有烧录到电路板上或在其上运行过。

## 电路板

| 电路板 | 用途 | 状态 |
|---|---|---|
| EH3D-NODE-BUNGARD（ESP32-S3） | 把 Bungard CCD 控制单元的 RS-232 端口接入网络，读取其指示灯，驱动主轴 | 固件可构建；从未在电路板上运行；载板只是纸面设计 |
| EH3D-NODE-BUNGARD-AUX（ESP32-S3） | 装在钻头上：激光测台面高度、主轴转速和温度、相机、LED 灯环、一个保护输出 | 固件可构建；从未运行；没有读取过任何传感器 |
| EH3D-NODE-BUNGARD-HMI、EH3D-NODE-HMI-GUI（ESP32-P4 屏幕） | 机器旁的触摸面板 | 映像已构建；从未在模块上运行；尚未与机器直接连接 |
| EH3D-NODE-PNP-HEAD、EH3D-NODE-PNP-FEEDER | 贴片机的贴装头和带式供料器 | 规则和模拟器；已发布实验性固件映像，**从未在电路板上运行** |

## 出现故障时机器节点的行为（仅在电脑上测试过）

* 没有正确的令牌，它不接受任何会引起运动的操作；未设置令牌时拒绝控制。
* 只有链路处于布防状态时才接收字节。
* 链路静默 3 秒（`idle_ms`）或中断：清空队列、关闭驱动器，主轴转速归 0。有一个默认关闭的开关，可改为让它完成已排队的作业。
* 其面板有供管理员使用的停止按钮。
* 它有一个**物理急停输入，出厂时关闭**（`machine.estop`）：关闭期间，节点不会读取接在上面的按钮。用 `estop.enabled` 打开它（面板会再次要求输入密码），通过带保护的输入把按钮接成对地的常闭回路（`docs/WIRING.md`），并做测试：按下按钮，以及拔掉一根线（`docs/HARDWARE_CHECKLIST.md`）。它通过固件停止主轴和运动，因此不能代替机器本身的停止回路。节点只能通过指示灯看到限位开关。
* 链路未加密。请把节点放在独立的网络中。

钻头节点在主轴过快或过热时断开其保护输出，并把无响应的温度传感器视为过热。该输出是给控制单元停止线路的信号，而不是其替代：接线应保证节点失效时主轴停止。

贴片节点在收不到服务器消息时进入安全状态并等待人工处理。

## 节点首次设置（尚未在电路板上试过）

1. 下载**你的电路板**的 `-complete.bin` 并校验（[INSTALL_AND_VERIFY.md](INSTALL_AND_VERIFY_zho.md)）。
2. 用线缆烧录：`python -m esptool --chip esp32s3 -p PORT write_flash 0x0 IMAGE-complete.bin`。
3. 连接节点开启的 Wi-Fi `EH3D-SETUP-xxxxxx`。其密码是节点 USB 控制台上显示的设置代码。
4. 打开 `http://192.168.4.1/`，创建管理员，然后设置网络，并在 **Machine** 中设置 8 到 64 个字符的令牌。

这是 EH3D-NODE-BUNGARD 的步骤（`docs/NODE_FIRMWARE.md`）。其他节点有各自的 `README.md` 和 `docs/`。每个节点仓库还有八种语言的 `docs/USER_MANUAL.md` 和 `docs/WIRING_AND_FLASHING.md`；本节点的接线也见 `docs/WIRING.md`。

## 在真实机器上做第一个作业之前

1. 阅读你使用的每块电路板的 `docs/HARDWARE_CHECKLIST.md`，串口连接部分阅读 EH3D-DRILLPRO 的清单。停止测试失败意味着：不要运行任何作业。
2. 在一切接好的情况下测试机器自身的急停，再在电脑关机时测试一次。
3. 设置机器的行程、速度和主轴限值，先从保守值开始。
4. 主轴不装刀具，小步移动每个轴。用直尺核对方向和距离。
5. 切削之前先在工件上方空运行一次作业。
6. 守在机器旁，停止装置触手可及，直到结束。

## 有意保守的开关

服务器的安全开关和屏幕的门控（屏幕确认、锁定的硬件停止、关闭语音指令）都从严格位置开始。设置文件中的错误或未知值会被拒绝或回退到安全默认值。是否放宽由你决定：先了解它的作用。
