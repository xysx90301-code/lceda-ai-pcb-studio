# 目标验收表（ACCEPTANCE）

> 参赛话题：**#嘉立创EDA AI生态热身赛**  
> 裁决原则：严格执行三态裁决 **`PASS` / `FAIL` / `UNMEASURED`**——凡缺少真实文件、实跑命令或外部复核证据的项目，一律诚实标为 `UNMEASURED`，绝不虚标 `PASS`。

## 1. 加权目标达成总览（v2.0 升级版）

本验收表与赛事立项目标严格 1 对 1 对齐：核心 **P0 目标权重 85%**，进阶 **P1 目标权重 15%**。

- **当前实测加权完成度：`90%`**（P0：`85% / 85%` 全部 `PASS`；P1：`5% / 15%` 已 `PASS`，余下 `10%` 诚实标为 `UNMEASURED` 待后续里程碑补齐，满足赛事 `≥ 80%` 核心验收门槛）。

| 编号 | 级别 | 验收目标 | 量化验收标准与核验命令 | 权重 | 当前状态 | 实测证据摘要 |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **G1** | P0 | Phase 0 HTML-First 预审门禁与可安装 AI Agent Skill | 输出可独立挂载的 `SKILL.md`、知识库与 4 阶段提示词模板；3 套实板均具备独立 Phase 0 交互式 HTML 预审页，核对板框、引脚序与净空 | 15% | **PASS** | `skills/lceda-ai-pcb-studio/SKILL.md` 及 3 套预审页（`BREATH_555_Grid_Preview.html` / `BREATH_555_Fresh_Preview.html` / `V2_preview.html`）全部就绪 |
| **G2** | P0 | 原生 `lceda-pro` CLI 端到端落地 ≥ 3 套 0-DRC 实板工程（覆盖 2 层与 4 层） | 公开 ≥ 3 套真实 `.eprj3` + RS-274X Gerber + BOM + PnP；运行 `python tools/eprj3_audit.py --case <dir> --strict` 全部 `PASS` | 20% | **PASS** | Case 1（2L `60×35mm`, `G36*` Top=5/Bot=1, 71 vias）、Case 2（2L `52×45mm`, `G36*` Top=14/Bot=2, 127 vias）、Case 3（4L `96×78mm`, `G36*` Top=34/In1=1/In2=1/Bot=41, 81 vias）全部 `PASS` |
| **G3** | P0 | 原生 `.epcb2` 物理深审与 10 类确定性故障注入守卫（反循环论证） | 实现零依赖多区段 `.epcb2` 解析器、IPC-2152 载流、接点向外锐角、2/4L 盘中孔、阻容穿线、4L 内层参考面、差分偏差审计与 2D SVG；`verify_cases.py --case fault_guard` & `physics_guard` 共 10/10 故障全拦截 | 25% | **PASS** | Case 1 实板 `DRC 6 → 0` 自愈且官方原理图审查 0 P0/0 P1；Case 4（5 类 CAM/三态故障）与 Case 6（5 类物理/几何故障）共 **10/10 拦截**，已生成 2D 红圈诊断 SVG |
| **G4** | P0 | 通用 1016-DPI Gerber PBR 光栅化 + 任意板卡一键 3D 审板台与 iBOM | `tools/gerber_to_pbr.py` 自动识别任意 `.GKO` 板框；`tools/build_3d_studio.py` 输入任意 `.eprj3` + Gerber ZIP 自动产出单文件交互 3D PBR + iBOM + 报错飞镜 HTML，并上线 GitHub Pages | 15% | **PASS** | Case 5 实时光栅化 `2400×1400 px`；Case 7 为 4 层板实时生成含双内电层爆炸的 3D 审板台（`review_fk723_4layer.html` / `review_matrix_v2.html` / `review_ring_v1.html` 均已上线 Pages） |
| **G5** | P0 | 双版本自动化 CI 回归、隐私零泄露与独立媒体分支规范 | GitHub Actions 在 Python 3.11 / 3.12 自动运行 `check_no_secrets.py` + 7 项测试案例 + 3 板严格 CAM/物理审计；主仓与大视频分离 | 10% | **PASS** | GitHub Actions 双矩阵 CI 全绿；`check_no_secrets.py` 0 违规；`main` 分支保持轻量化，76.8s MP4 独立存于 `media` 分支 |
| **G6** | P1 | 无版权程序化配乐 1080p 演示成片与一键重渲管线 | 提供跨平台 Chrome CDP + FFmpeg + 125 BPM 纯 Python DSP 成片渲染器，并交付 76.8s 1080p 工业白棚成片 | 5% | **PASS** | `tools/render_studio_video.py` 已脱敏并内置纯 DSP 音效；`BREATH_555_Matrix_Studio_V3.mp4` 归档于 `media` 分支 |
| **G7** | P1 | 6 层高复杂旗舰板（Case 0：100W USB-C PD 双向升降压智能电源）落地与实测 | 推进 `STM32G431CBU6`（原生 UCPD）+ `SC8815` + `INA226` 4 线开尔文 6 层板从 Phase 0 HTML 预审到 0-DRC 落盘与 6 层 3D 内电爆炸审计 | 5% | **UNMEASURED**（规划开发中） | 核心芯片手册布局规则已调研完毕，即将按 Phase 0 → 原理图 → 6 层 PCB 逐步提交至主仓 |
| **G8** | P1 | 多厂商大模型横向实测扩展（目标 ≥ 4 家厂商）与可选实物上电实拍 | 使用统一版本与任务卡扩展验证更多大模型厂商；视周期补充实板打样通电实拍 | 5% | **UNMEASURED**（已完成 2 家） | 已完成 Google Gemini 与 OpenAI Codex 2 家实测（见 `docs/multi_model_eval.md`）；DeepSeek / Claude / Qwen 待后续里程碑补充 |

---

## 2. 本机全量复现记录（v2.0 · 2026-12-25）

运行环境：Windows 11 · Python 3.12.10 · JLCEDA Pro CLI `v4.1.128.eafc08c8`

```text
$ python tools/check_no_secrets.py
[PASS] Secret & hardcoded-path hygiene scan clean (0 violations).

$ python tools/verify_cases.py --case all
[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.
[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.
[PASS] Case 3 (fk723_4layer): 96.0x78.0mm 4L .eprj3 + Gerber (G36 Top=34/In1=1/In2=1/Bot=41, vias=81), BOM (11 rows) & PnP (18 rows) + V2 HTML preview verified.
[PASS] Case 4 (fault_guard): 5/5 negative controls verified — caught empty G36* pour, missing GKO layer, non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing.
[PASS] Case 5 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.
[PASS] Case 6 (physics_guard): real 4L/2L IPC-2152 & geometry baselines PASS + 5/5 injected physics faults caught (IPC-2152 undersized, 4L inner-plane signal, outward acute trap, R-passthrough, diff-pair skew) + SVG diagnostic verified.
[PASS] Case 7 (studio_gen): live universal 3D PBR + iBOM HTML generated for 4L board (566.4 KB, 2 real inner copper planes, 18 3D comps, 81 vias).

ALL 7/7 VERIFICATION CASE(S) PASSED.
```
