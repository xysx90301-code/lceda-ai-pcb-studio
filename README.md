<div align="center">

# ⚡ LCEDA AI PCB Studio

### **别再用 AI 盲画「0-DRC 废板」了。**
**给 AI 装上芯片级预审门禁、6 层物理场守卫与任意工程一键 1016-DPI 3D PBR 审板台。**

<p>
  <b>#嘉立创EDA AI生态热身赛</b> · <b>AI Agent 赛道</b> · <b>v2.1 旗舰 6 层 100W PD 3.1 0-DRC 落地版</b>
</p>

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![Cases](https://img.shields.io/badge/Automated%20Suite-7%2F7%20PASS-10b981.svg)](#五7-大可运行自动化测试案例含-6-层旗舰板与-10-类故障守卫)
[![6L Flagship](https://img.shields.io/badge/6L%20100W%20PD%203.1-DRC%20681%E2%86%920%20PASS-ff4f00.svg)](cases/00_pd100w_smartpower_6l/README.md)
[![Fault Guards](https://img.shields.io/badge/Negative%20Controls-10%2F10%20Caught-0f766e.svg)](cases/04_fault_injection_guard/README.md)
[![JLCEDA CLI](https://img.shields.io/badge/JLCEDA%20Pro%20CLI-v4.1.128-2563eb.svg)](https://lceda.cn/page/download)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate.svg)](LICENSE)

<p>
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html"><b>🔥 6 层 100W PD 3.1 四内电爆炸 3D 审板台（95 器件）</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/"><b>🚀 在线展厅总入口</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_studio_v3.html"><b>🎬 Studio V3 白棚 9 幕展厅</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/blob/media/BREATH_555_Matrix_Studio_V3.mp4"><b>▶ 76.8s 1080p 成片</b></a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md"><b>📜 v2.1.0 更新日志</b></a>
</p>

<a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/blob/media/BREATH_555_Matrix_Studio_V3.mp4">
  <img src="docs/images/Cover_Studio_V3_16x9.png" alt="LCEDA AI PCB Studio 工业白棚主图（点击观看 76.8s 1080p 演示成片）" width="94%" />
</a>

<p><sub>▲ 点击封面直接观看 76.8s 工业白棚 1080p 成片（原创 125 BPM Python DSP 无版权配乐 · 托管于独立 <a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media"><code>media</code></a> 分支，保证主分支秒级安装）</sub></p>

</div>

<details>
<summary><b>🎬 展开完整 9 幕工业白棚演示视频章节时间轴（00:00 – 01:16.8 · 1080p 30fps）</b></summary>

| 时段 | 幕次内容 | 核心可核验镜头 |
| :--- | :--- | :--- |
| `00:00 – 00:06` | **实板物理拨动 SW1 开机** | 俯拍 60×35mm 实板通电 → 左滑终端握手 `lceda-pro` CLI |
| `00:06 – 00:14` | **Bento 多 Skill 规格墙** | 展示 Phase 0 门禁、10 大 AI 反例零容忍与板卡参数 |
| `00:14 – 00:22` | **双页规范原理图联审** | 白底双页原理图矢量生长 + 23 枚网络标签 + 官方审查 `0 P0 / 0 P1` |
| `00:22 – 00:34` | **亮白制图桌磁力摆件与并发走线** | 57 器件对齐（19 阻容齐平、4×2 灯阵 4.80mm 等距）与 580 条走线实时布通 |
| `00:34 – 00:42` | **异常自愈高潮：橙色滑窗 DRC 6 → 0** | 真实 `J1` Type-C 槽孔冲突自动避让重铺 + 四步重启回读信任链 |
| `00:42 – 00:50` | **3D X 光铜箔剥层与白棚五层解构** | 1016-DPI 实板阻焊、蚀刻铜箔、FR-4 + 71 金过孔柱、底层 GND 铺铜 |
| `00:50 – 01:00` | **RV1 旋钮实时调频 + 示波器 + 180° 翻背** | TLC555C 三角波频率动态响应 + 4×2 呼吸灯阵实时联动 |
| `01:00 – 01:07` | **四色工艺卡拍快切** | 哑光黑 / 嘉立创绿 / 工业红 / 冰川白阻焊切换 |
| `01:07 – 01:16` | **开源交付墙与白棚终幕** | Gerber / BOM / PnP / 开源复现命令与 `#嘉立创EDA AI生态热身赛` 双标收尾 |

</details>

---

## 🎯 别听我吹，直接 10 秒点开在线实测（免安装 / 免配置）

- **场景 1 · 旗舰 6 层 100W USB-C PD 3.1 智能数控电源（95 器件 · 349 过孔 · 0-DRC）**：  
  直接点开 [**PD100W SmartPower 6L 审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)：把底部 **「层爆炸」滑块拉到 80%**，实时剥开真实 Gerber 渲染的 **L1 功率岛 / In1 完整 PGND / In2 屏蔽高速与开尔文层 / In3 六分区电源内电 / In4 完整 GND / L6 高密控制面**与 349 根镀金过孔柱；点击右侧 16 处 **`P1 · OUTWARD_ACUTE_ANGLE`** 或 95 颗 **交互 iBOM** 任意位号，3D 镜头立即飞抵精确坐标！
- **场景 2 · 为什么说它不只是「画个灯」，而是真能防 0-DRC 翻车？**  
  直接点开 [**Case 0 6 层旗舰实板详情**](cases/00_pd100w_smartpower_6l/README.md) 或 [**Matrix V2 通用审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_matrix_v2.html)：从 `STM32G431CBU6`（0.50 mm UFQFPN-48 原生 UCPD）+ `SC8815`（0.40 mm QFN-32 四管同步升降压）+ `INA226` 4 线开尔文计量，到 `USB_DP/DM (0.201mm)`、`SNS1P/N (0.154mm)`、`INA_SP/N (0.085mm)` 全组等长与 **IPC-2152 载流表**，全部由原生 `.eprj3` + 真实 Gerber 自动解析产出。
- **场景 3 · 想看工业白棚发布会片级的真实 `DRC 6 → 0` 自愈与四色工艺切换？**  
  点开 [**Studio V3 白棚 9 幕交互展厅**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_studio_v3.html) 或 [**Cinema V2 黑金影院版**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_cinema_v2.html)，自由拖动进度条核对每一帧实板布线、X 光铜箔剥层与 5 层解构。

---

## 一、30 秒看懂：为什么值得给它点一颗 ⭐ Star？

用大模型直连嘉立创 EDA CLI（`lceda-pro`）画 PCB 时，**最危险的不是报错，而是「官方 DRC 报 0 错误，打样回来一上电就冒烟」**：

- **物料 C 编号与二极管极性幻觉**：AI 靠记忆盲猜电阻 C 编号（差一个尾号阻值差 10 倍）或因原理图旋转角度把 28V TVS 二极管接反，上电瞬间直接短路烧板；
- **「0 DRC 废板」十大反例**：官方默认 DRC 不拦截 2/4 层盘中孔、阻容腹下穿线、接点向外 45° 酸蚀锐角、未重建空心铜皮（Gerber 里 0 个 `G36*`）、电源载流不足与多层内电参考面信号污染；
- **纯黑终端 JSON 反人类**：审板时盯着几百行坐标日志，根本不知道哪根线违例、哪颗电容没焊、4 层内电铜皮有没有被割断。

**LCEDA AI PCB Studio 把「画板前防幻觉 → 画板中严门禁 → 画板后物理深审 → 任意 2/4/6 层工程一键 3D 审板交付」打通成一套开源、零构建、可跨宿主挂载的 AI 硬件工程底座：**

| 核心能力 | 传统裸 AI / 纯终端脚本 | **LCEDA AI PCB Studio (v2.1)** |
| :--- | :--- | :--- |
| **Phase 0 防幻觉** | 拿到需求直接写 `.eprj3`，错脚靠肉眼碰运气 | 强制原厂手册摘录 + **立创 C 编号在线反查 + 交互式单文件 HTML 预审**，签字后再动 EDA |
| **高复杂 6 层落地** | 只敢演示几颗件的玩具双面板 | **已实测落地 6 层 70×50mm 100W USB-C PD 3.1 智能数控电源**（95 器件 / 349 过孔 / 4 内电层 / 官方 DRC `681 → 0`） |
| **底层 `.epcb2` 物理深审** | 只看官方 DRC = 0，漏掉载流/酸蚀/盘中孔/穿阻容/内电污染 | **零依赖多区段 `.epcb2` 解析**（含墓碑日志重放）：IPC-2152 载流、接点向外锐角、2/4L 盘中孔、阻容穿线、6 层内电平面隔离、差分/开尔文等长 + 2D 诊断 SVG |
| **反循环论证守卫** | 审计脚本自洽，缺文件也容易虚报 `PASS` | 严格 **PASS / FAIL / UNMEASURED** 三态裁决 + **10 类确定性故障注入负对照（10/10 拦截）** + 保存关闭独立重开二次回读 |
| **3D 视觉与装配交付** | 只有黑底终端 JSON，缺少直观审板与焊接辅助 | **一条命令输入任意 2/4/6 层 `.eprj3` + Gerber ZIP → 3 秒生成单文件 3D PBR 多层爆炸审板台 + 交互 iBOM + 报错 3D 飞镜** |

### 真实工程视觉实证（全部由本仓库真实 6 层 + 2 层 `.eprj3` 与 Gerber 自动产出）

<table>
  <tr>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Top.png" alt="Case 0 6层 100W PD 3.1 顶层功率面" /><br/>
      <b>旗舰 Case 0（6 层 70×50mm）：100W 四管升降压功率岛 + 四角 M3 接地星环（官方 DRC 681 → 0）</b>
    </td>
    <td width="50%" align="center">
      <img src="cases/00_pd100w_smartpower_6l/docs/PCB_Bottom.png" alt="Case 0 6层 100W PD 3.1 底层高密控制面" /><br/>
      <b>旗舰 Case 0 底层：STM32G431 + SC8815 + INA226 双排 45° 交错扇出（95 器件 / 349 过孔）</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/pd100w_6l_physics_diag.svg" alt="Case 0 6层 2D 物理诊断 SVG" /><br/>
      <b>6 层原生 .epcb2 物理深审 SVG：0 P0 / 0 非 45° / 0 穿阻容 / 0 内电层污染 / 3 组差分偏差 ≤ 0.20mm</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/v3_hero_wipe_drc0.png" alt="真实异常自愈 DRC 6->0" /><br/>
      <b>Case 1 工业白棚异常自愈：J1 Type-C 槽孔冲突 DRC 6 → 0 + 保存重开独立回读</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/v3_hero_white_explode.png" alt="白棚 5 层真实 Gerber 爆炸图" /><br/>
      <b>1016-DPI 真实 Gerber 驱动：白棚 5 层铜箔/阻焊/过孔柱爆炸透视</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/v3_hero_signal_red.png" alt="四色阻焊 PBR 工艺切换" /><br/>
      <b>工业红 / 哑光黑 / 嘉立创绿 / 冰川白四色阻焊 PBR 实板工艺核验</b>
    </td>
  </tr>
</table>

---

## 二、系统架构与全链路数据流

```mermaid
flowchart LR
    P0["Phase 0 芯片手册 + C编号反查<br/>HTML-First 交互预审签字"] --> S1["AI Agent Skill + lceda-pro CLI<br/>3页A4原理图联审 & 6层 0-DRC 落盘"]
    S1 --> A1["保存 → 关闭 → 独立重开回读<br/>eprj3_audit.py 2/4/6层三态签核"]
    S1 --> P1["physics_audit.py 原生 .epcb2 解析<br/>IPC-2152 / 锐角 / 盘中孔 / 穿阻容 / 内电 / 差分"]
    A1 --> F1["10 类确定性故障注入守卫<br/>打破循环论证 · 杜绝假绿灯"]
    P1 --> B3["build_3d_studio.py 通用生成器<br/>任意 2/4/6 层 3 秒产出 3D PBR + iBOM + 飞镜"]
    A1 --> R1["gerber_to_pbr.py 1016-DPI 光栅化<br/>实板贴图 + 纯 DSP 无版权视频渲染"]
```

---

## 三、作者工程手记 · 真实踩坑与架构演进（Human-in-the-Loop）

> 这不是一个套壳生成的“一次性演示脚本”，仓库里的每一条硬约束、每一行解析逻辑，都来自我用 AI 驱动 `lceda-pro` 画真实 2 层与 6 层板卡时亲手踩过的坑：

1. **做 6 层 100W PD 3.1 旗舰板时，工具链当场救了我三次命（避免上电直烧电源！）**：
   - **立创 C 编号幻觉拦截**：生成 `TPS54302` 28V→5V 辅助电源时，AI 凭记忆把 `75kΩ` 反馈电阻写成了 `C23244`（实际是 `768kΩ`！）；接入 `lceda-pro` 在线库实机反查后当场抓出，换用核验通过的 `0603WAF7502T5E`（`C23242`），实算稳压精确落在 `5.066V`。
   - **原理图跨线粘连拦截**：3 页 A4 原理图（95 器件 / 346 引脚）画完后，结合 PNG 人工目检与 `.esch2` 导线图拓扑脚本揪出 4 处隐蔽短路（`ENC_A↔ENC_B`、`PGND↔SNS1N`、`SC_BT1↔VBUS`、`BOOT0↔NRST`），逐一修复并通过官方 `easyeda-schematic-review` **0 P0 / 0 P1**。
   - **28V TVS 极性反接惊魂**：导入 PCB 后跑焊盘级网络回读，发现因原理图旋转角度差异导致 `D1 (SMBJ28A)` 28V TVS 阳极/阴极反接——如果不做焊盘反查直接打样，28V `VBUS` 上电瞬间就会经 `D1` 正向导通直接烧板！脚本自动 180° 翻转并二次回读确认 `D1.2(K)=VBUS / D1.1(A)=PGND`。
2. **6 层 0.40 mm QFN 高密板 `DRC 681 → 0` 的 2 次熔断实战**：
   - 面对 `STM32G431`（0.50 mm UFQFPN-48）与 `SC8815`（0.40 mm QFN-32）高密阵列，首轮布线爆出 **681 条**官方严格 DRC；升级「双排 45° 交错扇出矩阵 + 100% 标准化 `0.30/0.60 mm` 过孔 + PathFinder 靶向拆线」后收敛至 **87 条**。
   - 中途尝试全局统一外扩焊盘网格导致未连接数从 0 恶化到 16，**当场触发 2 次熔断门禁回滚**，改用精确欧氏 `pad_halo (0.27 mm)` / `via_halo (0.48 mm)` + `0.10 mm` 细网格收尾 + 线宽 `≥ 0.140 mm`，最终按 `101 → 4 → 3 → 0` 彻底清零，并在独立新会话重开回读确认 `drcPassed: true`、`totalCount: 0`！
3. **为什么把「墓碑日志重放 + 重启回读 + M3 星形孔豁免」做成底层硬规则？**  
   实测嘉立创专业版 `v4.1.128` 无头 CLI 时，先后踩中：① `save() === true` 不等于磁盘可靠落盘，必须强制「保存 → 关闭 → 独立重开 → 回读严格 DRC」；② 未重建铺铜导出的 Gerber 里只有空心边框（`G36* = 0`）；③ `.epcb2` 是多区段追加日志，删掉的旧走线以墓碑残留；④ 物理审计首跑矩阵板时四角爆出 66 条锐角警告，点进 3D 飞镜一看 64 条都是我特意设计的 **M3 接地 8 孔星形地环**，遂加上「M3 接地星形辐射孔豁免」，让真正有价值的 2 条（Matrix V2）/ 16 条（PD100W 6L）锐角分支一目了然。

---

## 四、1 分钟极速复现（任何电脑 / 零 npm 安装）

### 1. 克隆并安装 Python 依赖

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install -r requirements.txt
```

### 2. 一键跑通全部 7 项自动化验证（含 6 层旗舰板与 10 类故障注入守卫）

```bash
python tools/check_no_secrets.py
python tools/verify_cases.py --case all
```

### 3. 给你的任意 2/4/6 层 `.eprj3` 板卡一键生成 3D PBR + iBOM + 报错飞镜审板台

```bash
# 旗舰 6 层板（4 层内电铜皮滑块爆炸 + 95 器件交互 iBOM + 349 过孔柱）
python tools/build_3d_studio.py --case cases/00_pd100w_smartpower_6l --out tmp/pd100w_6l_review.html

# 同时输出 6 层原生 .epcb2 物理深审 JSON 与 2D 红圈诊断 SVG
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --svg tmp/pd100w_diag.svg --strict

# 启动本地展厅导航站（一键浏览 6 层旗舰板、Matrix V2、Ring V1、白棚 V3 与官方原理图审查）
python tools/studio_server.py
```

### 4. 一键挂载为 AI Agent Skill（任选一种）

**方式 A：`npx skills` 跨宿主一键安装（支持 Claude Code / Codex / Cursor / Windsurf / Trae）**

```bash
npx skills add xysx90301-code/lceda-ai-pcb-studio
```

**方式 B：Windows PowerShell 一键安装（免 Node，默认装入 `~/.agents/skills`，支持 `$env:LCEDA_STUDIO_TARGET="codex"|"claude"|"local"`）**

```powershell
irm https://raw.githubusercontent.com/xysx90301-code/lceda-ai-pcb-studio/main/scripts/install.ps1 | iex
```

**方式 C：macOS / Linux 一键安装**

```bash
curl -fsSL https://raw.githubusercontent.com/xysx90301-code/lceda-ai-pcb-studio/main/scripts/install.sh | bash
```

---

## 五、7 大可运行自动化测试案例（含 6 层旗舰板与 10 类故障守卫）

全部 7 个测试案例已在 GitHub Actions（Python 3.11 / 3.12）双矩阵全绿通过，单命令均可独立复现：

| 案例编号 | 覆盖维度与工程对象 | 运行命令 | 实测预期结果 |
| :---: | :--- | :--- | :--- |
| **Case 0** | **🔥 6 层 70×50mm 100W USB-C PD 3.1 智能数控电源**（`PD100W_SmartPower_6L` · 95 器件 / 349 过孔 / 4 内电层 / 官方 DRC `681→0` / 3 页原理图 0 P0·0 P1） | `python tools/verify_cases.py --case pd100w_6l` | `[PASS] Case 0 (pd100w_6l): 70.0x50.0mm 6L .eprj3 + Gerber (G36 GTL=24/GBL=17/G1=1/G3=6/G4=1, vias=349), 95 comps, 0 P0 / 0 non45 / 0 passthrough / 0 In1-In3-In4 signal, diff/Kelvin skew (INA_SP=0.085mm, SNS1P=0.154mm, USB_DP=0.201mm), 6L 4-inner-plane 3D studio verified.` |
| **Case 1** | **2 层 60×35mm 矩阵实板**（`BREATH_555_MATRIX_V2` · 真实 `DRC 6→0` 自愈 + 官方原理图审查 0 P0/0 P1 + 7 层 1016-DPI PBR） | `python tools/verify_cases.py --case matrix_v2` | `[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.` |
| **Case 2** | **2 层 52×45mm 环形实板**（`BREATH_555_V1` · 127 过孔 + Gerber/BOM/PnP + Phase 0 HTML） | `python tools/verify_cases.py --case ring_v1` | `[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.` |
| **Case 3** | **CAM 与三态故障注入守卫（5/5 负对照）**：剥离 `G36*` 空铜皮、缺 `.GKO`、非 45° 线、2L 盘中孔、缺 BOM 强制 `UNMEASURED` | `python tools/verify_cases.py --case fault_guard` | `[PASS] Case 3 (fault_guard): 5/5 CAM & tri-state negative controls verified — caught empty G36* pour, missing GKO, non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing.` |
| **Case 4** | **1016-DPI RS-274X Gerber → 7 层 PBR 实时光栅化**（任意 `.GKO` 板框自动识别） | `python tools/verify_cases.py --case gerber_pbr` | `[PASS] Case 4 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.` |
| **Case 5** | **原生 `.epcb2` 物理深审与 5 类物理故障注入（总计 10/10 负对照）**：IPC-2152 载流超限、内电层信号污染、接点向外锐角、阻容腹下穿线、差分对偏差 + SVG 诊断 | `python tools/verify_cases.py --case physics_guard` | `[PASS] Case 5 (physics_guard): real .epcb2 IPC-2152 & geometry baselines PASS + 5/5 injected physics faults caught (IPC-2152 undersized, inner-plane signal, outward acute trap, R-passthrough, diff-pair skew) + SVG diagnostic verified.` |
| **Case 6** | **通用任意板卡 3D PBR + iBOM HTML 生成器端到端实测** | `python tools/verify_cases.py --case studio_gen` | `[PASS] Case 6 (studio_gen): live universal 3D PBR + iBOM HTML generated (..., 57 3D comps, 71 vias, verdict=PASS).` |

---

## 六、评委核验直达索引（目标验收表 / 多模型实测 / 诚实边界）

- 📋 **加权目标验收表（加权完成度 `95%`，严格三态裁决）**：[**ACCEPTANCE.md**](ACCEPTANCE.md)（P0 `85% / 85%` 全额达成，P1 `10% / 15%` 已达成含 6 层旗舰板 G7，余下 5% 如实标 `UNMEASURED`）
- 🤖 **多厂商大模型实测兼容矩阵**：[**docs/multi_model_eval.md**](docs/multi_model_eval.md)（当前实测记录覆盖 Google Gemini 与 OpenAI Codex 2 家厂商，含统一可复现评测协议）
- ⚖️ **诚实局限与工程边界声明**：[**docs/limitations.md**](docs/limitations.md)（明确标注实物上电测试与其余大模型厂商的 `UNMEASURED` 状态、Case 0 的 16 处 P1 45° 分支提醒及 6 层树脂塞孔豁免规则）
- 🎬 **演示成片与一键重渲**：成品 76.8s 1080p 白棚视频归档于独立孤儿分支 [**`media`**](https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media)；如需本机纯 Python DSP 无版权重渲，运行 `python tools/render_studio_video.py`。

---

## 七、仓库结构与关键交付物 SHA-256

```text
lceda-ai-pcb-studio/
├── README.md                              # 参赛主文档（含 #嘉立创EDA AI生态热身赛）
├── ACCEPTANCE.md                          # 加权目标验收表（95% 实测达成 · 三态裁决）
├── CHANGELOG.md                           # 版本演进记录（v1.0.0 → v2.1.0）
├── .github/workflows/ci.yml               # Python 3.11 / 3.12 自动回归 + 6L/2L 物理审计 CI
├── scripts/                               # Windows / macOS / Linux 一键安装 Skill 脚本
├── skills/lceda-ai-pcb-studio/            # 可挂载 AI Agent Skill、知识库与 4 阶段提示词模板
├── tools/
│   ├── eprj3_audit.py                     # 2/4/6 层 .eprj3 / Gerber / BOM / PnP 三态制造签核器
│   ├── physics_audit.py                   # 原生 .epcb2 多区段解析 + 6L 内电隔离/IPC-2152/锐角/穿阻容/差分 + SVG
│   ├── build_3d_studio.py                 # 任意 2/4/6 层板卡 3 秒产出 3D PBR 四内电爆炸 + iBOM + 报错飞镜
│   ├── gerber_to_pbr.py                   # 通用 RS-274X Gerber -> 1016-DPI PBR 贴图光栅化器
│   ├── verify_cases.py                    # 7 项自动化测试案例（含 6L 旗舰板与 10 类故障注入负对照）
│   ├── studio_server.py                   # 零配置本地展厅服务器
│   ├── render_studio_video.py             # 纯 Python DSP 125 BPM 无版权配乐 + Chrome CDP 1080p 成片渲染器
│   └── check_no_secrets.py                # 仓库隐私/密钥/本机绝对路径扫描（接入 CI）
├── studio/                                # GitHub Pages 线上交互展厅（含 6 层旗舰板 4 内电爆炸审板台）
├── cases/
│   ├── 00_pd100w_smartpower_6l/           # 🔥 旗舰 6 层 70×50mm 100W USB-C PD 3.1 智能数控电源（0-DRC PASS）
│   ├── 01_breath555_matrix_v2/            # 2 层 60×35mm 矩阵实板（DRC 6→0 自愈 + 1016-DPI PBR）
│   ├── 02_breath555_ring_v1/              # 2 层 52×45mm 环形实板（127 过孔 + Phase 0 HTML）
│   └── 04_fault_injection_guard/          # 10 类确定性 CAM & 物理故障负对照守卫
└── docs/                                  # 展示图、6L/2L 2D 物理诊断 SVG、多模型矩阵与局限性声明
```

| 交付物 | 路径 | SHA-256 |
| :--- | :--- | :--- |
| **Case 0 制造 Gerber（6L 70×50mm 100W PD 3.1）** | `cases/00_pd100w_smartpower_6l/outputs/PD100W_SmartPower_6L_Gerber.zip` | `8EAF4AD0A1C87AD0C2CAE43431BF5BC225DA39AF8D362C0EA670D107D3273B8E` |
| Case 1 制造 Gerber（2L 60×35mm 矩阵板） | `cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Gerber.zip` | `5060617385E105486FD18789588414AB188CADCD1CB3AAB3E33E36C3E31689A9` |
| Case 2 制造 Gerber（2L 52×45mm 环形板） | `cases/02_breath555_ring_v1/outputs/BREATH_555_V1_Gerber.zip` | `D1F5E581AAA42C96BE4B58BA0D6070BC965B1F6B64D3C7BF7C75A19BE19D8848` |

---

<div align="center">

**如果这套「AI 防幻觉 + 6 层物理审计 + 任意工程一键 3D PBR 内电爆炸审板台」对你的硬件开发有帮助，欢迎点一颗 ⭐ Star 支持！**  
**#嘉立创EDA AI生态热身赛** · MIT License

</div>
