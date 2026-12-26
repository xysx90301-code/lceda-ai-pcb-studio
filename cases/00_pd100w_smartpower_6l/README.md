# Case 0（旗舰 6 层 0-DRC 高复杂标杆）：PD100W_SmartPower_6L — 100W USB-C PD 3.1 双向升降压智能数控电源

> **#嘉立创EDA AI生态热身赛 · AI Agent 赛道 旗舰实测工程（0-DRC 全链路 PASS）**
>
> **实测状态（2026-12-26，严格三态）**：Phase 0 预审 **PASS** · 3 页 A4 原理图 **PASS**（官方 SCH DRC 0 错误 / 官方审查 0 P0·0 P1）· 6 层 PCB 官方严格 DRC **PASS（681 → 0 违例，独立保存关闭重开二次回读 `passed: true`）** · 6 层 Gerber/BOM/PnP 三态审计 **PASS** · 原生 `.epcb2` 物理深审 **PASS（0 P0 / 0 非 45° / 0 阻容穿线 / 0 内电层信号污染）** · 6 层 4 内电爆炸 3D 审板台 **PASS（已上线 GitHub Pages）**。

<p align="center">
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>🧊 在线体验 6 层 4 内电爆炸 3D PBR + 95 器件交互 iBOM 审板台 →</b></a>
</p>

---

## 1. 核心架构与硬件规格

| 维度 | 实测工程规格 |
| :--- | :--- |
| **板卡尺寸与工艺** | `70.0 × 50.0 mm`（`R2.5 mm` 圆角），**6 层 ENIG 沉金**（完美契合嘉立创 6 层 ≤ 100×100 mm 经济特惠档位），四角 M3 镀金安装孔配 8 孔星形 GND 过孔环 |
| **主控与协议** | **STM32G431CBU6**（UFQFPN-48, 0.50 mm pitch, 立创 `C529356`），原生片上 USB-C PD 3.1 `UCPD1` 控制器 + 外部 8 MHz 晶体（`X322516MLB4SI`） |
| **100W 功率级** | **SC8815QDER**（QFN-32, 0.40 mm pitch, `C429908`）驱动 4 颗 **BSC059N04LS6** 40V/5.9mΩ SuperSO8 四管同步升降压桥 + `10 µH / 10 A` 合金电感（`MWSA1004S-100MT`）+ 双 `10 mΩ / 3 W` 2512 检流电阻（`RS1`/`RS2`） |
| **精密计量与辅助供电** | **INA226AIDGSR**（MSOP-10, 0.50 mm pitch, `C49851`）16-bit 高边 I2C 功率计（4 线开尔文差分采样）；**TPS54302**（`C316459`）28V→5.066V 辅助降压（实核 `75kΩ 1%` `C23242`）+ **ME6211C33** 3.3V 低噪 LDO + 磁珠隔离 `3V3_DIG / 3V3_ANA` |
| **高速与静电防护** | 16-pin USB-C 28V/5A 电源口（`TYPE-C-31-M-12`）+ **SMBJ28A** 28V TVS 浪涌吸收 + **USBLC6-2SC6** 直通 ESD 保护（Connector → TVS → MCU 零支路拓扑）+ `XT30PW-M` 功率输出口 + `EC11` 旋转编码器 + I2C OLED 接口 + NTC 温控 |
| **实测规模与验证** | **95 颗元器件**（34 种立创 C 编号全实机在线核验）、**61 条有效网络**、**346 枚引脚**、**349 颗过孔**（全部 `0.30/0.60 mm`）、**1,708 段走线**、**16 块 6 层实心铺铜**、官方严格 DRC **0 违例** |

---

## 2. 6 层叠层与实测 Gerber 实心铜皮（L1 – L6）

