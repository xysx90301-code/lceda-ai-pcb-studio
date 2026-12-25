<div align="center">

# ⚡ LCEDA AI PCB Studio

### **别再用 AI 盲画「0-DRC 废板」了。**
**给 AI 装上芯片级预审门禁、物理场守卫与任意工程一键 1016-DPI 3D PBR 审板台。**

<p>
  <b>#嘉立创EDA AI生态热身赛</b> · <b>AI Agent 赛道</b> · <b>v2.0 通用物理审计与 3D 审板引擎</b>
</p>

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![Cases](https://img.shields.io/badge/Automated%20Suite-7%2F7%20PASS-10b981.svg)](#五7-大可运行自动化测试案例含-10-类确定性故障守卫)
[![Fault Guards](https://img.shields.io/badge/Negative%20Controls-10%2F10%20Caught-ff4f00.svg)](cases/04_fault_injection_guard/README.md)
[![JLCEDA CLI](https://img.shields.io/badge/JLCEDA%20Pro%20CLI-v4.1.128-2563eb.svg)](https://lceda.cn/page/download)
[![License: MIT](https://img.shields.io/badge/License-MIT-slate.svg)](LICENSE)

<p>
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/"><b>🚀 在线免安装 · 通用 3D PBR 审板展厅总入口</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_fk723_4layer.html"><b>🧊 4 层雷达板 3D 内电爆炸 + 报错飞镜</b></a>
  &nbsp;·&nbsp;
  <a href="https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_studio_v3.html"><b>🎬 Studio V3 白棚 9 幕交互展厅</b></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/xysx90301-code/lceda-ai-pcb-studio/blob/media/BREATH_555_Matrix_Studio_V3.mp4"><b>▶ 76.8s 1080p 成片在线播放</b></a>
  &nbsp;·&nbsp;
  <a href="CHANGELOG.md"><b>📜 v2.0.0 更新日志</b></a>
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

- **场景 1 · 官方 DRC 报 0，但 `CAN_H / CAN_L` 差了 1.06 mm，怎么 3 秒钟找到它？**  
  直接点开 [**4 层 STM32H723 雷达板在线 3D 审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_fk723_4layer.html)：把底部 **「层爆炸」滑块拉到 75%** 查看真实的 `In1` GND 与 `In2` 3V3 内电铜皮，再点右侧 **`P1 · DIFF_PAIR_SKEW`** 卡片——**3D 镜头会自动飞抵 `(79.0, 65.4) mm` 并点亮脉冲橙色定位针**。
- **场景 2 · 5V 走线到底能不能扛 1.5A？贴片焊接时怎么防漏焊？**  
  在同一审板台切到 **「IPC-2152 电源」** 页签，实测 5V 最小线宽 `0.813 mm`（载流 `2.79 A` @ ΔT=20°C）、3V3 `0.508 mm`（`1.99 A`）一目了然；切到 **「交互 iBOM」** 搜索任意位号并勾选焊接进度，3D 绿针同步飞到对应焊盘！
- **场景 3 · 想看 2 层板真实 `DRC 6 → 0` 自愈与 60×35mm 工业白棚演示？**  
  点开 [**Studio V3 交互展厅**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/matrix_studio_v3.html) 或 [**Matrix V2 通用审板台**](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_matrix_v2.html)，自由拖动时间轴、切换四色阻焊与 3D 元件显示。

---

## 一、30 秒看懂：为什么值得给它点一颗 ⭐ Star？

用大模型直连嘉立创 EDA CLI（`lceda-pro`）画 PCB 时，**最危险的不是报错，而是「官方 DRC 报 0 错误，打样回来却直接翻车」**：

- **引脚镜像与手册幻觉**：AI 不核对数据手册与排母正反序就直接写工程，120 脚核心板插反即报废；
- **「0 DRC 废板」十大反例**：官方默认 DRC 不拦截 2/4 层盘中孔（Via-in-Pad）、穿阻容腹下走线、接点向外 45° 酸蚀锐角、未重建空心铜皮（Gerber 里 0 个 `G36*`）、电源载流不足与内层平面污染；
- **纯黑终端 JSON 反人类**：审板时盯着几百行坐标日志，根本不知道哪根线违例、哪颗电容没焊、内层铜皮有没有被割断。

**LCEDA AI PCB Studio 把「画板前防幻觉 → 画板中严门禁 → 画板后物理审计 → 任意工程一键 3D 审板交付」打通成一套开源、零构建、可跨宿主挂载的 AI 硬件工程底座：**

| 核心能力 | 传统裸 AI / 纯终端脚本 | **LCEDA AI PCB Studio (v2.0)** |
| :--- | :--- | :--- |
| **Phase 0 防幻觉** | 拿到需求直接写 `.eprj3`，错脚靠肉眼碰运气 | 强制芯片手册核对 + **0/N 引脚数值校验 + 交互式单文件 HTML 预审**，签字后再动 EDA |
| **底层 `.epcb2` 解析** | 依赖手工导出 JSON 或直接数行（含已删墓碑误差） | **零外部依赖直读原生 `.epcb2` 多区段格式**，精确重放删除墓碑并还原全板毫米级世界坐标焊盘与走线 |
| **物理与几何深审** | 只看官方 DRC = 0，漏掉载流/酸蚀/盘中孔/穿阻容 | **IPC-2152 载流温升 + 接点向外锐角 + 2/4L 盘中孔 + 阻容穿线 + 4L 内层参考面 + 差分/开尔文等长**，附 2D 红圈诊断 SVG |
| **反循环论证守卫** | 审计脚本自洽，缺文件也容易虚报 `PASS` | 严格 **PASS / FAIL / UNMEASURED** 三态裁决 + **10 类确定性故障注入负对照（10/10 拦截）** |
| **3D 视觉与装配交付** | 只有黑底终端 JSON，缺少直观审板与焊接辅助 | **一条命令输入任意 `.eprj3` + Gerber ZIP → 3 秒生成单文件 3D PBR 审板台 + 交互 iBOM + 点击报错 3D 飞镜定位** |

### 真实工程视觉实证（全部由本仓库真实 `.eprj3` 与 Gerber 自动产出）

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/v3_hero_wipe_drc0.png" alt="真实异常自愈 DRC 6->0" /><br/>
      <b>真实异常自愈：J1 Type-C 槽孔冲突 DRC 6 → 0 + 保存重开独立回读</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/v3_hero_white_explode.png" alt="白棚 5 层真实 Gerber 爆炸图" /><br/>
      <b>1016-DPI 真实 Gerber 驱动：白棚 5 层铜箔/阻焊/过孔柱爆炸透视</b>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/images/fk723_pcb_v2_all.png" alt="FK723 4 层雷达底板" /><br/>
      <b>4 层 96×78mm STM32H723 + 4D 雷达扩展底板（120/120 脚核对 · In1/In2 完整平面）</b>
    </td>
    <td width="50%" align="center">
      <img src="docs/images/fk723_physics_diag.svg" alt="物理审计 2D 红圈诊断 SVG" /><br/>
      <b>physics_audit.py 自动产出 2D 红圈诊断 SVG（精准揪出 CAN_H/CAN_L 1.06mm 偏差）</b>
    </td>
  </tr>
</table>

---

## 二、系统架构与全链路数据流

```mermaid
flowchart LR
    P0["Phase 0 芯片手册与 0/N 引脚表<br/>HTML-First 交互预审签字"] --> S1["AI Agent Skill + lceda-pro CLI<br/>原理图联审 & 0-DRC 落盘"]
    S1 --> A1["保存 → 关闭 → 独立重开回读<br/>eprj3_audit.py 三态制造签核"]
    S1 --> P1["physics_audit.py 原生 .epcb2 解析<br/>IPC-2152 / 锐角 / 盘中孔 / 穿阻容 / 差分 / SVG"]
    A1 --> F1["10 类确定性故障注入守卫<br/>打破循环论证 · 杜绝假绿灯"]
    P1 --> B3["build_3d_studio.py 通用生成器<br/>任意板卡 3 秒产出 3D PBR + iBOM + 报错飞镜 HTML"]
    A1 --> R1["gerber_to_pbr.py 1016-DPI 光栅化<br/>7 层实板贴图 + 纯 DSP 无版权视频渲染"]
```

---

## 三、作者工程手记 · 真实踩坑与架构演进（Human-in-the-Loop）

> 这不是一个套壳生成的“一次性演示脚本”，仓库里的每一条硬约束、每一行解析逻辑，都来自我用 AI 驱动 `lceda-pro` 画真实板卡时亲手踩过的坑：

1. **为什么死磕「先出 HTML 预审，再动嘉立创 EDA」？**  
   画 4 层 STM32H723 + 4D 毫米波雷达扩展底板（Case 3）时，核心板双排 `2×30P` 排母旋转 180° 后奇偶排极易整体镜像，雷达 `MX1.25-8P` 线束又区分同面正线与异面反线。第一次让 AI 直接进 EDA 画，几乎踩中引脚序与供电裕量暗雷。之后我彻底改了流程：**严禁 AI 跳过人工确认直接改工程**，必须先做 120/120 引脚数值核对表 + 生成可交互的单文件 HTML 预审页，我亲自核对完板框投影与接口朝向再放行 CLI。
2. **为什么把「墓碑日志重放 + 重启回读」做成硬门禁？**  
   实测嘉立创专业版 `v4.1.128` 无头 CLI 时，先后踩中三个极隐蔽的工程坑：① `save() === true` 不等于磁盘可靠落盘，必须强制「保存 → 关闭 → 独立重开 → 回读严格 DRC」；② 铺铜图元创建后若未触发实心重建，导出的 Gerber 里只有空心边框（`G36* = 0`），直接投板会变成无地平面废板；③ `.epcb2` 是多区段追加日志，删掉的旧走线以空载荷墓碑留在文件里，简单正则统计会严重失真——所以我直接写了完整的 `.epcb2` 多区段状态机解析器（连内嵌 `FOOTPRINT` 局部焊盘库一并还原到毫米级世界坐标）。
3. **为什么从「只做单板视频」升级到「任意板卡一键 3D 报错飞镜审板台」？**  
   早期做完 Matrix V2 白棚 76.8s 演示片后，我自己复盘发现：如果 3D 展厅只写死给 555 矩阵板，评委和其他开发者根本没法拿它审自己的板子！而且我自己写完 `OUTWARD_ACUTE_ANGLE` 接点向外锐角检测、在矩阵板上第一次跑时，四角一下子爆出 **66 条警告**——用刚做好的 3D 飞镜点进去一看，才发现 64 条都是我自己特意设计的 **M3 接地安装孔 8 孔星形地环**！立刻给物理引擎补上「M3 接地星形辐射孔豁免规则」，警告瞬间从 66 条精准收敛为 2 条真实 GND 拐角隐患，也在 FK723 四层板上零配置直接抓出了 `CAN_H / CAN_L` 1.06mm 等长偏差。
4. **为什么 555 只是热身基线，下一步正攻坚 6 层高难旗舰板？**  
   555 呼吸灯是赛事第一步的官方练手题，留作轻量回归案例很合适，但技术含金量远不够打硬仗。目前 v2.0 通用物理审计与 3D 审板台底座已就绪，下一里程碑正在按 Phase 0 严谨推进 **Case 0：6 层 `50×50mm` 100W USB-C PD 3.1 双向升降压智能数控电源（STM32G431CBU6 原生 UCPD + SC8815 四管同步升降压 + INA226 4 线开尔文采样 + 90Ω USB 差分 + 三地单点汇接）**，并将在 2027-02-12 截止前持续提交开发记录与多厂商模型复测结果。

---

## 四、1 分钟极速复现（任何电脑 / 零 npm 安装）

### 1. 克隆并安装 Python 依赖

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install -r requirements.txt
```

### 2. 一键跑通全部 7 项自动化验证与 10 类故障注入守卫

```bash
python tools/check_no_secrets.py
python tools/verify_cases.py --case all
```

### 3. 给你的任意板卡一键生成交互式 3D PBR + iBOM + 报错飞镜审板台

```bash
# 以 4 层 STM32H723 雷达板为例（3 秒内生成单文件 455 KB 交互 HTML，含真实 In1/In2 内电层爆炸）
python tools/build_3d_studio.py --case cases/03_fk723_radar_4layer --out tmp/my_3d_review.html

# 同时输出 IPC-2152 载流/几何物理审计 JSON 与 2D 红圈诊断 SVG
python tools/physics_audit.py --case cases/03_fk723_radar_4layer --budget 5V=1.5 --budget 3V3=1.0 --svg tmp/diag.svg

# 启动本地展厅导航站（自动在浏览器打开全部 3D 审板台、白棚 V3、官方原理图审查与 Phase 0 预审）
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

## 五、7 大可运行自动化测试案例（含 10 类确定性故障守卫）

全部 7 个测试案例已在 GitHub Actions（Python 3.11 / 3.12）双矩阵全绿通过，单命令均可独立复现：

| 案例编号 | 覆盖维度与工程对象 | 运行命令 | 实测预期结果 |
| :---: | :--- | :--- | :--- |
| **Case 1** | **2 层 60×35mm 矩阵板**（`BREATH_555_MATRIX_V2` · 真实 `DRC 6→0` 自愈 + 官方原理图审查 0 P0/0 P1 + 7 层 1016-DPI PBR） | `python tools/verify_cases.py --case matrix_v2` | `[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.` |
| **Case 2** | **2 层 52×45mm 环形板**（`BREATH_555_V1` · 127 过孔 + Gerber/BOM/PnP + Phase 0 HTML） | `python tools/verify_cases.py --case ring_v1` | `[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.` |
| **Case 3** | **4 层 96×78mm STM32H723 + 4D 雷达底板**（`FK723_ExpBoard` · 120/120 脚核对 · `In1` GND / `In2` 3V3 完整实心平面） | `python tools/verify_cases.py --case fk723_4layer` | `[PASS] Case 3 (fk723_4layer): 96.0x78.0mm 4L .eprj3 + Gerber (G36 Top=34/In1=1/In2=1/Bot=41, vias=81), BOM (11 rows) & PnP (18 rows) + V2 HTML preview verified.` |
| **Case 4** | **CAM 与三态故障注入守卫（5/5 负对照）**：剥离 `G36*` 空铜皮、缺 `.GKO`、非 45° 线、2L 盘中孔、缺 BOM 强制 `UNMEASURED` | `python tools/verify_cases.py --case fault_guard` | `[PASS] Case 4 (fault_guard): 5/5 negative controls verified — caught empty G36* pour, missing GKO layer, non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing.` |
| **Case 5** | **1016-DPI RS-274X Gerber → 7 层 PBR 实时光栅化**（任意 `.GKO` 板框自动识别） | `python tools/verify_cases.py --case gerber_pbr` | `[PASS] Case 5 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.` |
| **Case 6** | **原生 `.epcb2` 物理深审与 5 类物理故障注入（总计 10/10 负对照）**：IPC-2152 载流超限、4L 内电层信号污染、接点向外锐角、阻容腹下穿线、差分对偏差 + SVG 诊断 | `python tools/verify_cases.py --case physics_guard` | `[PASS] Case 6 (physics_guard): real 4L/2L IPC-2152 & geometry baselines PASS + 5/5 injected physics faults caught (IPC-2152 undersized, 4L inner-plane signal, outward acute trap, R-passthrough, diff-pair skew) + SVG diagnostic verified.` |
| **Case 7** | **通用任意板卡 3D PBR + iBOM HTML 生成器端到端实测**（4 层含双内电铜皮实时打包） | `python tools/verify_cases.py --case studio_gen` | `[PASS] Case 7 (studio_gen): live universal 3D PBR + iBOM HTML generated for 4L board (566.4 KB, 2 real inner copper planes, 18 3D comps, 81 vias).` |

---

## 六、评委核验直达索引（目标验收表 / 多模型实测 / 诚实边界）

- 📋 **加权目标验收表（P0 85% + P1 15%，严格三态裁决）**：[**ACCEPTANCE.md**](ACCEPTANCE.md)（核心 P0 目标已全额达成，未完成进阶项如实标注 `UNMEASURED`）
- 🤖 **多厂商大模型实测兼容矩阵**：[**docs/multi_model_eval.md**](docs/multi_model_eval.md)（当前实测记录覆盖 Google Gemini 与 OpenAI Codex 2 家厂商，含统一可复现评测协议）
- ⚖️ **诚实局限与工程边界声明**：[**docs/limitations.md**](docs/limitations.md)（明确标注封装固有间距、低风险原理图启发式提示、以及实物打样与更多模型厂商仍在推进中的现状）
- 🎬 **演示成片与一键重渲**：成品 76.8s 1080p 白棚视频归档于独立孤儿分支 [**`media`**](https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media)；如需本机纯 Python DSP 无版权重渲，运行 `python tools/render_studio_video.py`。

---

## 七、仓库结构与关键交付物 SHA-256

```text
lceda-ai-pcb-studio/
├── README.md                              # 参赛主文档（含 #嘉立创EDA AI生态热身赛）
├── ACCEPTANCE.md                          # 加权目标验收表与三态核验记录
├── .github/workflows/ci.yml               # Python 3.11 / 3.12 自动回归 + 隐私/物理审计 CI
├── skills/lceda-ai-pcb-studio/            # 可挂载 AI Agent Skill、知识库与 4 阶段提示词模板
├── tools/
│   ├── eprj3_audit.py                     # .eprj3 / Gerber / BOM / PnP 三态制造签核器
│   ├── physics_audit.py                   # 原生 .epcb2 多区段解析 + IPC-2152/锐角/穿阻容/内电/差分物理审计 + 2D SVG
│   ├── build_3d_studio.py                 # 任意板卡一键生成单文件 3D PBR + iBOM + 3D 报错飞镜审板台
│   ├── gerber_to_pbr.py                   # 通用 RS-274X Gerber -> 7 层 1016-DPI PBR 贴图光栅化器
│   ├── verify_cases.py                    # 7 项自动化测试案例 + 10 类故障注入负对照验收集
│   ├── studio_server.py                   # 零配置本地展厅服务器
│   ├── render_studio_video.py             # 纯 Python DSP 125 BPM 无版权配乐 + Chrome CDP 1080p 成片渲染器
│   └── check_no_secrets.py                # 仓库隐私/密钥/本机绝对路径扫描（接入 CI）
├── studio/                                # GitHub Pages 线上交互展厅（3 套自动生成 3D 审板台 + Studio V3 / Cinema V2）
├── cases/                                 # 3 套完整 0-DRC 原生 .eprj3 工程 + 故障注入守卫（规划新增 Case 0 6L PD100W）
└── docs/                                  # 展示图、2D 物理诊断 SVG、多模型矩阵与局限性声明
```

| 交付物 | 路径 | SHA-256 |
| :--- | :--- | :--- |
| Case 1 制造 Gerber（2L 60×35mm） | `cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Gerber.zip` | `5060617385E105486FD18789588414AB188CADCD1CB3AAB3E33E36C3E31689A9` |
| Case 2 制造 Gerber（2L 52×45mm） | `cases/02_breath555_ring_v1/outputs/BREATH_555_V1_Gerber.zip` | `D1F5E581AAA42C96BE4B58BA0D6070BC965B1F6B64D3C7BF7C75A19BE19D8848` |
| Case 3 制造 Gerber（4L 96×78mm） | `cases/03_fk723_radar_4layer/outputs/FK723_ExpBoard_Gerber.zip` | `7BF929AA5D530BD06DB0A3D8818E50305C57F3E21CEC51B3A86DBD5466867ACB` |

---

<div align="center">

**如果这套「AI 防幻觉 + 物理审计 + 任意工程一键 3D PBR 审板台」对你的硬件开发有帮助，欢迎点一颗 ⭐ Star 支持！**  
**#嘉立创EDA AI生态热身赛** · MIT License

</div>
