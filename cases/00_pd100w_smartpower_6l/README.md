# Case 0（旗舰 6 层高复杂标杆）：PD100W_SmartPower_6L — 100W USB-C PD 3.1 双向升降压智能数控电源

> **#嘉立创EDA AI生态热身赛 · AI Agent 赛道 旗舰实测工程（进行中）**
>
> **当前状态（2026-12-26，严格三态）**：Phase 0 预审 **PASS** · 3 页 A4 原理图 **PASS**（官方 DRC 0 错误 / 官方审查 0 P0·0 P1）· 6 层 PCB 布局 **PASS**（95 器件 0 重叠）· 6 层 PCB 布线与官方严格 DRC **FAIL → 收敛中**（最近一次实测 87 条，已定位 5 类根因）· Gerber / BOM / PnP / 3D 审板台 **UNMEASURED**（待 DRC 归零后导出）。
>
> 本目录目前已公开：Phase 0 HTML 交互预审页、3 页高清原理图、官方只读原理图审查报告。PCB 制造文件将在官方严格 DRC 实测为 0 并完成「保存 → 关闭 → 独立重开 → 回读」后再补交，绝不提前标 PASS。

---

## 1. 核心架构与硬件规格

| 维度 | 工程规格 |
| :--- | :--- |
| **板卡尺寸与工艺** | `70.0 × 50.0 mm`（`R2.5 mm` 圆角），**6 层 ENIG 沉金**（完美契合嘉立创 6 层 ≤ 100×100 mm 经济特惠档位），四角 M3 镀金安装孔配 8 孔星形 GND 过孔环 |
| **主控与协议** | **STM32G431CBU6**（UFQFPN-48, 0.50 mm pitch, 立创 `C529356`），原生片上 USB-C PD 3.1 `UCPD1` 控制器 + 外部 8 MHz 晶体（`X322516MLB4SI`） |
| **100W 功率级** | **SC8815QDER**（QFN-32, 0.40 mm pitch, `C429908`）驱动 4 颗 **BSC059N04LS6** 40V/5.9mΩ SuperSO8 四管同步升降压桥 + `10 µH / 10 A` 合金电感（`MWSA1004S-100MT`）+ 双 `10 mΩ / 3 W` 2512 检流电阻（`RS1`/`RS2`） |
| **精密计量与辅助供电** | **INA226AIDGSR**（MSOP-10, 0.50 mm pitch, `C49851`）16-bit 高边 I2C 功率计（4 线开尔文差分采样）；**TPS54302**（`C316459`）28V→5.066V 辅助降压（实核 `75kΩ 1%` `C23242`）+ **ME6211C33** 3.3V 低噪 LDO + 磁珠隔离 `3V3_DIG / 3V3_ANA` |
| **高速与静电防护** | 16-pin USB-C 28V/5A 电源口（`TYPE-C-31-M-12`）+ **SMBJ28A** 28V TVS 浪涌吸收 + **USBLC6-2SC6** 直通 ESD 保护（Connector → TVS → MCU 零支路拓扑）+ `XT30PW-M` 功率输出口 + `EC11` 旋转编码器 + I2C OLED 接口 + NTC 温控 |
| **工程规模** | **95 颗元器件**（34 种立创商城 C 编号全部实机在线核验）、**61 条有效网络**、**346 枚引脚**、3 页模块化 A4 原理图 |

---

## 2. 6 层叠层与三地分区设计（L1 – L6）

| 铜层 | 层名 | 功能与约束 |
| :---: | :--- | :--- |
| **L1** | `TopLayer (GTL)` | 100W 功率大岛铺铜（`VBUS` / `VBUS_PWR` / `SW1` / `SW2` / `VOUT_INT` / `VOUT`）+ 大电流功率器件与人机接口 + `PGND` 实心铺铜 |
| **In1** | `InnerLayer1 (G1)` | **完整无割裂 `PGND` 功率地平面**（**0 条信号走线**，为 L1 功率环与 In2 高速信号提供低感回流面） |
| **In2** | `InnerLayer2 (G2)` | **双地屏蔽高速信号与差分/开尔文层**（夹在 In1 `PGND` 与 In3/In4 之间，承载 USB `D+/D-`、`SNS1P/N`、`INA_SP/N` 等长匹配走线与核心控制总线） |
| **In3** | `InnerLayer3 (G3)` | **6 分区实心电源内电层**（`VBUS` / `VBUS_PWR` / `VOUT_INT` / `VOUT` / `5V_AUX` / `3V3_DIG` 独立铜岛，**0 条信号走线**） |
| **In4** | `InnerLayer4 (G4)` | **完整无割裂 `GND` 数字/模拟参考地平面**（**0 条信号走线**，就近服务底层 MCU 与精密采集芯片） |
| **L6** | `BottomLayer (GBL)` | `STM32G431` / `SC8815` / `INA226` / `TPS54302` / `ME6211` / `USBLC6` 底层高密布局、45° 交错双排扇出与 `GND` 实心铺铜 |

