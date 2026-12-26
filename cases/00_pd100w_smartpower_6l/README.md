# Case 0（旗舰 6 层 0-DRC · 0 外框碰撞标杆）：PD100W_SmartPower_6L — 100W USB-C PD 3.1 双向升降压智能数控电源（V2）

> **#嘉立创EDA AI生态热身赛 · AI Agent 赛道 旗舰实测工程（v2.2.0 零碰撞重排版）**
>
> **实测状态（2026-12-26，严格三态）**：Phase 0 预审 **PASS** · 3 页 A4 原理图 **PASS**（官方 SCH DRC 0 错误 / 官方审查 0 P0·0 P1）· 6 层 PCB 官方严格 DRC **PASS（681 → 0 违例，独立保存关闭重开二次回读 `passed: true`）** · 6 层 Gerber/BOM/PnP 三态审计 **PASS** · 原生 `.epcb2` 物理深审 **PASS（0 P0 / 0 实体外框碰撞 / 0 丝印碰撞 / 0 非 45° / 0 阻容穿线 / 0 内电层信号污染）** · 6 层 4 内电爆炸 3D 审板台 **PASS（已上线 GitHub Pages）**。

<p align="center">
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>在线体验 6 层 4 内电爆炸 3D PBR + 95 器件交互 iBOM 审板台 →</b></a>
</p>

---

## 1. 核心架构与硬件规格

| 维度 | 实测工程规格（V2 零碰撞重排版） |
| :--- | :--- |
| **板卡尺寸与工艺** | `70.0 × 50.0 mm`（`R2.5 mm` 圆角），**6 层 ENIG 沉金**（契合嘉立创 6 层 ≤ 100×100 mm 经济特惠档位），四角 M3 镀金安装孔配 8 孔星形 GND 过孔环 |
| **主控与协议** | **STM32G431CBU6**（UFQFPN-48, 0.50 mm pitch, 立创 `C529356`），原生片上 USB-C PD 3.1 `UCPD1` 控制器 + 外部 8 MHz 晶体（`X322516MLB4SI`） |
| **100W 功率级** | **SC8815QDER**（QFN-32, 0.40 mm pitch, `C429908`）驱动 4 颗 **BSC059N04LS6** 40V/5.9mΩ SuperSO8 四管同步升降压桥 + `10 µH / 10 A` 合金电感（`MWSA1004S-100MT`）+ 双 `10 mΩ / 3 W` 2512 检流电阻（`RS1`/`RS2`） |
| **精密计量与辅助供电** | **INA226AIDGSR**（MSOP-10, 0.50 mm pitch, `C49851`）16-bit 高边 I2C 功率计（4 线开尔文差分采样）；**TPS54302**（`C316459`）28V→5.066V 辅助降压（实核 `75kΩ 1%` `C23242`）+ **ME6211C33** 3.3V 低噪 LDO + 磁珠隔离 `3V3_DIG / 3V3_ANA` |
| **高速与静电防护** | 16-pin USB-C 28V/5A 电源口（`TYPE-C-31-M-12`）+ **SMBJ28A** 28V TVS 浪涌吸收 + **USBLC6-2SC6** 直通 ESD 保护（Connector → TVS → MCU 零支路拓扑）+ `XT30PW-M` 功率输出口 + `EC11` 旋转编码器 + I2C OLED 接口 + NTC 温控 |
| **V2 布局与实测规模** | **95 颗元器件**（34 种立创 C 编号在线核验）、**61 条有效网络**、**346 枚引脚**、**347 颗标准化过孔**（`0.30/0.60 mm`）、**1,635 段活跃走线**、**16 块 6 层实心铺铜**、**0 处实体外框碰撞**（最紧间隙 `≥ +0.47 mm`）、**背面 60 颗阻容 100% 统一 `0°` 水平矩阵排列**、**95/95 枚无重叠 0° 丝印**、官方严格 DRC **0 违例** |

---

## 2. 6 层叠层与实测 Gerber 实心铜皮（L1 – L6）

