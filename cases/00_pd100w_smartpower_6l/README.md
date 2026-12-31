# Case 0（旗舰 6 层 V7 · 0 DRC · 0 P0 · 0 P1）：PD100W_SmartPower_6L — 100W USB-C PD 3.1 双向升降压智能数控电源

> **#嘉立创EDA AI生态热身赛 · AI Agent 赛道 旗舰实测工程（v2.4.0 · V7 双模型交叉审计 + 15 类负对照全绿版）**
>
> **实测状态（2026-12-31，严格三态）**：Phase 0 预审 **PASS** · 3 页 A4 原理图 **PASS**（官方 SCH DRC 3/3 页 0 错误 / 官方 `easyeda-schematic-review` **0 P0 · 0 P1** / 322 有效连接引脚与 PCB 0 差异）· 6 层 PCB 官方严格 DRC **PASS（681 → 0 违例，独立保存关闭重开二次回读 `passed: true`）** · 6 层 Gerber/BOM/PnP 三向对账 **PASS（BOM 95 ↔ PnP 95 零差集 / 0 同 C 码规格冲突 / 0 重复换料 C 码）** · 原生 `.epcb2` 物理深审 **PASS（0 P0 / 0 P1 / 0 外框碰撞 / 0 锐角 / 0 非 45° / 0 阻容穿线 / 0 内电层污染 / 0 同组异层 / 0 RT-32 未切开 T 分支 / 60/60 规范网名 / 614 原生泪滴）** · 6 层 4 内电爆炸 3D 审板台 **PASS（已上线 GitHub Pages）**；整路径 5A 温升、6 层盘中孔填孔工艺确认与 20V/25V 选型降额实测诚实标为 **UNMEASURED**。

<p align="center">
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>在线体验 6 层 V7 四内电爆炸 3D PBR + 95 器件交互 iBOM 审板台 →</b></a>
</p>

---

## 1. 核心架构与硬件规格（V7 实测版）

| 维度 | 实测工程规格（V7 零缺陷重排版） |
| :--- | :--- |
| **板卡尺寸与工艺** | `70.0 × 50.0 mm`（`R2.5 mm` 圆角），**6 层 ENIG 沉金**（契合嘉立创 6 层 ≤ 100×100 mm 经济档位），四角 M3 镀金安装孔配 8 孔星形 GND 过孔环 |
| **主控与协议** | **STM32G431CBU6**（UFQFPN-48, 0.50 mm pitch, `C529356`），原生片上 USB-C PD 3.1 `UCPD1` + 贴芯 16 MHz 晶体（`Y1` + `C21/C22`，`OSC_IN+OSC_OUT` 总长 `14.1 mm`，0 过孔，G4 地铜覆盖 100%） |
| **功率级与驱动闭环** | **SC8815QDER**（QFN-32, 0.40 mm pitch, `C429908`）驱动 4 颗 **BSC059N04LS6** 40V/5.9mΩ SuperSO8 四管同步升降压桥 + `10 µH / 10 A` 合金电感 + 双 `10 mΩ / 3 W` 2512 检流电阻（`RS1`/`RS2`）；**V7 已闭环 `SC_VCC` 直供 `VDRV`、`C18/C19` 紧贴 `U2.24/25` 回流至 `PGND`、`R8/R9` 采用 `C21189` `0 Ω` 跳线、`R11/R12` 移至 `U2` 旁缩短 `SC_FB`** |
| **精密计量与辅助供电** | **INA226AIDGSR**（MSOP-10, `C49851`）16-bit 高边 I2C 功率计（4 线开尔文差分采样）；**TPS54302**（`C316459`）28V→5.066V 辅助降压（核验 `75kΩ 1%` `C23242`）+ **ME6211C33** 3.3V LDO + 磁珠隔离 `3V3_DIG / 3V3_ANA` |
| **接口与防护** | 16-pin USB-C 电源口（`TYPE-C-31-M-12`, `C165948`，V7 已去除丝印超标额定值）+ **SMBJ28A** TVS + **USBLC6-2SC6** 直通 ESD + `XT30PW-M` 输出口 + `EC11` 旋转编码器 + OLED I2C + NTC 温控 |
| **V7 实测规模与收敛** | **95 器件 / 61 网络 / 322 有效连接引脚（原理图与 PCB 0 差异）/ 292 颗标准过孔（由 347 降至 292）/ 1,014 段活跃走线（由 1,641 降至 1,014）/ 614 枚原生泪滴 / 16 块 6 层实心铺铜 / 0 P0 / 0 P1 / 0 外框碰撞 / 0 外向锐角 / 0 非 45° / 差分偏差 `0.001–0.004 mm`** |

---

## 2. 6 层叠层与实测 Gerber 实心铜皮（L1 – L6）

