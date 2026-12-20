# F407 Drive3 · 三路有刷电机主驱一体板

**Rev C 工程验证版**。板框 94 × 99 mm，4 层，STM32F407VET6 主控。一个 DRV8718S-Q1 驱动三组外置全桥，三只舵机与逻辑电源共用一个 5 V 降压器。未接电池实测。电源、驱动接口和控制方式均已变更，无法沿用 Rev B 的 PH/EN 控制方式。

[审查图 PDF](docs/投板审查.pdf) · [投板审查](docs/投板审查.md) · [八页原理图](docs/原理图.pdf) · [PCB 与装配图](docs/PCB.pdf) · [验收表](docs/目标验收表.md) · [BOM](docs/BOM.csv) · [引脚表](docs/引脚表.csv) · [Rev C 验证样板制板资料](docs/Drive3-RevC-Gerber.zip)

![嘉立创 EDA 导出的 Rev C 顶层装配与走线](docs/顶层布局.png)

[上一版本 Rev B 的演示和开发记录](https://github.com/tanlicai/F407-Drive3/tree/7643d0140306808b07624967ca1ac83b002c7550)采用三颗 DRV8701E 和四路独立降压。该演示仅作历史记录。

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
| JS1 至 JS3 | GND、共用 5 V、PWM | 三只舵机共用 5 V，禁止外部反灌。信号为 3.3 V |
| J3 | VTref、SWDIO、GND、SWCLK、NRST | SWD。板上自供电，VTref 作参考 |
| J4 | GND、3V3、TX1、RX1 | 3.3 V TTL，外设 TX 接板端 RX |
| J5、J6 | GND、3V3、SCL、SDA | I²C1。J6 用排母安装 0.96 英寸 128×64 I²C OLED 模块，另购，核对供电针序和地址 |
| JP1、JP2 | 3V3、相应 BOOT | 两个都开路从 Flash 启动。只短接 JP1 后复位进入系统存储器。JP2 对应 PB2 |
| SW1、SW2 | 电源控制、复位 | C319012 切换两颗并联 AOD403 的栅极。SW2 拉低 NRST |

## 供电和硬件保护

- 标称 12 V，按满电不超过 12.6 V 的电池设计。45C 是倍率，仍需实物确认串数、容量、线束、保险与保护方式。无独立防反接功能，电池端另设主保险。不得插入 4S 满电电池。
- F2 位于正极，板载保险初选 20 A。D3 和 D2 分别抑制保险后、开关后母线瞬态。F1 只管 J2。F2 与 TVS 不能代替电池保护、反接保护或持续制动能量吸收。
- U3 为 [TPS51388](https://www.ti.com/lit/ds/symlink/tps51388.pdf)。三只 5 V 舵机每只按短峰 3 A，总计 9 A。5V 还供编码器及逻辑支路，FB1 磁珠和电容滤波后由 AMS1117-3.3 供主控。12 A 是芯片等级，首板必须验证联合负载和温升。
- [DRV8718S-Q1](https://www.ti.com/lit/ds/symlink/drv8718-q1.pdf) 的 8 路半桥中使用 6 路，每两路接 4 只 AOD4184A 形成一个有刷电机全桥。三组 [INA301A1](https://www.ti.com/lit/ds/symlink/ina301.pdf) 外部过流检测锁存，任一路触发都会关断全部电机。硬件保护不是恒流控制器。输出 0.4 V/A 为理想增益，需要实测零点。
- U7 为 ICM-42688-P。三面开槽，开口朝主控。禁止在传感器舌片上施力。J6 下方有低矮元件，装屏前核对净空。LED 亮度与控制信号有关，不能代替电压或电流实测。

## 控制与调试

| 功能 | 信号 | 说明 |
|---|---|---|
| 电机 M1 | PE9，HB8 与 HB7 | OUT1 接 MA1，OUT2 接 MB1，编码器 PA6 / PA7 |
| 电机 M2 | PE11，HB6 与 HB3 | OUT1 接 MA2，OUT2 接 MB2，编码器 PD12 / PD13 |
| 电机 M3 | PE13，HB2 与 HB1 | OUT1 接 MA3，OUT2 接 MB3，编码器 PC6 / PC7 |
| 栅极驱动 SPI3 | PC10 SCK、PC11 MISO、PC12 MOSI、PD2 CS | 通过半桥映射控制方向，HB4 和 HB5 保持高阻 |
| 唤醒与运行许可 | PE14 DRV_RUN、PE8 ARM | 两脚各有下拉。OC_N、ARM、DRV_RUN 共同经过 U13 控制 DRVOFF |
| 电流与告警 | PC1 至 PC3、PD10 OC_N、PD9 OC_RST | 三路独立模拟量，共用低有效告警与清除。PD9 默认上拉锁存 |
| 电源监测 | PC0 电池分压、PD8 PG5 | 仅 VM 通电时采样。VM 约为 PC0 电压的 6.6 倍 |
| 舵机 JS1 至 JS3 | PA0 / PA1 / PA2 | TIM5 输出，3.3 V 逻辑，5 V 动力 |
| IMU 与 OLED | PB12 至 PB15、PB1、PB6 / PB7 | SPI2、INT1 和 I²C1。OLED 为 3.3 V I²C 插件模块 |
| 指示灯 | 12V、5V、3V3、M_EN、OC、M1 至 M3 PWM | M_EN 表示允许驱动，OC 表示过流线拉低，PWM 灯显示指令而非实际转速 |

初始将 PE8、PE14 和所有 PWM 置低。确认 PG5 和 OC_N 状态后，保持 PE8 低、拉高 PE14 唤醒，先用 SPI3 检查故障、配置栅极电流、死区、VDS 和半桥映射，保留 DRVOFF 输入功能。确认桥臂状态后再用 EN_DRV 和 PE8 放行。改变方向前先把相关半桥切到高阻。过流时先撤销许可，确认故障已解除，再将 PD9 拉低至少 100 ns 后恢复高电平，检查 OC_N。不得自动反复重启。仓库不含已验证的运动控制固件。

## 复现与测试

安装 Python 3.11 或更新版本。以下两条命令只用标准库，无需接板或安装 EDA。演示读取实际 PCB 源文件，在内存中改错再恢复，不会修改工程。

```powershell
python demo.py
python -m unittest discover -s tests -v
```

| 用例 | 输入与验证 | 预期 |
|---|---|---|
| test_01_motor | 读取 M1 至 M3 的 PCB 焊盘 | 三组顺序一致，2 脚为 5V，每路四只外置管 |
| test_02_power | 共用 5 V、12 V 输入、三路分流器 | 输出标称 5.00 V，PC0 约 1.818 V，过流锁存点约 3.0 A |
| test_03_interfaces | MCU 和外设管脚 | 三组定时器、SPI2、SWD、串口、I²C 与 OLED 对应正确 |
| test_04_project | 本地工程与设计表 | 163 个器件、581 个器件焊盘、八页原理图、两块已计算内层覆铜 |
| test_05_reject_wrong_vcc | 将副本的 M1 第 2 脚改为 3V3 | 拒绝并报告 pin 2 expected 5V，恢复后通过 |
| test_06_drill | 读取 Gerber 包中的钻孔表 | 铜层齐全，复位键无伪通孔，最小钻径约 0.30 mm |
| test_07_board_size | 同时读 PCB 边框、Gerber 铣边与非金属化孔文件 | 94 × 99 mm，板框闭合，四个孔中心与设计一致 |
| test_08_isolation_and_indicators | 核对 IMU 槽、八个 LED 及标识 | 单侧出线，关键文字齐全 |
| test_09_bus_and_returns | 电源主干和地回流 | 大电流走线、过孔和直连检查通过 |
| test_10_stencil | GTP 钢网图案与表贴焊盘 | U3 的 VIN 和 U9 的 EP 均已独立分窗 |

测试结束应显示 `Ran 10 tests` 和 `OK`。演示中 10.0、12.0、12.6 V 分别对应理想 ADC 码 1880、2256、2369。异常用例显示 REJECT 后应出现 RESTORED。仅运行供电用例可执行 `python tests/test_drive.py Drive3.test_02_power -v`。

### 用嘉立创客户端复核

启动支持 CLI 的专业版。若安装路径不同，先把环境变量 LCEDA_CLI 设为本机可执行文件的绝对路径。请在干净的仓库副本执行，避免客户端与已打开的同一工程竞争。脚本通过 CLI 打开隐藏会话，分别读取网表、运行严格 DRC，然后关闭本次会话。

```powershell
$env:LCEDA_CLI = "D:/Program Files/lceda-pro/lceda-pro.exe"
python src/check_eda.py
python -m pip install shapely
python src/check_fit.py
```

两次网表检查应分别显示 `Verified 163 components and 581 pins`，两个 DRC 列表都应为空。装配检查使用近似的二维器件外形，验证间距与外来焊盘。它不涵盖插头插拔、实际线束高度、机械应力和散热。

[设计输入](docs/设计输入.md)和 Git 历史记录了负载确认、选型、图纸、钻孔与装配复核。原始工程可直接编辑。src/board.py 定义电路，src/footprints.json 与 src/order.json 存放焊盘参数和料号，src/power.py、src/route.cpp 与 src/route.py 生成走线，src/routes.json 固化该版走线。src/eda.py 是开发用生成脚本，会重写图纸且只生成覆铜边框。重新生成后必须在 EDA 中重建覆铜、保存并重新导出制板包。正常打开、查看或运行测试均不需要重新生成。

## 资料与边界

封装源于嘉立创系统库，钢网按板上焊盘单独调整。原生图纸和已校验的制板包是本版评审对象。走线经过局部细网格修正，重新运行通用布线器不能保证产生相同结果，保留 src/routes.json 即可复现固化布线。主控复用功能参照 [ST STM32F407 数据手册](https://www.st.com/resource/en/datasheet/stm32f407ve.pdf)。IMU 参照 [TDK ICM-42688-P 数据手册](https://invensense.tdk.com/wp-content/uploads/2021/06/DS-000347-ICM-42688-P-v1.5.pdf)。
