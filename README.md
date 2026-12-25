# LCEDA AI PCB Studio

**HTML-First 预审门禁 × 工程级 AI 绘板 Skill × 真实 1016-DPI Gerber PBR 3D 审板与自动验板工作室**

> 参赛话题：**#嘉立创EDA AI生态热身赛**  
> 参赛赛道：**AI Agent 赛道**（支持 Google Antigravity · OpenAI Codex · Claude Code · Trae · WorkBuddy 等主流 Agent 宿主）

[![CI](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/xysx90301-code/lceda-ai-pcb-studio/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](requirements.txt)
[![JLCEDA Pro CLI](https://img.shields.io/badge/JLCEDA%20Pro%20CLI-v4.1.128-orange.svg)](https://lceda.cn/page/download)

![LCEDA AI PCB Studio V3 工业白棚主图](docs/images/Cover_Studio_V3_16x9.png)

---

## 1. 解决什么真实工程痛点？

用大模型直接驱动嘉立创 EDA 专业版 CLI（`lceda-pro`）画板时，普遍存在 4 个高频翻车痛点：

1. **盲写原理图与封装幻觉**：不核对数据手册与排母正反序就直接写工程，导致引脚镜像错位、电源极性反接、连接器方向冲突。
2. **「0 DRC ≠ 能打板」的 AI 走线反例**：官方 DRC 不拦截 2/4 层盘中孔（Via-in-Pad）、穿阻容腹下走线、非 45° 长斜线、铺铜未重建空心框（缺 `G36*`）、无碰撞丝印缺失等问题。
3. **无头保存静默丢盘与循环论证**：CLI `save() === true` 不等于磁盘落盘成功；仅靠自洽脚本容易出现「永远报 PASS」的假绿灯。
4. **缺少面向工程师与审板者的直观 3D/装配验证界面**：纯终端 JSON 日志难以快速目检阻焊开窗、铜箔铺铜连通、丝印避让与多层叠层结构。

**LCEDA AI PCB Studio** 提供从 **Phase 0 规格与 HTML 交互预审 → `lceda-pro` CLI 绘板与 0-DRC 落盘 → 三态严格制造审计与故障注入验证 → 真实 1016-DPI RS-274X Gerber 驱动 Three.js PBR 3D 交互展厅与无版权成片渲染** 的完整闭环：

```mermaid
flowchart LR
    P0["Phase 0 芯片手册与 0/N 引脚核对<br/>HTML-First 交互预审门禁"] --> S1["AI Agent Skill + lceda-pro CLI<br/>原理图与 PCB 0-DRC 落地"]
    S1 --> A1["保存 → 关闭 → 独立重开回读<br/>eprj3_audit.py 三态制造审计"]
    A1 --> F1["Fault-Injection 负对照守卫<br/>5 类真实故障确定性拦截"]
    A1 --> R1["gerber_to_pbr.py 1016-DPI 光栅化<br/>7 层实板铜皮/阻焊/丝印/钻孔"]
    R1 --> V1["Three.js PBR 3D 交互展厅<br/>白棚 Studio V3 / 黑金 Cinema V2 / 自动出片"]
```

### 真实实板与异常自愈视觉成果

| 真实异常自愈对照（`J1` 槽孔冲突 `DRC 6 → 0`） | 白棚 5 层 1016-DPI 真实 Gerber 爆炸解构 | 4 层 STM32H723 + 4D 雷达扩展底板（`96×78mm`） |
| :---: | :---: | :---: |
| ![DRC 6 to 0 Self-Heal](docs/images/v3_hero_wipe_drc0.png) | ![White Studio 5-Strata Explode](docs/images/v3_hero_white_explode.png) | ![FK723 4-Layer PCB](docs/images/fk723_pcb_v2_all.png) |

---

## 2. 演示视频与交互式 3D 展厅

- **76.8s 工业白棚主推演示成片（Studio V3 · 1080p 30fps · 原创 125 BPM Python DSP 无版权配乐）**：已分离存放在独立孤儿分支 [`media`](https://github.com/xysx90301-code/lceda-ai-pcb-studio/tree/media)（保持 `main` 主分支轻量至 ~23 MB 秒级克隆），亦可在本机运行 `python tools/render_studio_video.py` 一键复现。
- **在线/本地零依赖交互展厅**：运行下方命令即可在浏览器自由拖拽时间轴、交互查看白棚 Studio V3、黑金 Cinema V2、官方原理图审查 HTML 及全部 3 块板的 Phase 0 HTML 预审页（Three.js 通过 CDN 自动加载，无需 `npm install`）：

```bash
python tools/studio_server.py
```

---

## 3. 快速安装与 3 步复现

### 环境要求

- Python `3.11+`（Windows / Linux / macOS 均可运行离线审计、故障注入与 1016-DPI 光栅化）
- 如需驱动原生 `.eprj3` 实时写盘与官方 DRC：安装 **嘉立创 EDA 专业版 CLI `v4.1.128+`**（[官方下载](https://lceda.cn/page/download)）
- 如需本地重渲 1080p 演示视频：安装 Chrome / Edge / Chromium

### 安装步骤

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install -r requirements.txt
```

### 挂载为 AI Agent Skill

将 [`skills/lceda-ai-pcb-studio/`](skills/lceda-ai-pcb-studio/) 复制到您所用 Agent 宿主的 Skills 目录即可直接调用（例如 `~/.agents/skills/lceda-ai-pcb-studio/` 或 `~/.codex/skills/lceda-ai-pcb-studio/`）。

---

## 4. 5 个可运行自动化测试案例（含 3 套真实 0-DRC 工程 + 故障注入负对照）

一键运行全部 5 个测试案例：

```bash
python tools/verify_cases.py --case all
```

也可以按单个案例独立复现并查看预期结果：

| 案例编号 | 类别与目标 | 运行命令 | 实测预期结果 |
| :---: | :--- | :--- | :--- |
| **Case 1** | **2 层 60×35mm 矩阵呼吸灯板**（`BREATH_555_MATRIX_V2` · 含真实 `DRC 6→0` 自愈 + 官方原理图审查 HTML + 7 层 1016-DPI 贴图） | `python tools/verify_cases.py --case matrix_v2` | `[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.` |
| **Case 2** | **2 层 52×45mm 环形呼吸灯板**（`BREATH_555_V1` · 完整 `.eprj3` + Gerber + BOM/PnP + Phase 0 HTML） | `python tools/verify_cases.py --case ring_v1` | `[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.` |
| **Case 3** | **4 层 96×78mm STM32H723 + 4D 雷达扩展底板**（`FK723_ExpBoard` · 120/120 脚核对 · `In1` 完整 GND + `In2` 3V3 平面） | `python tools/verify_cases.py --case fk723_4layer` | `[PASS] Case 3 (fk723_4layer): 96.0x78.0mm 4L .eprj3 + Gerber (G36 Top=34/In1=1/In2=1/Bot=41, vias=81), BOM (11 rows) & PnP (18 rows) + V2 HTML preview verified.` |
| **Case 4** | **异常处理与负对照守卫**（确定性注入 5 类故障：剥离 `G36*` 实心铺铜、缺失 `.GKO`、非 45° 走线、2 层盘中孔、缺 BOM/PnP 触发 `UNMEASURED`） | `python tools/verify_cases.py --case fault_guard` | `[PASS] Case 4 (fault_guard): 5/5 negative controls verified — caught empty G36* pour, missing GKO layer, non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing.` |
| **Case 5** | **真实 RS-274X Gerber → 1016-DPI PBR 7 层实时光栅化**（任意板框自动识别） | `python tools/verify_cases.py --case gerber_pbr` | `[PASS] Case 5 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.` |

### 其他常用工具命令

```bash
# 对任意案例目录执行严格三态制造审计（输出 JSON，含 SHA-256 与 G36*/钻孔统计）
python tools/eprj3_audit.py --case cases/01_breath555_matrix_v2 --strict
python tools/eprj3_audit.py --case cases/03_fk723_radar_4layer --strict

# 将任意嘉立创 Gerber ZIP 光栅化为 7 层 1016-DPI PBR 贴图 + 正反面合成预览图
python tools/gerber_to_pbr.py --gerber cases/03_fk723_radar_4layer/outputs/FK723_ExpBoard_Gerber.zip --out tmp/fk723_pbr --preview

# 仓库敏感信息、密钥与本机硬编码路径零容忍扫描（已接入 GitHub Actions CI）
python tools/check_no_secrets.py

# 启动交互式 3D PBR 展厅与 Phase 0 预审导航站
python tools/studio_server.py

# （可选）使用本机 Chrome CDP + FFmpeg 一键重渲 76.8s 1080p Studio V3 成片
python tools/render_studio_video.py --out out_render/BREATH_555_Matrix_Studio_V3.mp4
```

---

## 5. 目标验收表与多厂商大模型实测矩阵

- **加权目标验收表（P0 85% + P1 15%，严格三态裁决）**：详见 [**ACCEPTANCE.md**](ACCEPTANCE.md)（当前核心 P0 目标 **85% / 85% 全部达成**，综合加权完成度 **90%**，所有未完成项如实标为 `UNMEASURED`）。
- **多厂商模型实测兼容矩阵**：详见 [**docs/multi_model_eval.md**](docs/multi_model_eval.md)（当前已完成 **Google Gemini** 与 **OpenAI Codex** 两家厂商实测留证，并附统一提示词与离线验收脚本供跨厂商扩展评测）。
- **现有局限与诚实声明**：详见 [**docs/limitations.md**](docs/limitations.md)（含封装固有极限间距说明、原理图低风险启发式告警解释、以及当前尚未覆盖物理打样通电实拍的边界说明）。

---

## 6. 仓库目录结构

```text
lceda-ai-pcb-studio/
├── README.md                              # 参赛主文档（含 #嘉立创EDA AI生态热身赛）
├── ACCEPTANCE.md                          # 加权目标验收表与 SHA-256 佐证清单
├── LICENSE                                # MIT 开源协议
├── requirements.txt                       # Python 依赖清单
├── .github/workflows/ci.yml               # GitHub Actions 自动化回归 CI（Python 3.11 / 3.12）
├── skills/lceda-ai-pcb-studio/            # 可直接挂载的 AI Agent Skill 与提示词/知识库
├── tools/                                 # 便携化审计、1016-DPI PBR 光栅化、5 案例测试、展厅与视频渲染工具
├── studio/                                # 交互式 3D PBR 展厅（Studio V3 白棚 / Cinema V2 黑金 + 1016-DPI 贴图）
├── cases/
│   ├── 01_breath555_matrix_v2/            # Case 1：2 层 60×35mm 矩阵板原生 .eprj3 + Gerber/BOM/PnP + 原理图审查
│   ├── 02_breath555_ring_v1/              # Case 2：2 层 52×45mm 环形板原生 .eprj3 + Gerber/BOM/PnP + Phase 0 HTML
│   ├── 03_fk723_radar_4layer/             # Case 3：4 层 96×78mm STM32H723 雷达底板原生 .eprj3 + 4L Gerber/BOM/PnP
│   └── 04_fault_injection_guard/          # Case 4：5 类故障注入负对照守卫说明
└── docs/                                  # 展示图、多模型实测矩阵、局限性边界文档
```

---

## 7. 关键交付物 SHA-256 校验表

| 交付物 | 路径 | SHA-256 |
| :--- | :--- | :--- |
| Case 1 制造 Gerber（2L 60×35mm） | `cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_Gerber.zip` | `5060617385E105486FD18789588414AB188CADCD1CB3AAB3E33E36C3E31689A9` |
| Case 1 BOM / PnP | `cases/01_breath555_matrix_v2/outputs/BREATH_555_Matrix_V2_BOM.csv` / `PnP.csv` | `3A0B1C80...EFA20` / `D53E4BF8...65DA3` |
| Case 2 制造 Gerber（2L 52×45mm） | `cases/02_breath555_ring_v1/outputs/BREATH_555_V1_Gerber.zip` | `D1F5E581AAA42C96BE4B58BA0D6070BC965B1F6B64D3C7BF7C75A19BE19D8848` |
| Case 3 制造 Gerber（4L 96×78mm） | `cases/03_fk723_radar_4layer/outputs/FK723_ExpBoard_Gerber.zip` | `7BF929AA5D530BD06DB0A3D8818E50305C57F3E21CEC51B3A86DBD5466867ACB` |

---

> 本项目为 **#嘉立创EDA AI生态热身赛** 参赛开源作品，遵循 MIT 协议开源，欢迎 Star、Fork、试用反馈与 PR 贡献。