| 铜层 | Gerber 层文件 | 实测 `G36*` 多边形区 | 功能与隔离约束 |
| :---: | :--- | :---: | :--- |
| **L1** | `Gerber_TopLayer.GTL` | **158**（含 614 泪滴与功率走廊） | 加宽功率走廊（`VBUS_PWR 1.65mm`、`VOUT_INT 1.60mm + 扩铜`、`VOUT 1.60–1.80mm`、`SW1/SW2 1.05–1.40mm`）+ 功率器件 + `PGND` 实心铺铜 |
| **In1** | `Gerber_InnerLayer1.G1` | **1** | **完整无割裂 `PGND` 功率地平面**（**0 条信号走线**） |
| **In2** | `Gerber_InnerLayer2.G2` | **128**（含内层泪滴） | **双地夹心屏蔽高速与开尔文差分层**：`INA_SP/N` 偏差 **`0.001 mm`**、`SNS1P/N` 偏差 **`0.001 mm`**、`USB_DP/DM` 偏差 **`0.004 mm`** |
| **In3** | `Gerber_InnerLayer3.G3` | **6** | **6 分区实心电源内电层**（`VBUS` / `VBUS_PWR` / `VOUT_INT` / `VOUT` / `5V_AUX` / `3V3_DIG` 独立铜岛，**0 条信号走线**） |
| **In4** | `Gerber_InnerLayer4.G4` | **1** | **完整无割裂 `GND` 参考地平面**（**0 条信号走线**，`Y1` 晶振下方地铜覆盖 100%） |
| **L6** | `Gerber_BottomLayer.GBL` | **354**（含泪滴与局部地铜） | `STM32G431` / `SC8815` / `INA226` / `TPS54302` / `ME6211` / `USBLC6` + 贴芯晶振/去耦/反馈布局 + 阻容整齐阵列 + `GND` 实心铺铜 |

---

## 3. V7 1016-DPI 实板 Gerber 视觉核验与演进对照

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_Top_1016.png" alt="PD100W 6L V7 1016-DPI 顶层实板" /><br/>
      <b>L1 顶层 V7（1016-DPI 真实 Gerber）：功率走廊加宽 + 614 原生泪滴 + 四角 M3 星环</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/PCB_Bot_1016.png" alt="PD100W 6L V7 1016-DPI 底层实视" /><br/>
      <b>L6 底层 V7 实视（1016-DPI 真实 Gerber）：Y1/C18/C19/R11/R12 贴芯布局 + 左至右清晰丝印</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_Zoom_Top_Input.png" alt="PD100W 6L V7 顶层输入保护区放大" /><br/>
      <b>1016-DPI 顶层局部放大：J1 / D1 / C1 / RS1 / ENC1 / Q1 / Q2 / L1 间距清晰、0 碰撞</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/PCB_Zoom_Bot_Passives.png" alt="PD100W 6L V7 底层关键芯片与阻容放大" /><br/>
      <b>1016-DPI 底层局部放大：U1–U5、Y1+C21/C22、C18/C19、R11/R12 与阻容行列 0 压盘 0 反转</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/V6r_Crystal_Decoupling_Compare.png" alt="晶振与去耦位置优化前后对照" /><br/>
      <b>布局对比：Y1 线长 26.5→14.1mm；C18/C19 距 U2 从 21.4/10.0mm 缩至 1.80/2.68mm（0 过孔）</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/V6r_Routing_Compare.png" alt="关键信号走线简化前后对照" /><br/>
      <b>布线对比：ADC_VBUS 缩至 52.1mm、SWDIO 3 孔减至 1 孔、BOOT0 消除绕板边折返</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="../../docs/images/pd100w_6l_v7_3d_explode.png" alt="PD100W 6L V7 线上 3D 4内电爆炸审板台实拍" /><br/>
      <b>线上 6 层 V7 3D 爆炸审板台实拍（81% 剥开 4 内电层 · 292 过孔 · 0 P0 / 0 P1 CLEAN）</b>
    </td>
    <td width="50%" align="center">
      <img src="../../docs/images/pd100w_6l_physics_diag.svg" alt="PD100W 6L V7 2D 物理诊断 SVG" /><br/>
      <b>physics_audit.py 2D 物理诊断 SVG（0 P0 / 0 P1 / 0 锐角 / 0 非 45° / 0 外框碰撞）</b>
    </td>
  </tr>
</table>

---

## 4. V1 → V2 → V6r → V7 全链路迭代实录