| 铜层 | Gerber 层文件 | 实测 `G36*` 实心多边形数 | 功能与隔离约束 |
| :---: | :--- | :---: | :--- |
| **L1** | `Gerber_TopLayer.GTL` | **24** | 100W 功率大岛铺铜（`VBUS` / `VBUS_PWR` / `SW1` / `SW2` / `VOUT_INT` / `VOUT`）+ 功率器件/人机接口 + `PGND` 实心铺铜 |
| **In1** | `Gerber_InnerLayer1.G1` | **1** | **完整无割裂 `PGND` 功率地平面**（**0 条信号走线**，为 L1 功率环与 In2 高速层提供低感回流面） |
| **In2** | `Gerber_InnerLayer2.G2` | **0**（纯高速走线层） | **双地夹心屏蔽高速与开尔文差分层**：`INA_SP/N` 偏差 **`0.085 mm`**、`SNS1P/N` 偏差 **`0.154 mm`**、`USB_DP/DM` 偏差 **`0.201 mm`** |
| **In3** | `Gerber_InnerLayer3.G3` | **6** | **6 分区实心电源内电层**（`VBUS` / `VBUS_PWR` / `VOUT_INT` / `VOUT` / `5V_AUX` / `3V3_DIG` 独立铜岛，**0 条信号走线**） |
| **In4** | `Gerber_InnerLayer4.G4` | **1** | **完整无割裂 `GND` 数字/模拟参考地平面**（**0 条信号走线**，就近服务底层 MCU 与精密模拟芯片） |
| **L6** | `Gerber_BottomLayer.GBL` | **17** | `STM32G431` / `SC8815` / `INA226` / `TPS54302` / `ME6211` / `USBLC6` 底层高密布局、双排 45° 交错扇出与 `GND` 实心铺铜 |

---

## 3. 高清 PCB 渲染核验与 2D 物理诊断图

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_Top.png" alt="PD100W 6L 顶层功率面实板渲染" /><br/>
      <b>L1 顶层（100W 四管升降压功率流 + 实心功率岛 + 四角 M3 接地星环）</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/PCB_Bottom.png" alt="PD100W 6L 底层高密控制面实板渲染" /><br/>
      <b>L6 底层（STM32G431 + SC8815 + INA226 双排 45° 交错扇出与 95 器件位号）</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/PCB_All.png" alt="PD100W 6L 全层透视渲染" /><br/>
      <b>6 层全层透视图（官方严格 DRC 0 错误 / 349 颗过孔 / 16 块实心铺铜）</b>
    </td>
    <td width="50%" align="center">
      <img src="../../docs/images/pd100w_6l_physics_diag.svg" alt="PD100W 6L 2D 物理诊断 SVG" /><br/>
      <b>physics_audit.py 自动产出 2D 物理诊断 SVG（0 P0 / 0 非 45° / 0 内电污染）</b>
    </td>
  </tr>
</table>

---

## 4. 真实工程踩坑与门禁拦截记录（Human-in-the-Loop 实证）

本旗舰 6 层板从 Phase 0 到 0-DRC 落盘全过程，真实触发并拦截了四项裸 AI 画板极易翻车的隐蔽硬件 Bug：