---

## 3. 真实工程踩坑与门禁拦截记录（Human-in-the-Loop 实证）

本旗舰 6 层板从 Phase 0 到 0-DRC 落盘全过程，真实触发并拦截了多项裸 AI 画板极易翻车的隐蔽硬件 Bug：

1. **立创物料 C 编号幻觉实时纠偏**：在脚本构建期通过 `lceda-pro` 在线器件库检索实时反查全部 34 颗 C 编号，当场拦截并修正猜测错误编号（如误将 `768kΩ` 电阻 `C23244` 当作 `75kΩ`，实时改用核验通过的 `0603WAF7502T5E` `C23242` 使 `TPS54302` 精确输出 `5.066V`）。
2. **原理图视觉复核 + 线图拓扑检测拦截 4 处跨线短路**：首版 3 页 A4 原理图生成后，结合高清 PNG 人工目检与 `.esch2` 导线交叉拓扑脚本，精准揪出 4 处网络粘连短路（`ENC_A↔ENC_B`、`PGND↔SNS1N`、`SC_BT1↔VBUS`、`BOOT0↔NRST`），逐一外科手术式改线修复并补齐 24 枚 `NoConnect` 标志，最终通过官方 `easyeda-schematic-review` **0 P0 / 0 P1** 与 `check_sch_rules.py` **0 ERROR**。
3. **PCB 焊盘实时反查惊险拦截 TVS 极性反接（避免上电直烧 28V 短路！）**：导入 PCB 后通过 `lceda-pro` 实时读取二极管焊盘网络映射，发现嘉立创原理图角度存储差异导致 `D1 (SMBJ28A)` 28V TVS 与 `LED1` 阳极/阴极旋转反转——若未做焊盘级极性复核直接打样，28V `VBUS` 上电瞬间就会经 `D1` 正向导通直接烧毁电源！脚本已自动 180° 翻转并二次实机读回确认 `D1.2(K)=VBUS / D1.1(A)=PGND`。
4. **6 层高密 QFN-48 / QFN-32 严格 DRC 收敛（进行中：`681 → 87`）**：首轮布线因小于官方默认的过孔（`< 0.30/0.60 mm`）、网格安全间距取整为 0 与高密 0.40 mm 间距 QFN 逃线阻塞产生 **681 条** DRC；重构为「双排 45° 确定性交错扇出矩阵 + 非污染真铜皮网格 + 100% 标准化 `0.30/0.60 mm` 过孔 + PathFinder 靶向拆线重布 + 4.6 mm 通道释放」后，离线布通率达到 **0 未连接**、4 组差分/开尔文对偏差 `≤ 0.22 mm`，官方严格 DRC 降至 **87 条**。剩余 87 条已定位为 5 类根因（扇出过孔落在顶层功率器件焊盘下方 / 网格未计入焊盘外扩间距 / TH 孔上重复打孔 / J1 地脚未连 / U1 散热焊盘地孔缺失），正在逐项修正，**尚未达到 0 违例**。

---

## 4. 交付物清单与本地一键复现

- **Phase 0 交互式预审页**：[`docs/PD100W_Phase0_Preview.html`](docs/PD100W_Phase0_Preview.html)
- **3 页高清 A4 原理图**：[`SCH_1_PWR_BUCKBOOST.png`](docs/SCH_1_PWR_BUCKBOOST.png) · [`SCH_2_MCU_UCPD.png`](docs/SCH_2_MCU_UCPD.png) · [`SCH_3_SENSE_UI.png`](docs/SCH_3_SENSE_UI.png)
- **官方只读原理图审查报告（0 P0 / 0 P1）**：[`outputs/PD100W_SmartPower_6L_Schematic_Review.html`](outputs/PD100W_SmartPower_6L_Schematic_Review.html)
- **6 层 PCB 渲染核验图**：`UNMEASURED`（DRC 归零后导出 Top / Bottom / All-Layers 高清图）
- **完整 6 层生产与原生工程包**：`UNMEASURED`（DRC 归零后补交 `.eprj3`、Gerber ZIP、BOM、PnP）
- **在线 6 层 4 内电爆炸 3D 审板台**：`UNMEASURED`（生成器已支持 6 层内电爆炸，待真实 Gerber 导出后生成）

制造文件补交后，可用以下命令独立复核（当前目录缺少 Gerber/BOM/PnP，审计器会如实返回 `UNMEASURED`）：

```bash
python tools/eprj3_audit.py --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --strict
```