| 铜层 | Gerber 层文件 | 实测 `G36*` 实心多边形数 | 功能与隔离约束 |
| :---: | :--- | :---: | :--- |
| **L1** | `Gerber_TopLayer.GTL` | **20** | 100W 功率大岛铺铜（`VBUS` / `VBUS_PWR` / `SW1` / `SW2` / `VOUT_INT` / `VOUT`）+ 功率器件/人机接口 + `PGND` 实心铺铜 |
| **In1** | `Gerber_InnerLayer1.G1` | **1** | **完整无割裂 `PGND` 功率地平面**（**0 条信号走线**，为 L1 功率环与 In2 高速层提供低感回流面） |
| **In2** | `Gerber_InnerLayer2.G2` | **0**（纯高速走线层） | **双地夹心屏蔽高速与开尔文差分层**：`INA_SP/N` 偏差 **`0.100 mm`**、`SNS1P/N` 偏差 **`0.121 mm`**、`USB_DP/DM` 偏差 **`0.122 mm`** |
| **In3** | `Gerber_InnerLayer3.G3` | **6** | **6 分区实心电源内电层**（`VBUS` / `VBUS_PWR` / `VOUT_INT` / `VOUT` / `5V_AUX` / `3V3_DIG` 独立铜岛，**0 条信号走线**） |
| **In4** | `Gerber_InnerLayer4.G4` | **1** | **完整无割裂 `GND` 数字/模拟参考地平面**（**0 条信号走线**，就近服务底层 MCU 与精密模拟芯片） |
| **L6** | `Gerber_BottomLayer.GBL` | **13** | `STM32G431` / `SC8815` / `INA226` / `TPS54302` / `ME6211` / `USBLC6` 底层高密布局、双排 45° 交错扇出、60 颗阻容统一 0° 水平阵列与 `GND` 实心铺铜 |

---

## 3. 高清 PCB 渲染、1016-DPI 实板 Gerber 局部放大与 2D 物理诊断图

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_Top.png" alt="PD100W 6L V2 顶层功率面实板渲染" /><br/>
      <b>L1 顶层 V2（100W 四管升降压对称功率岛 + 四角 M3 接地星环 + 0 机械干涉）</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/PCB_Bottom.png" alt="PD100W 6L V2 底层高密控制面实板渲染" /><br/>
      <b>L6 底层 V2（60 颗阻容 100% 统一 0° 水平整齐排布 + 95 器件规整丝印）</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_Zoom_Top_Input.png" alt="PD100W 6L V2 1016-DPI 顶层输入保护区放大" /><br/>
      <b>1016-DPI Gerber 顶层放大：ENC1 / C1 / RS1 / D1 / C2 / C3 / Q1 / Q2 间距清晰、无碰撞</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/PCB_Zoom_Bot_Passives.png" alt="PD100W 6L V2 1016-DPI 底层阻容阵列放大" /><br/>
      <b>1016-DPI Gerber 底层实视放大：U1–U5 与阻容整齐对齐，所有底面丝印 100% 左至右可读</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_All.png" alt="PD100W 6L V2 全层透视渲染" /><br/>
      <b>6 层全层透视图（官方严格 DRC 0 错误 / 347 颗过孔 / 16 块实心铺铜）</b>
    </td>
    <td width="50%" align="center">
      <img src="../../docs/images/pd100w_6l_physics_diag.svg" alt="PD100W 6L V2 2D 物理诊断 SVG" /><br/>
      <b>physics_audit.py 自动产出 2D 物理诊断 SVG（0 P0 / 0 外框碰撞 / 0 非 45° / 9 条非阻断 P1）</b>
    </td>
  </tr>
</table>

---

## 4. 真实工程踩坑与 V1 → V2 重构实录（Human-in-the-Loop）

本旗舰 6 层板从 Phase 0 到 V2 零碰撞落盘全过程，真实触发并修复了五项裸 AI 画板极易翻车的隐蔽硬件问题：