1. **Phase 0 & 原理图首版纠偏**：立创在线库反查拦下 `75kΩ` 电阻 `C23244 (768kΩ) → C23242` 料号幻觉；拓扑检查清零 4 处跨线短路；PCB 焊盘回读拦下 `D1 (SMBJ28A)` 28V TVS 极性反接。
2. **V1 → V2 机械外框与丝印重构**：人工目检暴露 `D1/RS1` 撞入 `ENC1` 外框与背面阻容混杂，新增 `COURTYARD_OVERLAP` P0 门禁并重构 95 器件零碰撞网格与 95 枚 0° 丝印，修复 JLCEDA Layer-4 自动镜像导致的双反转。
3. **V2 → V6r → V7 双模型交叉深审收口（Codex + Antigravity）**：
   - 核查南芯 SC8815 手册揪出并修复 **2 项核心电路缺陷**：`SC_VDRV` 原缺直流来源（现由 `SC_VCC` 直供，核算 4 管 450 kHz 平均驱动电流 `8.28 mA`）、`C18.2` 改接 `PGND` 且 `R8/R9` 更换为 `C21189` `0 Ω` 跳线；同步修正 `C4/C5/C7` `25V` 与 `J1` `USB-C` 诚实标注。
   - 晶振 `Y1+C21/C22` 贴紧 `U1`、`C18/C19` 贴紧 `U2`、`R11/R12` 移至 `U2` 旁缩短 `SC_FB` 敏感反馈线；拉直 `SW1/SW2` 开关折线并加粗大电流与栅极走廊；补齐 **614 枚原生泪滴**。
   - 最终经 JLCEDA Pro CLI 执行 **保存 → `--destroy` 销毁会话 → 独立新会话重开 → 官方严格 DRC = 0（8 组全 0）**，原理图 3 页 DRC = 0、官方 `easyeda-schematic-review` **0 P0 / 0 P1**，322 有效连接引脚与 PCB 0 差异，物理深审实现 **`0 P0 / 0 P1`**。

---

## 5. 交付物清单与本地一键复现

- **在线 6 层 V7 4 内电爆炸 3D 审板台**：[`studio/review_pd100w_6l.html`](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)
- **Phase 0 交互式预审页**：[`docs/PD100W_Phase0_Preview.html`](docs/PD100W_Phase0_Preview.html)
- **3 页 V7 高清 A4 原理图**：[`SCH_1_PWR_BUCKBOOST.png`](docs/SCH_1_PWR_BUCKBOOST.png) · [`SCH_2_MCU_UCPD.png`](docs/SCH_2_MCU_UCPD.png) · [`SCH_3_SENSE_UI.png`](docs/SCH_3_SENSE_UI.png)
- **官方只读原理图审查报告（V7 · 0 P0 / 0 P1）**：[`outputs/PD100W_SmartPower_6L_Schematic_Review.html`](outputs/PD100W_SmartPower_6L_Schematic_Review.html)
- **6 层 PCB 高清渲染与 1016-DPI 放大图**：[`PCB_Top_1016.png`](docs/PCB_Top_1016.png) · [`PCB_Bot_1016.png`](docs/PCB_Bot_1016.png) · [`PCB_Zoom_Top_Input.png`](docs/PCB_Zoom_Top_Input.png) · [`PCB_Zoom_Bot_Passives.png`](docs/PCB_Zoom_Bot_Passives.png) · [`PCB_All.png`](docs/PCB_All.png)
- **原生 6 层 V7 工程与制造文件**：
  - 原生工程：[`project/PD100W_SmartPower_6L.eprj3`](project/PD100W_SmartPower_6L.eprj3)（含 [`project/pcb/PCB1.epcb2`](project/pcb/PCB1.epcb2) 与 3 页 `.esch2`）
  - 6 层 Gerber ZIP：[`outputs/PD100W_SmartPower_6L_Gerber.zip`](outputs/PD100W_SmartPower_6L_Gerber.zip)（SHA-256: `86FADF205222EDDFE66FF4ADF05C3DA430C67088D2F43938A2AEA20CADE9D9F5`）
  - 物料清单 BOM（35 行）：[`outputs/PD100W_SmartPower_6L_BOM.csv`](outputs/PD100W_SmartPower_6L_BOM.csv)
  - 贴片坐标 PnP（95 行）：[`outputs/PD100W_SmartPower_6L_PickAndPlace.csv`](outputs/PD100W_SmartPower_6L_PickAndPlace.csv)

任意电脑一键离线复核全部 6 层 CAM、外框碰撞与物理指标：

```bash
python tools/verify_cases.py --case pd100w_6l
python tools/eprj3_audit.py --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --strict
```

> 延伸核查：[`docs/review_v2_2.md`](../../docs/review_v2_2.md) 与 [`docs/limitations.md`](../../docs/limitations.md) 诚实记录了 U1.49 7 处盘中孔工艺确认、飞针安装孔记录、器件电压降额复核与样机上电 `UNMEASURED` 边界。