1. **立创物料 C 编号幻觉实时纠偏**：在脚本构建期通过 `lceda-pro` 在线器件库检索实时反查全部 34 颗 C 编号，当场拦截并修正猜测错误编号（如误将 `768kΩ` 电阻 `C23244` 当作 `75kΩ`，实时改用核验通过的 `0603WAF7502T5E` `C23242` 使 `TPS54302` 精确输出 `5.066V`）。
2. **原理图视觉复核 + 线图拓扑检测拦截 4 处跨线短路**：首版 3 页 A4 原理图生成后，结合高清 PNG 人工目检与 `.esch2` 导线交叉拓扑脚本，精准揪出 4 处网络粘连短路（`ENC_A↔ENC_B`、`PGND↔SNS1N`、`SC_BT1↔VBUS`、`BOOT0↔NRST`），逐一外科手术式改线修复并补齐 24 枚 `NoConnect` 标志，最终通过官方 `easyeda-schematic-review` **0 P0 / 0 P1** 与 `check_sch_rules.py` **0 ERROR**。
3. **PCB 焊盘实时反查惊险拦截 28V TVS 极性反接（避免上电直烧电源！）**：导入 PCB 后通过 `lceda-pro` 实时读取二极管焊盘网络映射，发现原理图角度存储差异导致 `D1 (SMBJ28A)` 28V TVS 与 `LED1` 阳极/阴极旋转反转——若未做焊盘级极性复核直接打样，28V `VBUS` 上电瞬间就会经 `D1` 正向导通直接烧毁电源！脚本自动 180° 翻转并二次实机读回确认 `D1.2(K)=VBUS / D1.1(A)=PGND`。
4. **6 层高密 0.40 mm QFN 严格 DRC 全程收敛（`681 → 87 → 101 → 4 → 3 → 0`）**：
   - 首轮因非标过孔与 QFN 逃线阻塞触发 **681 条**官方 DRC；升级双排 45° 交错扇出矩阵 + 100% 标准化 `0.30/0.60 mm` 过孔 + PathFinder 靶向拆线重布后降至 **87 条**。
   - 中间一度尝试全局统一外扩焊盘网格导致布通率倒退（0→16 未连接），**立即触发 2 次熔断规则回滚**，改用精确欧氏几何 `pad_halo (0.27 mm)` / `via_halo (0.48 mm)` + 0.10 mm 细网格收尾 + 线宽统一 `≥ 0.140 mm`，最终以 `101 → 4 → 3 → 0` 彻底清零！
   - 执行强制「保存 → 关闭 → 独立新会话重开 → 回读 `PCB_Drc.check(true, false, false)`」实测返回 `passed: true`、`totalCount: 0`（8 大 DRC 分组全 0）。

---

## 5. 交付物清单与本地一键复现

- **在线 6 层 4 内电爆炸 3D 审板台**：[`studio/review_pd100w_6l.html`](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)
- **Phase 0 交互式预审页**：[`docs/PD100W_Phase0_Preview.html`](docs/PD100W_Phase0_Preview.html)
- **3 页高清 A4 原理图**：[`SCH_1_PWR_BUCKBOOST.png`](docs/SCH_1_PWR_BUCKBOOST.png) · [`SCH_2_MCU_UCPD.png`](docs/SCH_2_MCU_UCPD.png) · [`SCH_3_SENSE_UI.png`](docs/SCH_3_SENSE_UI.png)
- **官方只读原理图审查报告（0 P0 / 0 P1）**：[`outputs/PD100W_SmartPower_6L_Schematic_Review.html`](outputs/PD100W_SmartPower_6L_Schematic_Review.html)
- **6 层 PCB 高清渲染核验图**：[`PCB_All.png`](docs/PCB_All.png) · [`PCB_Top.png`](docs/PCB_Top.png) · [`PCB_Bottom.png`](docs/PCB_Bottom.png)
- **原生 6 层工程与制造文件**：
  - 原生工程：[`project/PD100W_SmartPower_6L.eprj3`](project/PD100W_SmartPower_6L.eprj3)（含 [`project/pcb/PCB1.epcb2`](project/pcb/PCB1.epcb2) 与 3 页 `.esch2`）
  - 6 层 Gerber ZIP：[`outputs/PD100W_SmartPower_6L_Gerber.zip`](outputs/PD100W_SmartPower_6L_Gerber.zip)（SHA-256: `8EAF4AD0A1C87AD0C2CAE43431BF5BC225DA39AF8D362C0EA670D107D3273B8E`）
  - 物料清单 BOM（40 行）：[`outputs/PD100W_SmartPower_6L_BOM.csv`](outputs/PD100W_SmartPower_6L_BOM.csv)
  - 贴片坐标 PnP（95 行）：[`outputs/PD100W_SmartPower_6L_PickAndPlace.csv`](outputs/PD100W_SmartPower_6L_PickAndPlace.csv)

任意电脑一键离线复核全部 6 层 CAM 与物理指标：

```bash
python tools/verify_cases.py --case pd100w_6l
python tools/eprj3_audit.py --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --strict
```
