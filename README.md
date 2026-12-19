# F407 Drive3 · 三路有刷电机主驱一体板

供使用三台带 AB 编码器的 12 V 有刷电机和三只 20 kg 舵机的移动机器人使用。STM32F407VET6 在同一块板上处理运动控制、反馈采集和调试。电机采用 DRV8701E 与外置 MOS 全桥。三只舵机各用一路独立 5 V 降压，减小启动时对主控和编码器供电的影响。

**Rev B 是待打样设计。** 嘉立创 EDA 专业版 4.1.117 已回读七页原理图和四层 PCB。两份网表与设计表逐脚一致，原理图与 PCB 的严格 DRC 均未报告违规。负载能力、温升、EMI、整机可靠性和实际连接器配合尚未实测。仓库不含运动控制固件。

[查看原理图 PDF](docs/原理图.pdf) · [PCB 与装配 PDF](docs/PCB.pdf) · [演示视频 MP4](https://raw.githubusercontent.com/tanlicai/F407-Drive3/main/docs/Drive3-demo.mp4) · [目标验收表](docs/目标验收表.md) · [BOM](docs/BOM.csv) · [引脚表](docs/引脚表.csv) · [制板资料](docs/Drive3-RevB-Gerber.zip)

[![Rev B 三维装配动画](docs/Drive3-preview.gif)](https://raw.githubusercontent.com/tanlicai/F407-Drive3/main/docs/Drive3-demo.mp4)

### 观看设计演示

[下载 1080p 中文配音版 MP4](https://raw.githubusercontent.com/tanlicai/F407-Drive3/main/docs/Drive3-demo.mp4) · [简体中文字幕](docs/Drive3-zh.srt) · [三维装配示意](docs/三维装配示意.png) · [嘉立创导出的顶层布局](docs/顶层布局.png)

| 进度 | 内容 |
|---|---|
| 00:00 | 整板装配、外形尺寸和 XT60 伸出空间 |
| 00:18 | 三组全桥与六针接口逐脚说明 |
| 00:37 | 舵机独立供电、主控、IMU 与 OLED |
| 00:59 | 采样模型、输入变化和故障注入 |
| 01:19 | 网表与 DRC 复核、首板实测计划 |

视频约 99 秒，使用本地合成中文女声、配乐和字幕。画面依据 Rev B 元件位置与布线绘制，器件高度、屏幕内容、换向和电流流向作说明用。电压示例来自理想模型，测试和网表比对取自本工程的实际输出。三维示意不用于外壳开模或装配公差验收。

## 打开工程

下载仓库 ZIP 后完整解压，或执行以下命令。保留子目录结构，用嘉立创 EDA 专业版的本地工程功能打开 [F407-Drive3.eprj3](F407-Drive3/F407-Drive3.eprj3)。单独下载索引文件会丢失图页和 PCB。设计文件采用[官方文件夹工程格式](https://github.com/easyeda/easyeda-eprj3-format)。

```powershell
git clone https://github.com/tanlicai/F407-Drive3.git
Set-Location F407-Drive3
```

板框 94 × 99 mm，四角各有一个 Ø3.2 mm 安装孔，中心距相邻边各 4 mm。设定叠层自上而下为元件及信号、GND、VM、底层信号。铜厚设计值约 35 µm，成品厚度约 1.6 mm。制板前向厂家核对内层铜厚、孔铜和叠层。安装孔中心距为 86 × 91 mm。XT60 插合面从左边伸出约 5.5 mm，按库封装估算未接线外廓约 99.5 × 99 mm。100 mm 限制按板框验收，外壳设计另需考虑制造公差、插合与走线空间。OLED 预留 28 × 27 mm。

## 电源与接线

| 接口 | 从 1 脚开始的顺序 | 用途 |
|---|---|---|
| J1 | 固定、固定、BAT 正、GND 负 | XT60PW-F 卧式母头。按焊盘号和实物极性标记双重确认 |
| J2 | AUX12、GND | JST PH 2.00 mm 两针，开关后引出，F1 标称保持电流 0.75 A。禁止用作电机电源 |
| M1、M2、M3 | OUT1、5V、A、B、GND、OUT2 | HCTL XH-6A 直插 C2908604，实际间距 2.50 mm。六针线束需与座子配套 |
| JS1 至 JS3 | GND、独立 5 V、PWM | 三只舵机分别接入，输出不可并联。信号为 3.3 V |
| J3 | VTref、SWDIO、GND、SWCLK、NRST | SWD。板上自供电，VTref 作参考 |
| J4 | GND、3V3、TX1、RX1 | 3.3 V TTL，外设 TX 接板端 RX |
| J5、J6 | GND、3V3、SCL、SDA | I²C1。J6 用排母安装 0.96 英寸 128×64 I²C OLED 模块，另购，核对供电针序和地址 |
| JP1、JP2 | 3V3、相应 BOOT | 两个都开路从 Flash 启动。只短接 JP1 后复位进入系统存储器。JP2 对应 PB2 |
| SW1、SW2 | 电源控制、复位 | C319012 切换两颗并联 AOD403 的栅极。SW2 拉低 NRST |

**电源预算**按电机每路持续 2 A、短峰 3 A，舵机每路 5 V 短峰 3 A 估算。三路电机同时达到短峰为 9 A。假设舵机降压效率 90%，另需约 45 W ÷ 0.90 ÷ 12 V = 4.17 A。两组负载合计约 13.17 A，尚未算主控、编码器和 J2。此值用于规划供电，不能用作持续载流或保险丝额定值。电池电压下降时，同功率输入电流会增大。

- 仅按 12 V 标称系统设计。电池正极附近需另设与线束、峰值和电池保护匹配的主保险。板载 F1 只保护 J2 支路，主输入无独立防反接。先在限流电源上验证，维护时物理断电。
- 四颗 TPS56637 分别为 5V、SV1、SV2、SV3 供电。3.3 V 逻辑来自 AMS1117-3.3。三路舵机使用 3 A 标称排针，电机 XH 端子额定也是 3 A。短峰已到标称值，堵转、同时启动和线束发热均需实测。20 kg 为舵机扭矩等级，不能据此确定电流。
- 编码器上拉至 5 V，经 74LVC14A 整形到 3.3 V，两相同时反相。电机 1、2、3 分别用 TIM3、TIM4、TIM8。PE14 低电平让三路驱动休眠。先设置方向、PWM 和故障处理，再使能。VM 为开关后的电池电压，关机时不采样。
- ICM-42688-P 用 SPI2，PB1 接 INT1。OLED 与 J5 共用 PB6/PB7。不得让模块的板载上拉把 I²C 拉至 5 V。检查舵机是否识别 3.3 V 控制信号。
- 三个分流器均为 50 mΩ，2 W。按 AVDD 4.8 V、6.2 kΩ 与 10 kΩ 分压、增益 20、偏置 50 mV，斩波点约为 (4.8 × 10 / 16.2 − 0.05) / (20 × 0.05) = 2.91 A。该值接近 3 A 目标，受温度与器件公差影响，不能保证 3 A 不触发斩波。SO 经 10 kΩ 与 12 kΩ 分压送 PC1 至 PC3，先实测零点并选择有效采样时刻。

## 复现与测试

安装 Python 3.11 或更新版本。以下两条命令只用标准库，无需接板或安装 EDA。演示读取实际 PCB 源文件，在内存中改错再恢复，不会修改工程。

```powershell
python demo.py
python -m unittest discover -s tests -v
```

| 用例 | 输入与验证 | 预期 |
|---|---|---|
| test_01_motor | 读取 M1 至 M3 的 PCB 焊盘 | 三组顺序一致，2 脚为 5V，每路四只外置管 |
| test_02_power | 四组反馈、12 V 输入、分流器 | 输出标称 4.992 V，PC0 约 1.818 V，斩波约 2.91 A |
| test_03_interfaces | MCU 和外设管脚 | 三组定时器、SPI2、SWD、串口、I²C 与 OLED 对应正确 |
| test_04_project | 本地工程与设计表 | 173 个器件、626 个器件焊盘、七页原理图、两块已计算内层覆铜 |
| test_05_reject_wrong_vcc | 将副本的 M1 第 2 脚改为 3V3 | 拒绝并报告 pin 2 expected 5V，恢复后通过 |
| test_06_drill | 读取 Gerber 包中的钻孔表 | 铜层齐全，复位键无伪通孔，最小钻径约 0.30 mm |
| test_07_board_size | 同时读 PCB 边框、Gerber 铣边与非金属化孔文件 | 94 × 99 mm，板框闭合，四个孔中心与设计一致 |

测试结束应显示 `Ran 7 tests` 和 `OK`。演示中 10.0、12.0、12.6 V 分别对应理想 ADC 码 1880、2256、2369。异常用例显示 REJECT 后应出现 RESTORED。仅运行供电用例可执行 `python tests/test_drive.py Drive3.test_02_power -v`。

### 用嘉立创客户端复核

启动支持 CLI 的专业版。若安装路径不同，先把环境变量 LCEDA_CLI 设为本机可执行文件的绝对路径。请在干净的仓库副本执行，避免客户端与已打开的同一工程竞争。脚本通过 CLI 打开隐藏会话，分别读取网表、运行严格 DRC，然后关闭本次会话。

```powershell
$env:LCEDA_CLI = "D:/Program Files/lceda-pro/lceda-pro.exe"
python src/check_eda.py
python -m pip install shapely
python src/check_fit.py
```

两次网表检查应分别显示 `Verified 173 components and 614 pins`，两个 DRC 列表都应为空。装配检查使用近似的二维器件外形，验证间距与外来焊盘。它不涵盖插头插拔、实际线束高度、机械应力和散热。

[设计输入](docs/设计输入.md)和 Git 历史记录了负载确认、选型、图纸、钻孔与装配复核。原始工程可直接编辑。src/board.py 定义电路，src/footprints.json 与 src/order.json 存放焊盘参数和料号，src/power.py、src/route.cpp 与 src/route.py 生成走线，src/routes.json 固化该版走线。src/eda.py 是开发用生成脚本，会重写图纸且只生成覆铜边框。重新生成后必须在 EDA 中重建覆铜、保存并重新导出制板包。正常打开、查看或运行测试均不需要重新生成。

## 设计资料

全桥引脚、驱动电流和斩波计算依据 [TI DRV8701 数据手册](https://www.ti.com/lit/ds/symlink/drv8701.pdf)。降压电感、反馈和模式引脚参照 [TI TPS56637 数据手册](https://www.ti.com/lit/ds/symlink/tps56637.pdf)。主控复用功能参照 [ST STM32F407 数据手册](https://www.st.com/resource/en/datasheet/stm32f407ve.pdf)。IMU 电源、保留脚和 SPI 接口参照 [TDK ICM-42688-P 数据手册](https://invensense.tdk.com/wp-content/uploads/2021/06/DS-000347-ICM-42688-P-v1.5.pdf)。实际封装与立创编号见 BOM。

