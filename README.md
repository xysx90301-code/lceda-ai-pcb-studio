<div align="center">

# 嘉立创 EDA AI 工程绘板与 3D 物理审板套件（LCEDA AI PCB Studio）

**面向嘉立创 EDA 专业版 CLI（`lceda-pro`）的 AI 防呆绘板规范、原生 `.epcb2` 物理与外框碰撞深审、6 层 100W PD 3.1 0-DRC 实板及任意工程一键 3D PBR 审板台**

<p>
  <b>#嘉立创EDA AI生态热身赛</b> · <b>AI Agent 赛道</b> · <b>v2.2.0</b>
</p>

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![Automated Suite](https://img.shields.io/badge/Automated%20Suite-7%2F7%20PASS-10b981.svg)](#五7-大可运行自动化测试案例含-6-层旗舰板与-11-类故障守卫)
[![Fault Guards](https://img.shields.io/badge/Negative%20Controls-11%2F11%20Caught-0f766e.svg)](cases/04_fault_injection_guard/README.md)
[![6L Flagship](https://img.shields.io/badge/6L%20100W%20PD%203.1-0%20DRC%20%C2%B7%200%20Collision-ff4f00.svg)](cases/00_pd100w_smartpower_6l/README.md)
[![JLCEDA CLI](https://img.shields.io/badge/JLCEDA%20Pro%20CLI-v4.1.128-2563eb.svg)](https://lceda.cn/page/download)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate.svg)](LICENSE)

<p>
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>6 层 100W PD 3.1 3D 爆炸审板台</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/"><b>在线展厅总入口</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/blob/media/BREATH_555_Matrix_Studio_V3.mp4"><b>76.8s 1080p 演示成片</b></a>
  &nbsp;·&nbsp;
  <a href="ACCEPTANCE.md"><b>目标验收表（95%）</b></a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md"><b>v2.2.0 更新日志</b></a>
</p>

<a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/blob/media/BREATH_555_Matrix_Studio_V3.mp4">
  <img src="docs/images/Cover_Studio_V3_16x9.png" alt="嘉立创 EDA AI 工程绘板与 3D 物理审板套件主图（点击观看 76.8s 1080p 演示成片）" width="94%" />
</a>

<p><sub>▲ 点击观看 76.8s 1080p 工业白棚实录演示（原创 125 BPM Python DSP 无版权配乐 · 归档于独立 <a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media"><code>media</code></a> 分支，保持主仓轻量化秒级克隆）</sub></p>

</div>

---

## 一句话定位

**LCEDA AI PCB Studio** 是一套面向嘉立创 EDA 专业版 CLI（`lceda-pro`）与原生 `.eprj3` / `.epcb2` / RS-274X Gerber 文件的**AI 绘板工程规范 + 离线物理审计引擎 + 通用 3D PBR 审板工作台**。  
它解决的核心问题是：用大模型驱动 EDA 自动画板时，**即使官方默认 DRC 报 0 错误，仍可能潜伏立创 C 编号幻觉、器件实体外框碰撞、2/4 层盘中孔、阻容穿线、空心铺铜和内电参考面信号污染**；本套件通过 Phase 0 芯片手册/料号预审、11 类确定性故障负对照与任意 2/4/6 层工程一键 3D 爆炸审板，把 AI 绘板收口到可量化复核的制造级交付。

## 你会拿到什么

| 核心模块 | 开箱即用能力 |
| :--- | :--- |
| **1. 可跨宿主挂载的 AI 绘板 Skill** | `skills/lceda-ai-pcb-studio/` 提供 Phase 0–4 门禁、10 大反例红线、立创 C 编号在线反查与 2 次熔断规则；支持 `npx skills add` / Windows / macOS / Linux 一键接入 Antigravity、Codex、Claude Code、Cursor、Trae |
| **2. 原生 `.epcb2` 物理深审 + 三态制造签核** | `tools/physics_audit.py` 与 `tools/eprj3_audit.py` 零构建直读 `.epcb2`（含删除墓碑重放）与 2/4/6 层 Gerber：自动核验 **实体外框碰撞（`COURTYARD_OVERLAP`）**、IPC-2152 载流、接点向外锐角、2/4L 盘中孔、阻容穿线、内电平面隔离、差分等长与 `G36*` 实心铺铜，严格输出 `PASS / FAIL / UNMEASURED` 三态裁决与 **11/11 负对照测试** |
| **3. 任意 2/4/6 层工程一键 3D PBR + iBOM 审板台** | `tools/build_3d_studio.py` 与 `tools/gerber_to_pbr.py` 输入任意 `.epcb2` + Gerber ZIP，3 秒生成单文件 WebGL 审板 HTML：支持 1016-DPI 真实铜箔/阻焊/丝印贴图、**4 层内电铜皮滑块爆炸**、交互式焊接 iBOM、点击任意物理报错 3D 镜头自动飞抵定位 |

---

## 10 秒在线体验（免安装 / 免配置）

- **旗舰 6 层 100W USB-C PD 3.1 智能数控电源（V2 零碰撞重排版 · 95 器件 · 347 过孔 · 0-DRC）**：  
  打开 [**PD100W SmartPower 6L 3D 爆炸审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html) — 将底部 **「层爆炸」滑块拉到 80%**，直观透视真实 Gerber 渲染的 **L1 功率岛 / In1 完整 PGND / In2 屏蔽高速与开尔文层 / In3 六分区电源内电 / In4 完整 GND / L6 底层高密控制面**；右侧核验 `外框碰撞 / 阻容穿线: 0 / 0`，点击 95 颗交互 iBOM 任意位号或 9 处非阻断 P1 提醒可一键 3D 飞镜定位。
- **2 层 60×35mm 矩阵实板 & 工业白棚 9 幕交互展厅**：  
  打开 [**Matrix V2 通用审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_matrix_v2.html) 或 [**Studio V3 白棚 9 幕展厅**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_studio_v3.html)，逐帧查看 `J1` Type-C 槽孔冲突 `DRC 6 → 0` 自愈、1016-DPI X 光铜箔剥层与四色阻焊 PBR 工艺切换。

<details>
<summary><b>展开 76.8s 1080p 工业白棚演示成片章节时间轴（00:00 – 01:16.8 · 30fps）</b></summary>

| 时段 | 幕次内容 | 核心可核验镜头 |
| :--- | :--- | :--- |
| `00:00 – 00:06` | **实板物理拨动 SW1 开机** | 俯拍 60×35mm 实板通电 → 左滑终端握手 `lceda-pro` CLI |
| `00:06 – 00:14` | **Bento 多 Skill 规格墙** | 展示 Phase 0 门禁、10 大 AI 反例零容忍与板卡参数 |
| `00:14 – 00:22` | **双页规范原理图联审** | 白底双页原理图矢量生长 + 23 枚网络标签 + 官方审查 `0 P0 / 0 P1` |
| `00:22 – 00:34` | **亮白制图桌磁力摆件与并发走线** | 57 器件对齐（19 阻容齐平、4×2 灯阵 4.80mm 等距）与 580 条走线实时布通 |
| `00:34 – 00:42` | **异常自愈：橙色滑窗 DRC 6 → 0** | 真实 `J1` Type-C 槽孔冲突自动避让重铺 + 保存关闭重启回读 |
| `00:42 – 00:50` | **3D X 光铜箔剥层与白棚五层解构** | 1016-DPI 实板阻焊、蚀刻铜箔、FR-4 + 71 金过孔柱、底层 GND 铺铜 |
| `00:50 – 01:00` | **RV1 旋钮实时调频 + 示波器 + 180° 翻背** | TLC555C 三角波频率动态响应 + 4×2 呼吸灯阵实时联动 |
| `01:00 – 01:07` | **四色工艺卡拍快切** | 哑光黑 / 嘉立创绿 / 工业红 / 冰川白阻焊切换 |
| `01:07 – 01:16` | **开源交付墙与白棚终幕** | Gerber / BOM / PnP / 开源复现命令与 `#嘉立创EDA AI生态热身赛` 双标收尾 |

</details>

---

## 一、核心工程视觉实证（真实 6 层 + 2 层 `.eprj3` 与 1016-DPI Gerber 产出）

<table>
  <tr>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Top.png" alt="Case 0 V2 6层 100W PD 3.1 顶层功率面" /><br/>
      <b>Case 0 V2 顶层（6L 70×50mm）：100W 对称四管升降压功率岛 + 四角 M3 接地星环（0 外框碰撞 · 0-DRC）</b>
    </td>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Bottom.png" alt="Case 0 V2 6层 100W PD 3.1 底层高密控制面" /><br/>
      <b>Case 0 V2 底层：STM32G431 + SC8815 + INA226，60 颗阻容统一 0° 水平网格排布（95 器件 / 347 过孔）</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Zoom_Top_Input.png" alt="Case 0 V2 1016-DPI 顶层输入保护区局部核验" /><br/>
      <b>1016-DPI 实板 Gerber 顶层放大：ENC1 / C1 / RS1 / D1 / C2 / C3 / Q1 / Q2 间距清晰、0 实体干涉</b>
    </td>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Zoom_Bot_Passives.png" alt="Case 0 V2 1016-DPI 底层阻容阵列与丝印局部核验" /><br/>
      <b>1016-DPI 实板 Gerber 底层实视放大：U1–U5 与阻容整齐行列对齐，丝印 100% 左至右清晰可读</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/pd100w_6l_physics_diag.svg" alt="Case 0 6层 2D 物理诊断 SVG" /><br/>
      <b>6 层原生 .epcb2 物理深审 SVG：0 P0 / 0 外框碰撞 / 0 非 45° / 0 阻容穿线 / 3 组差分偏差 ≤ 0.13mm</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/v3_hero_white_explode.png" alt="1016-DPI 真实 Gerber 驱动多层爆炸透视" /><br/>
      <b>1016-DPI 真实 Gerber PBR 光栅化：白棚多层铜箔 / 阻焊 / 过孔柱爆炸透视</b>
    </td>
  </tr>
</table>

---

## 二、系统架构与全链路数据流

```mermaid
flowchart LR
    P0["Phase 0 芯片手册 + C编号反查<br/>HTML-First 交互预审签字"] --> S1["AI Agent Skill + lceda-pro CLI<br/>3页A4原理图联审 & 6层 0-DRC 落盘"]
    S1 --> A1["保存 → 关闭 → 独立重开回读<br/>eprj3_audit.py 2/4/6层三态签核"]
    S1 --> P1["physics_audit.py 原生 .epcb2 解析<br/>外框碰撞 / IPC-2152 / 锐角 / 盘中孔 / 穿阻容 / 内电 / 差分"]
    A1 --> F1["11 类确定性故障注入守卫<br/>打破循环论证 · 杜绝假绿灯"]
    P1 --> B3["build_3d_studio.py 通用生成器<br/>任意 2/4/6 层 3 秒产出 3D PBR + iBOM + 飞镜"]
    A1 --> R1["gerber_to_pbr.py 1016-DPI 光栅化<br/>实板贴图 + 纯 DSP 无版权视频渲染"]
```

| 能力维度 | 裸大模型直写 CLI | **LCEDA AI PCB Studio (v2.2)** |
| :--- | :--- | :--- |
| **Phase 0 防幻觉** | 跳过手册直接写 `.eprj3`，错脚与错料号靠肉眼碰运气 | 原厂手册摘录 + **立创 C 编号在线反查 + 交互式单文件 HTML 预审** |
| **高复杂多层落地** | 仅覆盖简单双面板 Demo | **已实测落地 6 层 70×50mm 100W PD 3.1 数控电源**（95 器件 / 347 过孔 / 4 内电层 / 官方严格 DRC 0 错误） |
| **底层 `.epcb2` 物理与结构深审** | 只看官方 DRC = 0，漏检外框干涉、载流、盘中孔、穿阻容与空心铜皮 | **零依赖多区段 `.epcb2` 解析**（含墓碑重放与 Layer 48 实体外框解析）：外框碰撞、IPC-2152、锐角、盘中孔、穿阻容、内电隔离、差分偏差 + 2D 诊断 SVG |
| **反循环论证守卫** | 自洽脚本容易虚报 `PASS` | 严格 **`PASS / FAIL / UNMEASURED`** 三态裁决 + **11 类确定性故障注入（11/11 拦截）** + 保存关闭独立重开回读 |
| **3D 审板与装配交付** | 只有纯文本 JSON 坐标日志 | **一条命令输入任意 2/4/6 层 `.eprj3` + Gerber ZIP → 3 秒产出 3D PBR 爆炸审板台 + 交互 iBOM + 报错飞镜** |

---

## 三、真实工程打磨实录（Human-in-the-Loop）

仓库里的每一条门禁规则和审计逻辑，都源自用 AI 驱动 `lceda-pro` 做真实 2 层与 6 层板卡时的现场踩坑与迭代：

1. **立创 C 编号幻觉与 28V TVS 极性反接拦截**：生成 6 层板 `TPS54302` 28V→5V 辅助电源时，AI 曾把 `75kΩ` 反馈电阻误记为 `C23244`（实为 `768kΩ`），经 `lceda-pro` 在线库反查当场纠正为 `C23242`（实算稳压 `5.066V`）；导入 PCB 后的焊盘级网络回读又拦截了 `D1 (SMBJ28A)` 因原理图旋转导致的阳极/阴极反接，避免 28V 上电直烧电源。
2. **3 页 A4 原理图拓扑纠错**：95 器件 / 346 引脚绘制完成后，结合高清 PNG 目检与 `.esch2` 导线交叉拓扑脚本查出 4 处跨线粘连短路（`ENC_A↔ENC_B`、`PGND↔SNS1N`、`SC_BT1↔VBUS`、`BOOT0↔NRST`），逐一修复并通过官方 `easyeda-schematic-review` **0 P0 / 0 P1**。
3. **V1 → V2 机械外框碰撞与背面丝印双镜像重构（v2.2.0 核心升级）**：
   - 首版 6 层板虽已通过官方严格 DRC（`681 → 0`），但人工放大切片复核暴露三类典型“0-DRC 工程缺陷”：① 顶层 `D1` 与 `RS1` 物理撞入 `ENC1` 编码器本体外框；② 底层阻容方向 `0°/90°` 混杂且多处外框贴边；③ 批量设置底面位号 `mirror: true` 触发了 JLCEDA 底层自动镜像的**双重反转**，导致底层 Gerber 丝印反向。
   - 据此在 `tools/physics_audit.py` 新增基于 `.epcb2` Layer 48 实体路径解析的 **P0 阻断门禁 `COURTYARD_OVERLAP`**（并入第 11 类负对照）；重构全板 V2 布局（`D1` 移至 `J1` 下方距 `ENC1` `17 mm`、底层 60 颗阻容统一 `0°` 水平矩阵排列、95/95 枚无重叠 0° 丝印、修正 `mirror: false`），并在 **1016-DPI 底层实视 Gerber 光栅图**上逐字核验清晰可读，同时保持独立重开官方严格 DRC = 0（P1 警告进一步从 `16 → 9`，差分/开尔文偏差收敛至 `0.100–0.122 mm`）。
4. **CLI 落盘可靠性与 M3 星形孔误报治理**：针对 `lceda-pro v4.1.128` 无头模式的真实特性，固化「保存 → 关闭 → 独立新会话重开 → 回读严格 DRC」信任链、`.epcb2` 墓碑日志重放、`G36*` 实心铺铜核验及 M3 接地 8 孔星形辐射孔豁免规则。

---

## 四、1 分钟快速上手与 Skill 安装

### 1. 克隆并运行全部 7 项自动化验证（零 Node / 零编译依赖）

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install -r requirements.txt

python tools/check_no_secrets.py
python tools/verify_cases.py --case all
```

### 2. 给任意 2/4/6 层 `.eprj3` 板卡一键产出 3D PBR 审板台与 2D 物理诊断

```bash
# 旗舰 6 层板一键生成 4 内电爆炸 3D PBR + 95 器件交互 iBOM 审板台
python tools/build_3d_studio.py --case cases/00_pd100w_smartpower_6l --out tmp/pd100w_6l_review.html

# 输出原生 .epcb2 物理与实体外框碰撞深审 JSON + 2D 诊断 SVG
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --svg tmp/pd100w_diag.svg --strict

# 启动本地展厅导航站
python tools/studio_server.py
```

### 3. 一键安装为 AI Agent Skill（任选一种）

```bash
# 方式 A：npx skills 跨宿主一键安装（Claude Code / Codex / Cursor / Windsurf / Trae）
npx skills add xysx90301-code/lceda-ai-pcb-studio
```

```powershell
# 方式 B：Windows PowerShell 一键安装（免 Node，支持 $env:LCEDA_STUDIO_TARGET="codex"|"claude"|"local"）
irm https://raw.githubusercontent.com/xysx90301-code/lceda-ai-pcb-studio/main/scripts/install.ps1 | iex
```

```bash
# 方式 C：macOS / Linux 一键安装
curl -fsSL https://raw.githubusercontent.com/xysx90301-code/lceda-ai-pcb-studio/main/scripts/install.sh | bash
```

---

## 五、7 大可运行自动化测试案例（含 6 层旗舰板与 11 类故障守卫）

全部 7 项测试在 GitHub Actions（Python 3.11 / 3.12）双矩阵持续回归，单命令均可离线复现：

| 案例编号 | 覆盖维度与工程对象 | 运行命令 | 实测预期结果 |
| :---: | :--- | :--- | :--- |
| **Case 0** | **6 层 70×50mm 100W USB-C PD 3.1 智能数控电源 V2**（`PD100W_SmartPower_6L` · 95 器件 / 347 过孔 / 4 内电层 / 0 外框碰撞 / 官方 DRC `681→0` / 3 页原理图 0 P0·0 P1） | `python tools/verify_cases.py --case pd100w_6l` | `[PASS] Case 0 (pd100w_6l): 70.0x50.0mm 6L .eprj3 + Gerber (G36 GTL=20/GBL=13/G1=1/G3=6/G4=1, vias=347), 95 comps, 0 P0 / 0 courtyard_overlap / 0 non45 / 0 passthrough / 0 In1-In3-In4 signal, diff/Kelvin skew (INA_SP=0.1mm, SNS1P=0.121mm, USB_DP=0.122mm), 6L 4-inner-plane 3D studio verified.` |
| **Case 1** | **2 层 60×35mm 矩阵实板**（`BREATH_555_MATRIX_V2` · 真实 `DRC 6→0` 自愈 + 官方原理图审查 0 P0/0 P1 + 7 层 1016-DPI PBR） | `python tools/verify_cases.py --case matrix_v2` | `[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.` |
| **Case 2** | **2 层 52×45mm 环形实板**（`BREATH_555_V1` · 127 过孔 + Gerber/BOM/PnP + Phase 0 HTML） | `python tools/verify_cases.py --case ring_v1` | `[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.` |
| **Case 3** | **CAM 与三态故障注入守卫（5/5 负对照）**：剥离 `G36*` 空铜皮、缺 `.GKO`、非 45° 线、2L 盘中孔、缺 BOM 强制 `UNMEASURED` | `python tools/verify_cases.py --case fault_guard` | `[PASS] Case 3 (fault_guard): 5/5 CAM & tri-state negative controls verified.` |
| **Case 4** | **1016-DPI RS-274X Gerber → 7 层 PBR 实时光栅化**（任意 `.GKO` 板框自动识别） | `python tools/verify_cases.py --case gerber_pbr` | `[PASS] Case 4 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.` |
| **Case 5** | **原生 `.epcb2` 物理与外框碰撞故障注入（6/6，累计 11/11 负对照）**：IPC-2152 载流超限、内电层信号污染、接点向外锐角、阻容穿线、差分偏差、**实体外框碰撞 `COURTYARD_OVERLAP`** | `python tools/verify_cases.py --case physics_guard` | `[PASS] Case 5 (physics_guard): real .epcb2 IPC-2152 & geometry baselines PASS + 6/6 injected physics/courtyard faults caught + SVG diagnostic verified.` |
| **Case 6** | **通用任意板卡 3D PBR + iBOM HTML 生成器端到端实测** | `python tools/verify_cases.py --case studio_gen` | `[PASS] Case 6 (studio_gen): live universal 3D PBR + iBOM HTML generated (..., 57 3D comps, 71 vias, verdict=PASS).` |

---

## 六、评委核验索引与诚实边界

- **加权目标验收表（实测完成度 `95%`，严格三态）**：[**ACCEPTANCE.md**](ACCEPTANCE.md)（P0 `85% / 85%` 全额达成，P1 `10% / 15%` 已达成含 6 层旗舰板 G7，余下 5% 如实标 `UNMEASURED`）
- **多厂商大模型实测兼容矩阵**：[**docs/multi_model_eval.md**](docs/multi_model_eval.md)（当前覆盖 Google Gemini 与 OpenAI Codex 2 家厂商实测）
- **诚实局限与工程边界声明**：[**docs/limitations.md**](docs/limitations.md)（明确标注实物上电测试与其余大模型厂商的 `UNMEASURED` 状态、Case 0 V2 的 9 处非阻断 P1 提醒及 6 层树脂塞孔豁免规则）
- **演示成片与纯 DSP 重渲**：76.8s 1080p 视频归档于独立 [**`media`**](https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media) 分支；本地无版权重渲运行 `python tools/render_studio_video.py`。

---

## 七、仓库结构与关键制造交付物 SHA-256

```text
lceda-ai-pcb-studio/
├── README.md                              # 项目主文档（含 #嘉立创EDA AI生态热身赛）
├── ACCEPTANCE.md                          # 加权目标验收表（95% 实测达成 · 三态裁决）
├── CHANGELOG.md                           # 版本演进记录（v1.0.0 → v2.2.0）
├── .github/workflows/ci.yml               # Python 3.11 / 3.12 自动回归 + 6L/2L 物理审计 CI
├── scripts/                               # Windows / macOS / Linux 一键安装 Skill 脚本
├── skills/lceda-ai-pcb-studio/            # 可挂载 AI Agent Skill、知识库与 4 阶段提示词模板
├── tools/
│   ├── eprj3_audit.py                     # 2/4/6 层 .eprj3 / Gerber / BOM / PnP 三态制造签核器
│   ├── physics_audit.py                   # 原生 .epcb2 解析 + 外框碰撞/IPC-2152/锐角/穿阻容/内电/差分 + SVG
│   ├── build_3d_studio.py                 # 任意 2/4/6 层板卡 3 秒产出 3D PBR 四内电爆炸 + iBOM + 报错飞镜
│   ├── gerber_to_pbr.py                   # 通用 RS-274X Gerber -> 1016-DPI PBR 贴图光栅化器
│   ├── verify_cases.py                    # 7 项自动化测试案例（含 6L 旗舰板与 11 类故障注入负对照）
│   ├── studio_server.py                   # 零配置本地展厅服务器
│   ├── render_studio_video.py             # 纯 Python DSP 125 BPM 无版权配乐 + Chrome CDP 1080p 渲染器
│   └── check_no_secrets.py                # 仓库隐私/密钥/本机绝对路径扫描（接入 CI）
├── studio/                                # GitHub Pages 线上交互展厅（含 6 层旗舰板 4 内电爆炸审板台）
├── cases/
│   ├── 00_pd100w_smartpower_6l/           # 旗舰 6 层 70×50mm 100W USB-C PD 3.1 智能数控电源 V2（0-DRC · 0 碰撞）
│   ├── 01_breath555_matrix_v2/            # 2 层 60×35mm 矩阵实板（DRC 6→0 自愈 + 1016-DPI PBR）
│   ├── 02_breath555_ring_v1/              # 2 层 52×45mm 环形实板（127 过孔 + Phase 0 HTML）
│   └── 04_fault_injection_guard/          # 11 类确定性 CAM & 物理/外框碰撞负对照守卫
└── docs/                                  # 展示图、6L/2L 2D 物理诊断 SVG、多模型矩阵与局限性声明
```

| 交付物 | 路径 | SHA-256 |
| :--- | :--- | :--- |
| **Case 0 V2 制造 Gerber（6L 70×50mm 100W PD 3.1）** | `cases/00_pd100w_smartpower_6l/outputs/PD100W_SmartPower_6L_Gerber.zip` | `C8445392798CE827BA5287272B2D60D2968D58C2F613ABE496D6BCB0852D79BD` |
| Case 1 制造 Gerber（2L 60×35mm 矩阵板） | `cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Gerber.zip` | `5060617385E105486FD18789588414AB188CADCD1CB3AAB3E33E36C3E31689A9` |
| Case 2 制造 Gerber（2L 52×45mm 环形板） | `cases/02_breath555_ring_v1/outputs/BREATH_555_V1_Gerber.zip` | `D1F5E581AAA42C96BE4B58BA0D6070BC965B1F6B64D3C7BF7C75A19BE19D8848` |

---

<div align="center">

**#嘉立创EDA AI生态热身赛** · MIT License · 欢迎 Star、Fork 与提交真实板卡反馈

</div>
