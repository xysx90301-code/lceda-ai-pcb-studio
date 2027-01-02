<div align="center">

<p><b>简体中文</b> · <a href="README.en.md"><b>English</b></a></p>

# LCEDA AI PCB Studio

**官方 DRC = 0 照样烧板？3 秒给任意嘉立创 2/4/6 层 `.eprj3` 生成 3D 爆炸审板台 + 立创 `Cxxxx` 手焊 iBOM + 19 项防废板硬门禁**

<sub><i>Open-source AI PCB Skill (<code>SKILL.md</code>), 5-Tool Read-Only MCP Server, Reusable GitHub Action, Native <code>.epcb2</code> Physics &amp; Diff Auditor, and Zero-Build 3D PBR + LCSC iBOM Workbench for EasyEDA Pro / JLCEDA Pro.</i></sub>

<p>
  <b>#嘉立创EDA AI生态热身赛</b> · <b>AI Agent 赛道</b> · <b>v2.5.1（6 层 V7 零缺陷 · 19 类负对照 · 只读 MCP · 可复用 PR Action）</b>
</p>

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![Automated Suite](https://img.shields.io/badge/Automated%20Suite-9%2F9%20PASS-10b981.svg)](#五9-大可运行自动化测试案例含-6-层旗舰板19-类负对照与-mcp-stdio)
[![Fault Guards](https://img.shields.io/badge/Negative%20Controls-19%2F19%20Caught-0f766e.svg)](cases/04_fault_injection_guard/README.md)
[![MCP stdio](https://img.shields.io/badge/MCP%20stdio-5%20Read--Only%20Tools-7c3aed.svg)](#4-零依赖只读-mcp-stdio-接入claude-code--codex--cursor--antigravity)
[![6L Flagship V7](https://img.shields.io/badge/6L%20100W%20PD%203.1%20V7-0%20DRC%20%C2%B7%200%20P0%20%C2%B7%200%20P1-ff4f00.svg)](cases/00_pd100w_smartpower_6l/README.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate.svg)](LICENSE)

<p>
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>🌐 10 秒免安装 3D 爆炸试玩</b></a>
  &nbsp;·&nbsp;
  <a href="#四30-秒用在你自己的嘉立创板子上零-node--零编译依赖"><b>⚡ 30 秒用在你的板子上</b></a>
  &nbsp;·&nbsp;
  <a href="docs/JUDGES_GUIDE.md"><b>🏆 评委 3 分钟验收</b></a>
  &nbsp;·&nbsp;
  <a href="https://www.douyin.com/video/7724743690270281014"><b>🎬 72s 抖音完整实拍</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/"><b>展厅总入口</b></a>
  &nbsp;·&nbsp;
  <a href="ACCEPTANCE.md"><b>验收表（95%）</b></a>
</p>

<a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html">
  <img src="docs/images/hero_demo.webp" alt="LCEDA AI PCB Studio 实机演示动图：6 层 100W PD 3.1 3D 爆炸 → 1,014 段走线生长 → 6 分区电源内电 → 官方严格 DRC (0) → 原生 3D" width="94%" />
</a>

<p><sub>▲ <b>自动循环实拍精华（免登录直看 · 点击直接进入线上 6 层 3D 爆炸交互审板台）</b>：6 层 100W 电源 3D 拉爆 → 1,014 段走线液态生长 → 6 分区电源内电 → 官方严格 DRC <code>全部 (0)</code> → 嘉立创原生 3D（完整 72s 1080p 有声成片见 <a href="https://www.douyin.com/video/7724743690270281014">抖音播放</a>，2 层白棚成片归档于 <a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media"><code>media</code></a> 孤儿分支）</sub></p>

</div>

---

## 为什么值得先点一颗 ⭐ Star 收藏？

无论你是**日常用嘉立创 EDA 专业版画板的硬件工程师**，还是正在用 **Claude Code / Codex / Cursor / Antigravity / Trae** 探索 AI 绘板的开发者，这个仓库提供三件可以**直接拿来用在自己板子上**的零构建工具：

| 你日常会用到的场景 | 本套件开箱即用解决什么问题 |
| :--- | :--- |
| **1. 焊接与评审神器：3 秒给任意板卡出 3D 爆炸图 + 立创 C 码 iBOM** | 无需装 Node/Webpack，输入你自己的 2/4/6 层 `.eprj3` + Gerber ZIP，一行 Python 生成单文件交互 HTML：**1016-DPI 真实铜皮/阻焊/丝印 + 4 层内电滑块爆炸 + 四色阻焊切换 + 支持立创 `Cxxxx` 编号速搜的交互焊接 iBOM + JLCPCB 经济工艺预检卡 + 报错 3D 飞镜** |
| **2. 投板前硬核体检 + 语义改版防作弊：专抓「0-DRC 废板」与静默删件** | 零依赖直读原生 `.epcb2` 与 2/4/6 层 Gerber/DRL/BOM/PnP：自动核验 **实体外框碰撞（`COURTYARD_OVERLAP`）、BOM↔PnP↔立创 C 码冲突、JLCPCB 免费打样/钻孔加价与 `G85` 槽孔预检、差分同组同层（`SPLIT_GROUP_LAYER`）、RT-32 未切开 T 分支、2/4L 盘中孔、阻容穿线、接点向外锐角与空心铺铜框**，并提供 `eprj3_diff.py` 语义改版指纹比对、`BASELINE_DRIFT` 防作弊拦截与可审计豁免（**19/19 负对照**） |
| **3. 跨宿主 AI Skill + 纯标准库只读 MCP stdio 服务** | 一条命令挂载 `skills/lceda-ai-pcb-studio/` 或直接用 `python tools/mcp_server.py` 暴露 **5 个只读 MCP 工具** 给 Claude Code / Codex / Cursor / Antigravity / Trae，零额外依赖、绝不修改原工程、绝不调用下单 API |

### 10 秒在线试玩（免安装 / 免配置）

- **旗舰 6 层 100W USB-C PD 3.1 智能数控电源 V7（95 器件 · 292 过孔 · 614 泪滴 · `0 DRC / 0 P0 / 0 P1`）**：  
  打开 [**PD100W SmartPower 6L 3D 爆炸审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html) — 把底部 **「层爆炸」滑块拉到 80%**，直观透视真实 Gerber 渲染的 **L1 功率岛 / In1 完整 PGND / In2 屏蔽高速与开尔文层 / In3 六分区电源内电 / In4 完整 GND / L6 底层控制面**，右侧核验 **几何与交付筛查 PASS（`0 P0 / 0 P1 / 0 外框碰撞 / 0 阻容穿线 / 0 非 45° / 0 同组异层 / 0 RT-32 未切开 T 分支 / 60/60 规范网名 / BOM 95↔PnP 95 零 C 码冲突`）**、95 颗交互焊接 iBOM 与各功率网络铜皮面积。
- **2 层 60×35mm 矩阵实板 & 工业白棚 9 幕交互展厅**：  
  打开 [**Matrix V2 通用审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_matrix_v2.html) 或 [**Studio V3 白棚 9 幕展厅**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_studio_v3.html)，逐帧查看 `J1` Type-C 槽孔冲突 `DRC 6 → 0` 自愈、1016-DPI X 光铜箔剥层与四色阻焊 PBR 工艺切换。

<details>
<summary><b>展开 72.0s 1080p 6 层旗舰实拍演示视频章节时间轴（00:00 – 01:12 · <a href="https://www.douyin.com/video/7724743690270281014">抖音在线观看</a>）</b></summary>

| 时段 | 幕次内容 | 核心可核验镜头 |
| :--- | :--- | :--- |
| `00:00 – 00:04.6` | **悬疑惊叹式高能冷开场** | 6 层 3D 爆炸 86% 拉镜 → 嘉立创原生 3D 快旋 → 官方严格 DRC `全部 (0)` → 1,014 段 6 层铜皮闪切 |
| `00:04.6 – 00:12.6` | **3 页 A4 规范原理图高速连线** | `1_PWR_BUCKBOOST` / `2_MCU_UCPD` / `3_SENSE_UI` 正交矢量绘制 + 官方深审 `0 P0 / 0 P1` |
| `00:12.6 – 00:19.8` | **95 颗双面封装零碰撞磁力落位** | 顶层百瓦主功率走廊（`Q1–Q4 / L1 / RS1–RS2`）与底层贴芯晶振/阻容矩阵双面落位 + 实时飞线 |
| `00:19.8 – 00:32.6` | **6 层 1,014 段走线 + 16 块实心铺铜** | 292 过孔液态生长 + USB 差分/开尔文等长偏差 `≤ 0.004 mm` + 614 处原生泪滴成型 |
| `00:32.6 – 00:42.2` | **6 层独立叠层逐层透视 + 核心特写** | Top / In1(PGND) / In2(高速信号) / In3(6 分区电源) / In4(GND) / Bot 逐层巡检 + `STM32G431/SC8815` 特写 |
| `00:42.2 – 00:52.0` | **官方严格 DRC 全部 (0) + 原生 3D 环绕** | 嘉立创官方 `pcb_Drc.check(true, true)` 实测 `全部 (0)` → 原生 3D 实板零干涉环绕 |
| `00:52.0 – 01:07.2` | **套件内置 3D 物理审板台 6 层拉爆** | 0%→86% 一键拉爆 6 层真实 Gerber 与 4 层内电 + 四色阻焊切换 + `0 P0 / 0 P1` 审计与交互 iBOM 飞镜 |
| `01:07.2 – 01:12.0` | **开源交付收尾** | 嘉立创原生 3D 英雄视角 + `#嘉立创EDA AI生态热身赛` 开源仓库与一键复现卡片 |

</details>

---

## 一、双模型交叉实战（Gemini + Codex）：一块 6 层 100W PD 3.1 实板抓出的 7 类「0-DRC 隐蔽雷区」

这套工具不是纸上谈兵。我们在同一块 **6 层 70×50mm 100W USB-C PD 3.1 智能数控电源（STM32G431 原生 UCPD + SC8815 + INA226，95 器件）** 上引入 **Google Gemini（Antigravity）+ OpenAI Codex 双模型交叉审计与人工复核**，真实拦下并修复了 7 类官方默认 DRC 根本查不出的硬件翻车点，历经 `V1 → V2 → V6r → V7` 收口至全零缺陷：

| 迭代阶段 | 拦下的隐蔽工程雷区（官方 DRC = 0 漏检） | 实测修复动作与可核验结果 |
| :---: | :--- | :--- |
| **Phase 0** | **立创 C 编号幻觉**：AI 把 `75kΩ` 反馈电阻误写为 `C23244`（实际阻值 `768kΩ`，偏差 10 倍） | 经 `lceda-pro` 在线库实机反查替换为 `C23242`（`0603WAF7502T5E`），`TPS54302` 精确稳压 `5.066V` |
| **原理图** | **3 页 A4 原理图 4 处跨线粘连短路**：`ENC_A↔ENC_B`、`PGND↔SNS1N`、`SC_BT1↔VBUS`、`BOOT0↔NRST` | 结合高清图目检与 `.esch2` 线图拓扑脚本逐一清零，官方 `easyeda-schematic-review` **0 P0 / 0 P1** |
| **PCB V1** | **28V TVS 二极管极性反接**：`D1 (SMBJ28A)` 因原理图旋转角度反接，28V 上电将直接短路烧板 | PCB 焊盘级网络回读当场拦截翻转，二次确认 `D1.2(K)=VBUS / D1.1(A)=PGND` |
| **V1 → V2** | **同层机械外框碰撞**：官方 DRC = 0 下 `D1 / RS1` 物理撞入 `ENC1` 编码器本体，背面阻容方向混杂 | 新增 `.epcb2` Layer 48 实体外框碰撞 P0 门禁 **`COURTYARD_OVERLAP`**（第 11 类负对照），重排全板 95 器件零碰撞网格 |
| **V2** | **Layer 4 底层丝印双镜像反转**：批量设 `mirror: true` 触发 JLCEDA 底层自动镜像双重反转，Gerber 底面文字倒印 | 1016-DPI 底面实视光栅图目检当场拦截，改回 `mirror: false`，全板 95 枚位号左至右清晰可读 |
| **V6r → V7**<br/>*(Codex 交叉审计)* | **SC8815 驱动电源 `VDRV` 悬空 & `C18` 回流 / `R8·R9` 阻值错误**：核查南芯手册发现 `SC_VDRV` 无直流来源、`C18.2` 误接 `AGND`、`R8/R9` 误用 `2.2 Ω` | 核算四管 450 kHz 栅极平均驱动电流 `8.28 mA` 后在原理图与 PCB 同步闭环：**`SC_VCC` 直供 `VDRV`、`C18.2/U2.12/13/R12.2` 归入 `PGND`、`R8/R9` 换 `C21189 0 Ω`、按实核属性修正 `22uF/25V` 与 `J1` 标识**，322/322 有效连接引脚 0 差异 |
| **V6r → V7** | **晶振/反馈敏感回路过长、小锯齿折线与 0 泪滴**：原晶振线长 `26.5 mm`、`SC_FB` 跨开关铜区、`347` 过孔、`9` 处外向锐角 | 晶振 `Y1` 与 `C18/C19` 紧贴 `U1/U2`（晶振线长减半至 `14.1 mm`）、`R11/R12` 移至 `U2` 旁缩短 `SC_FB`、大电流与栅极线加粗、补齐 **614 枚原生泪滴**；最终独立重开 **官方严格 DRC = 0 · 物理深审 `0 P0 / 0 P1` · 过孔 `292` · 走线 `1014` · 3 组差分偏差 `0.001–0.004 mm`** |

---

## 二、视觉实证画廊（全部由真实 V7 6 层 + 2 层 `.eprj3` 与 1016-DPI Gerber 自动产出）

<table>
  <tr>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Top_1016.png" alt="Case 0 V7 1016-DPI 顶层实板渲染" /><br/>
      <b>Case 0 V7 顶层（1016-DPI Gerber）：大电流功率走廊加宽 + 614 枚原生泪滴 + 四角 M3 星环（0 DRC · 0 碰撞）</b>
    </td>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Bot_1016.png" alt="Case 0 V7 1016-DPI 底层实视渲染" /><br/>
      <b>Case 0 V7 底层实视（1016-DPI Gerber）：Y1/C18/C19/R11/R12 贴芯布局 + 阻容整齐阵列 + 左至右可读丝印</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Zoom_Top_Input.png" alt="Case 0 V7 顶层输入保护区局部放大" /><br/>
      <b>1016-DPI 顶层局部放大：J1 / D1 / C1 / RS1 / ENC1 / Q1 / Q2 / L1 零干涉、实心铜廊与焊盘泪滴清晰可见</b>
    </td>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Zoom_Bot_Passives.png" alt="Case 0 V7 底层关键芯片与阻容局部放大" /><br/>
      <b>1016-DPI 底层局部放大：U1–U5、Y1+C21/C22、C18/C19、R11/R12 与整齐阻容行列，丝印 0 压盘 0 反转</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/V6r_Crystal_Decoupling_Compare.png" alt="晶振与去耦电容位置优化前后对照" /><br/>
      <b>工程演进对照：晶振 Y1 线长 26.5→14.1mm、去耦 C18/C19 贴近 U2（21.4/10.0 → 1.80/2.68mm，0 过孔）</b>
    </td>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/V6r_Routing_Compare.png" alt="三处关键信号走线简化与减孔前后对照" /><br/>
      <b>走线治理对照：ADC_VBUS 缩至 52.1mm 避开电源铜区、SWDIO 3 孔减至 1 孔、BOOT0 消除绕板边折返</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/pd100w_6l_physics_diag.svg" alt="Case 0 V7 6层 2D 物理诊断 SVG" /><br/>
      <b>6 层原生 .epcb2 物理深审 SVG：0 P0 / 0 P1 / 0 外框碰撞 / 0 锐角 / 0 非 45° / 差分偏差 ≤ 0.004mm</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/pd100w_6l_v7_3d_explode.png" alt="Case 0 V7 线上 6 层 81% 层爆炸 3D 审板台实拍" /><br/>
      <b>线上 6 层 V7 3D 爆炸审板台实拍（81% 剥开 4 层内电铜皮 · 95 器件 / 292 过孔 · 0 P0 / 0 P1 CLEAN）</b>
    </td>
  </tr>
</table>

---

## 三、系统架构与全链路数据流

```mermaid
flowchart LR
    P0["Phase 0 芯片手册 + C编号反查<br/>HTML-First 交互预审签字"] --> S1["AI Agent Skill + lceda-pro CLI<br/>3页A4原理图联审 & 6层 V7 0-DRC 落盘"]
    S1 --> A1["保存 → 关闭 → 独立重开回读<br/>eprj3_audit.py 2/4/6层三态签核"]
    S1 --> P1["physics_audit.py 原生 .epcb2 解析<br/>外框碰撞 / 线段与铜皮载流 / 锐角 / 盘中孔 / 穿阻容 / 内电 / 差分"]
    A1 --> F1["19 类确定性故障与防作弊守卫<br/>eprj3_diff BASELINE_DRIFT + 可审计豁免"]
    P1 --> B3["build_3d_studio.py 通用生成器<br/>任意 2/4/6 层 3 秒产出 3D PBR + C码 iBOM + 飞镜"]
    A1 --> M1["mcp_server.py 纯标准库只读 MCP<br/>5 工具直连 Claude/Codex/Cursor/Antigravity"]
    A1 --> R1["gerber_to_pbr.py 1016-DPI 光栅化<br/>实板贴图 + 纯 DSP 无版权视频渲染"]
```

---

## 四、30 秒用在你自己的嘉立创板子上（零 Node / 零编译依赖）

### 0. 最懒上手：复制一句话发给你的 AI（Claude Code / Codex / Cursor / Antigravity）

```text
请帮我安装 GitHub 仓库 xysx90301-code/lceda-ai-pcb-studio 里的 lceda-ai-pcb-studio Skill，运行 python tools/verify_cases.py --case all 确认 9/9 通过，然后用它只读体检我当前打开或指定的嘉立创 .eprj3 / Gerber 工程并生成 3D 审板台。
```

### 1. 克隆仓库并跑通全部 9 项自动化回归（19/19 负对照）

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install .   # 同时注册统一命令行 `lceda-studio`（或免安装直接 `pip install -r requirements.txt`）

lceda-studio check-secrets
lceda-studio verify --case all
```

### 2. 给任意 2/4/6 层 `.eprj3` 工程一键产出 3D 审板台与物理诊断

```bash
# 方式 A：对内置 6 层 V7 旗舰板一键生成 4 内电爆炸 3D PBR + 95 器件交互 iBOM 审板台
python tools/build_3d_studio.py --case cases/00_pd100w_smartpower_6l --out tmp/pd100w_6l_review.html

# 方式 B：直接用在你自己的嘉立创专业版工程与 Gerber ZIP 上！
python tools/build_3d_studio.py --epcb2 /path/to/PCB1.epcb2 --gerber /path/to/Gerber.zip --bom /path/to/BOM.csv --out tmp/my_board_3d.html
python tools/physics_audit.py --epcb2 /path/to/PCB1.epcb2 --svg tmp/my_board_diag.svg --strict
python tools/eprj3_diff.py --base revA/PCB1.epcb2 --head revB/PCB1.epcb2 --fail-on-drift --fail-on-regression --md tmp/diff.md

# 启动本地展厅导航站
python tools/studio_server.py
```

### 3. 一键挂载为 AI Agent Skill（任选一种）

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

### 4. 零依赖只读 MCP stdio 接入（Claude Code / Codex / Cursor / Antigravity）

在任意支持 MCP stdio 的 AI 客户端配置中加入以下片段，即可直接调用 `audit_board_case`、`audit_epcb2_physics`、`check_jlcpcb_dfm_cost`、`diff_epcb2_revisions`、`generate_3d_review_studio` 5 个只读工具：

```json
{
  "mcpServers": {
    "lceda-ai-pcb-studio": {
      "command": "python",
      "args": ["tools/mcp_server.py"],
      "cwd": "/path/to/lceda-ai-pcb-studio"
    }
  }
}
```

### 5. 6 行 YAML 接入 GitHub Actions PR 自动审板（`action.yml`）

```yaml
- uses: xysx90301-code/lceda-ai-pcb-studio@main
  with:
    case-dir: cases/my_board
    expect-layers: "4"
    strict: "true"
```

---

## 五、9 大可运行自动化测试案例（含 6 层旗舰板、19 类负对照与 MCP stdio）

全部 9 项测试在 GitHub Actions（Python 3.11 / 3.12）双矩阵持续回归，单命令均可离线复现：

| 案例编号 | 覆盖维度与工程对象 | 运行命令 | 实测预期结果 |
| :---: | :--- | :--- | :--- |
| **Case 0** | **6 层 70×50mm 100W USB-C PD 3.1 智能数控电源 V7**（`PD100W_SmartPower_6L` · 95 器件 / 292 过孔 / 614 泪滴 / 4 内电层 / 官方严格 DRC `681→0` / 3 页原理图 0 P0·0 P1 / `BOM 95↔PnP 95 0 C 码冲突` / JLCPCB 经济工艺本地项合规） | `python tools/verify_cases.py --case pd100w_6l` | `[PASS] Case 0 (pd100w_6l): ... 95 comps (BOM=95/PnP=95, 0 C-code conflicts), 0 P0 / 0 P1 / 0 courtyard / 0 split-layer / 0 unsplit-T / 0 net-naming / 0 acute, diff/Kelvin skew (INA_SP=0.001mm, SNS1P=0.001mm, USB_DP=0.004mm), 6L 4-inner-plane 3D studio verified.` |
| **Case 1** | **2 层 60×35mm 矩阵实板**（`BREATH_555_MATRIX_V2` · 真实 `DRC 6→0` 自愈 + 官方原理图审查 0 P0/0 P1 + 7 层 1016-DPI PBR） | `python tools/verify_cases.py --case matrix_v2` | `[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.` |
| **Case 2** | **2 层 52×45mm 环形实板**（`BREATH_555_V1` · 127 过孔 + Gerber/BOM/PnP + Phase 0 HTML） | `python tools/verify_cases.py --case ring_v1` | `[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.` |
| **Case 3** | **CAM、BOM/PnP、JLCPCB DFM 与三态故障守卫（8/8 负对照）**：空 `G36*`、缺 `.GKO`、非 45°、2L 盘中孔、缺 BOM 强制 `UNMEASURED`、BOM↔PnP 错配、同 C 码冲突、**2L `<0.30mm` 过孔加价 & `>100mm` 超板框** | `python tools/verify_cases.py --case fault_guard` | `[PASS] Case 3 (fault_guard): 8/8 CAM, BOM/PnP, JLCPCB DFM & tri-state negative controls verified.` |
| **Case 4** | **1016-DPI RS-274X Gerber → 7 层 PBR 实时光栅化**（任意 `.GKO` 板框自动识别 + 多轮廓内孔填充） | `python tools/verify_cases.py --case gerber_pbr` | `[PASS] Case 4 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.` |
| **Case 5** | **原生 `.epcb2` 物理、外框、同层与 RT-32 故障注入（8/8 负对照）**：载流超限、内电层污染、向外锐角、阻容穿线、差分偏差、实体外框碰撞 `COURTYARD_OVERLAP`、差分异层 `SPLIT_GROUP_LAYER`、RT-32 未切开 T 分支 `UNSPLIT_T_JUNCTION` | `python tools/verify_cases.py --case physics_guard` | `[PASS] Case 5 (physics_guard): real .epcb2 IPC-2152 & geometry baselines PASS + 8/8 injected physics faults caught + SVG verified.` |
| **Case 6** | **通用任意板卡 3D PBR + 立创 C 码 iBOM + DFM 预检生成器实测**（含多轮廓空洞光栅与 XSS 转义） | `python tools/verify_cases.py --case studio_gen` | `[PASS] Case 6 (studio_gen): live universal 3D PBR + LCSC iBOM + DFM HTML generated (161.3 KB, 57 3D comps, 52 LCSC C-codes, 71 vias, verdict=PASS).` |
| **Case 7** | **语义 `.epcb2` 改版 Diff、防作弊与可审计豁免守卫（3/3，累计 19/19 负对照）**：结构 SHA-256 指纹 + `BASELINE_DRIFT` 删件/删网阻断 + 过期豁免拒签 vs 有效豁免放行 + 新 P0 回归阻断 | `python tools/verify_cases.py --case diff_guard` | `[PASS] Case 7 (diff_guard): semantic .epcb2 fingerprint + 3/3 revision guards verified.` |
| **Case 8** | **纯标准库只读 MCP stdio 服务子进程端到端实测**：拉起 `tools/mcp_server.py` 实跑 `initialize` → `tools/list`（5 工具）→ `tools/call` 6L 审计 / 2L DFM / 改版自检 | `python tools/verify_cases.py --case mcp_stdio` | `[PASS] Case 8 (mcp_stdio): live JSON-RPC 2.0 MCP stdio server verified (5 read-only tools; live 6L audit, 2L JLCPCB DFM & self-diff PASS).` |

---

## 六、评委核验索引与诚实边界

- **评委 3 分钟快速复核指南**：[**docs/JUDGES_GUIDE.md**](docs/JUDGES_GUIDE.md)（按分钟拆分：线上 3D 爆炸与 C 码 iBOM 体验 → 1 条命令复跑 9/9 测试与 19/19 负对照 → 验证 MCP stdio 与语义 Diff）
- **加权目标验收表（实测完成度 `95%`，严格三态）**：[**ACCEPTANCE.md**](ACCEPTANCE.md)（P0 `85% / 85%` 全额达成，P1 `10% / 15%` 已达成含 6 层旗舰板 V7，余下 5% 如实标 `UNMEASURED`）
- **双模型交叉复核与独立体检记录**：[**docs/review_v2_2.md**](docs/review_v2_2.md) · [**docs/multi_model_eval.md**](docs/multi_model_eval.md)（完整记录 Google Gemini + OpenAI Codex 双模型实测、独立第三方 Skill 交叉检查与待实测项）
- **诚实局限与工程边界声明**：[**docs/limitations.md**](docs/limitations.md)（明确标注实物上电温升、5 A 整路径实测、6 层 U1.49 7 处盘中孔树脂塞孔确认、J1 20V / C4·C5·C7 25V 降额选型与晶振负载电容实测的 `UNMEASURED` 边界，绝不虚标）
- **旗舰实拍演示视频与纯 DSP 重渲**：72s 1080p 6 层旗舰实拍演示视频已公开发布于 [**抖音在线播放**](https://www.douyin.com/video/7724743690270281014)；另附 76.8s 2 层白棚成片归档于独立 [**`media`**](https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media) 分支，本地无版权重渲运行 `python tools/render_studio_video.py`。

<details>
<summary><b>English Summary — Quick Overview for International Hardware &amp; AI Developers</b></summary>

**LCEDA AI PCB Studio** is an open-source, zero-build engineering toolkit and cross-host AI Agent Skill for **EasyEDA Pro / JLCEDA Pro (`lceda-pro` CLI)**.
- **3-Second 3D PBR + Interactive iBOM for Any `.epcb2` + Gerber ZIP**: Run `python tools/build_3d_studio.py --epcb2 PCB1.epcb2 --gerber Gerber.zip --out review.html` to generate a single-file WebGL 3D exploded workbench with 1016-DPI real copper/mask/silkscreen textures, inner-layer explosion, interactive soldering iBOM, and click-to-fly audit beacons.
- **Native `.epcb2` Physics, Courtyard, BOM/PnP, JLCPCB DFM &amp; Semantic Revision Diff (`tools/physics_audit.py` + `tools/eprj3_audit.py` + `tools/eprj3_diff.py`)**: Catches hidden "0-DRC dead board" defects &amp; AI silent component/net deletions (`BASELINE_DRIFT` + auditable waivers) validated by **19/19 deterministic negative-control tests** plus a zero-dependency **5-tool read-only MCP stdio server (`tools/mcp_server.py`)**. See full English docs in [**README.en.md**](README.en.md).
- **Flagship 6-Layer 100W USB-C PD 3.1 Reference Board (`Case 0 V7`)**: `70 × 50 mm`, 95 components, 292 vias, 614 native teardrops, 4 inner planes, independent reopen official strict DRC = `0`, `0 P0 / 0 P1` physics findings, and `0.001–0.004 mm` differential/Kelvin length matching.

</details>

---

## 七、仓库结构与关键制造交付物 SHA-256

```text
lceda-ai-pcb-studio/
├── README.md                              # 项目主文档（含 #嘉立创EDA AI生态热身赛）
├── ACCEPTANCE.md                          # 加权目标验收表（95% 实测达成 · 三态裁决）
├── CHANGELOG.md                           # 版本演进记录（v1.0.0 → v2.5.0）
├── .github/workflows/ci.yml               # Python 3.11 / 3.12 自动回归 + 6L/2L 物理/Diff/MCP CI（Actions v6）
├── scripts/                               # Windows / macOS / Linux 一键安装 Skill 脚本
├── skills/lceda-ai-pcb-studio/            # 可挂载 AI Agent Skill、知识库与 4 阶段提示词模板
├── tools/
│   ├── eprj3_audit.py                     # 2/4/6 层 .eprj3 / Gerber / BOM / PnP / JLCPCB 经济工艺三态签核器
│   ├── eprj3_diff.py                      # 语义 .epcb2 改版 Diff、结构 SHA-256 指纹、BASELINE_DRIFT 防作弊与可审计豁免
│   ├── mcp_server.py                      # 纯标准库只读 MCP stdio 服务器（5 工具直连主流 AI 客户端）
│   ├── physics_audit.py                   # 原生 .epcb2 解析 + 外框碰撞/铜皮与线段载流/锐角/穿阻容/内电/差分 + SVG
│   ├── build_3d_studio.py                 # 任意 2/4/6 层板卡 3 秒产出 3D PBR 四内电爆炸 + 立创 C 码 iBOM + DFM 预检
│   ├── gerber_to_pbr.py                   # 通用 RS-274X Gerber -> 1016-DPI PBR 贴图光栅化器（支持多轮廓内孔）
│   ├── verify_cases.py                    # 9 项自动化测试案例（含 6L V7 旗舰板、19 类负对照与 MCP stdio 实测）
│   ├── studio_server.py                   # 零配置本地展厅服务器
│   ├── render_studio_video.py             # 纯 Python DSP 125 BPM 无版权配乐 + Chrome CDP 1080p 渲染器
│   └── check_no_secrets.py                # 仓库隐私/密钥/本机绝对路径扫描（接入 CI）
├── studio/                                # GitHub Pages 线上交互展厅（含 6 层 V7 4 内电爆炸 + C 码 iBOM）
├── cases/
│   ├── 00_pd100w_smartpower_6l/           # 旗舰 6 层 70×50mm 100W USB-C PD 3.1 智能数控电源 V7（0 DRC · 0 P0 · 0 P1）
│   ├── 01_breath555_matrix_v2/            # 2 层 60×35mm 矩阵实板（DRC 6→0 自愈 + 1016-DPI PBR）
│   ├── 02_breath555_ring_v1/              # 2 层 52×45mm 环形实板（127 过孔 + Phase 0 HTML）
│   └── 04_fault_injection_guard/          # 19 类确定性 CAM、DFM、物理与语义 Diff/BASELINE_DRIFT 负对照守卫
└── docs/                                  # 评委 3 分钟指南、展示图、6L/2L 诊断 SVG、双模型复核与局限性声明
```

| 交付物 | 路径 | SHA-256 |
| :--- | :--- | :--- |
| **Case 0 V7 制造 Gerber（6L 70×50mm 100W PD 3.1）** | `cases/00_pd100w_smartpower_6l/outputs/PD100W_SmartPower_6L_Gerber.zip` | `86FADF205222EDDFE66FF4ADF05C3DA430C67088D2F43938A2AEA20CADE9D9F5` |
| Case 1 制造 Gerber（2L 60×35mm 矩阵板） | `cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Gerber.zip` | `5060617385E105486FD18789588414AB188CADCD1CB3AAB3E33E36C3E31689A9` |
| Case 2 制造 Gerber（2L 52×45mm 环形板） | `cases/02_breath555_ring_v1/outputs/BREATH_555_V1_Gerber.zip` | `D1F5E581AAA42C96BE4B58BA0D6070BC965B1F6B64D3C7BF7C75A19BE19D8848` |

---

<div align="center">

**如果这套「AI 绘板防呆 Skill + 原生 `.epcb2` 物理深审 + 3 秒通用 3D PBR / iBOM 审板台」对你的硬件开发有帮助，欢迎点一颗 ⭐ Star 收藏！**  
**#嘉立创EDA AI生态热身赛** · MIT License · [参与贡献指南](CONTRIBUTING.md)

<br/>

<a href="https://star-history.com/#xysx90301-code/lceda-ai-pcb-studio&Date">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=xysx90301-code/lceda-ai-pcb-studio&type=Date&theme=dark" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=xysx90301-code/lceda-ai-pcb-studio&type=Date" />
    <img src="https://api.star-history.com/svg?repos=xysx90301-code/lceda-ai-pcb-studio&type=Date" alt="Star History Chart" width="600" />
  </picture>
</a>

</div>