1. **立创物料 C 编号幻觉纠偏**：通过 `lceda-pro` 在线器件库反查全部 34 种 C 编号，当场拦截将 `768kΩ`（`C23244`）误作 `75kΩ` 的错误，改用核验通过的 `0603WAF7502T5E`（`C23242`）使 `TPS54302` 精确输出 `5.066V`。
2. **原理图视觉复核 + 线图拓扑检测拦截 4 处跨线短路**：首版 3 页 A4 原理图经 PNG 人工目检与 `.esch2` 导线交叉脚本揪出 4 处粘连短路（`ENC_A↔ENC_B`、`PGND↔SNS1N`、`SC_BT1↔VBUS`、`BOOT0↔NRST`），逐一修复并通过官方 `easyeda-schematic-review` **0 P0 / 0 P1** 与 `check_sch_rules.py` **0 ERROR**。
3. **PCB 焊盘反查拦截 28V TVS 极性反接**：导入 PCB 后实时回读二极管焊盘网络映射，及时拦截 `D1 (SMBJ28A)` 28V TVS 极性旋转反转，自动 180° 翻转并二次读回确认 `D1.2(K)=VBUS / D1.1(A)=PGND`。
4. **6 层 0.40 mm QFN 严格 DRC 收敛与 2 次熔断**：通过双排 45° 交错扇出、标准化 `0.30/0.60 mm` 过孔与精确欧氏 `pad_halo`/`via_halo` 避让，将官方严格 DRC 从 `681` 收敛至 `0`（中途触发 2 次熔断及时回滚劣化方案）。
5. **V1 → V2 机械外框碰撞、背面布局与底层丝印双镜像全面重构（v2.2.0）**：
   - 人工放大复核 V1 发现 `D1`/`RS1` 物理撞入 `ENC1` 编码器外框、背面阻容旋转混杂且部分丝印重叠；随后在 `tools/physics_audit.py` 新增基于 `.epcb2` Layer 48 实体边界的 P0 阻断项 `COURTYARD_OVERLAP`（并入第 11 类负对照）。
   - 重新求解全板 95 器件 V2 零碰撞网格布局：`D1` 移至 `J1` 下方距 `ENC1` `17 mm`，`Q1/Q2 – L1 – Q3/Q4` 居中对称，背面 60 颗阻容统一 `0°` 水平排列并预留 `1.7 mm` 丝印通道（最紧间隙 `≥ +0.47 mm`）。
   - 重新走线并内建 SuperSO8 多边形散热焊盘（`4.65×4.75 mm`）与 `ENC1` 机械槽孔避让，一次通过独立重开官方严格 DRC = 0（P1 提醒由 `16 → 9`，差分偏差进一步收敛至 `0.100 / 0.121 / 0.122 mm`）。
   - 求解 95/95 枚无重叠 0° 丝印，并在 1016-DPI 底层 Gerber 光栅图上及时揪出并修复 JLCEDA Layer-4 自动镜像导致的双镜像反转（改回 `mirror: false`），确保物理翻板后每一枚底面位号左至右清晰可读。

---

## 5. 交付物清单与本地一键复现

- **在线 6 层 4 内电爆炸 3D 审板台**：[`studio/review_pd100w_6l.html`](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)
- **Phase 0 交互式预审页**：[`docs/PD100W_Phase0_Preview.html`](docs/PD100W_Phase0_Preview.html)
- **3 页高清 A4 原理图**：[`SCH_1_PWR_BUCKBOOST.png`](docs/SCH_1_PWR_BUCKBOOST.png) · [`SCH_2_MCU_UCPD.png`](docs/SCH_2_MCU_UCPD.png) · [`SCH_3_SENSE_UI.png`](docs/SCH_3_SENSE_UI.png)
- **官方只读原理图审查报告（0 P0 / 0 P1）**：[`outputs/PD100W_SmartPower_6L_Schematic_Review.html`](outputs/PD100W_SmartPower_6L_Schematic_Review.html)
- **6 层 PCB 高清渲染与 1016-DPI 局部放大图**：[`PCB_All.png`](docs/PCB_All.png) · [`PCB_Top.png`](docs/PCB_Top.png) · [`PCB_Bottom.png`](docs/PCB_Bottom.png) · [`PCB_Zoom_Top_Input.png`](docs/PCB_Zoom_Top_Input.png) · [`PCB_Zoom_Bot_Passives.png`](docs/PCB_Zoom_Bot_Passives.png)
- **原生 6 层工程与制造文件**：
  - 原生工程：[`project/PD100W_SmartPower_6L.eprj3`](project/PD100W_SmartPower_6L.eprj3)（含 [`project/pcb/PCB1.epcb2`](project/pcb/PCB1.epcb2) 与 3 页 `.esch2`）
  - 6 层 Gerber ZIP：[`outputs/PD100W_SmartPower_6L_Gerber.zip`](outputs/PD100W_SmartPower_6L_Gerber.zip)（SHA-256: `C8445392798CE827BA5287272B2D60D2968D58C2F613ABE496D6BCB0852D79BD`）
  - 物料清单 BOM（40 行）：[`outputs/PD100W_SmartPower_6L_BOM.csv`](outputs/PD100W_SmartPower_6L_BOM.csv)
  - 贴片坐标 PnP（95 行）：[`outputs/PD100W_SmartPower_6L_PickAndPlace.csv`](outputs/PD100W_SmartPower_6L_PickAndPlace.csv)

任意电脑一键离线复核全部 6 层 CAM、机械外框碰撞与物理指标：

```bash
python tools/verify_cases.py --case pd100w_6l
python tools/eprj3_audit.py --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --strict
```
