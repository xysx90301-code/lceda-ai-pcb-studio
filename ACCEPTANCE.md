# 目标验收表（ACCEPTANCE）

> 参赛话题：**#嘉立创EDA AI生态热身赛**  
> 裁决原则：严格执行三态裁决 **`PASS` / `FAIL` / `UNMEASURED`**——凡缺少真实文件、实跑命令或外部复核证据的项目，一律诚实标为 `UNMEASURED`，绝不虚标 `PASS`。

## 1. 加权目标达成总览（v2.2.0 零碰撞 6 层板与 11 类负对照版）

本验收表与赛事立项目标严格 1 对 1 对齐：核心 **P0 目标权重 85%**，进阶 **P1 目标权重 15%**。

- **当前实测加权完成度：`95%`**（P0：`85% / 85%` 全部 `PASS`；P1：`10% / 15%` 已 `PASS`（含 G6 视频重渲管线 + G7 6 层 100W PD 3.1 旗舰板 V2 零碰撞 0-DRC 落地），余下 `5%`（G8 其余模型厂商扩展与可选实物打样上电）诚实标为 `UNMEASURED`，远超赛事 `≥ 80%` 核心验收门槛）。

| 编号 | 级别 | 验收目标 | 量化验收标准与核验命令 | 权重 | 当前状态 | 实测证据摘要 |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **G1** | P0 | Phase 0 HTML-First 预审门禁与可一键安装的 AI Agent Skill | 输出可跨宿主挂载的 `SKILL.md`、一键安装脚本、知识库与 4 阶段提示词模板；实板案例均具备独立 Phase 0 交互式 HTML 预审页 | 15% | **PASS** | `skills/lceda-ai-pcb-studio/SKILL.md`、`scripts/install.ps1` / `install.sh` 及 Case 0 / Case 1 / Case 2 Phase 0 交互预审 HTML 全部就绪 |
| **G2** | P0 | 原生 `lceda-pro` CLI 端到端落地多套 0-DRC 实板工程与完整制造包 | 公开真实 `.eprj3` + RS-274X Gerber + BOM + PnP + 官方原理图只读审查报告；运行 `python tools/eprj3_audit.py --case <dir> --strict` 全部 `PASS` | 20% | **PASS** | Case 0 V2（6L `70×50mm`, 95 comps, 347 vias, `G36*` GTL=20/GBL=13/G1=1/G3=6/G4=1）、Case 1（2L `60×35mm`, 71 vias）、Case 2（2L `52×45mm`, 127 vias）全部 `PASS` |
| **G3** | P0 | 原生 `.epcb2` 物理深审与 11 类确定性故障注入守卫（反循环论证） | 零依赖多区段 `.epcb2` 解析、实体外框碰撞（`COURTYARD_OVERLAP`）、IPC-2152 载流、接点向外锐角、2/4L 盘中孔、阻容穿线、内层参考面、差分偏差审计与 2D SVG；`verify_cases.py --case fault_guard` & `physics_guard` 共 11/11 故障全拦截 | 25% | **PASS** | Case 0 V2（`DRC 681 → 0` + `0` 外框碰撞）与 Case 1（`DRC 6 → 0`）自愈落盘；Case 3（5 类 CAM/三态）+ Case 5（6 类物理/机械碰撞）共 **11/11 拦截**，产出 6L/2L 2D 诊断 SVG |
| **G4** | P0 | 通用 1016-DPI Gerber PBR 光栅化 + 任意 2/4/6 层板卡一键 3D 审板台与 iBOM | `tools/gerber_to_pbr.py` 自动识别任意 `.GKO` 板框；`tools/build_3d_studio.py` 输入任意 `.eprj3` + Gerber ZIP 自动产出单文件交互 3D PBR（含 4 内电爆炸）+ iBOM + 报错飞镜 HTML 并上线 Pages | 15% | **PASS** | Case 4 实时光栅化 `2400×1400 px`；Case 0（6L 4 内电爆炸 `review_pd100w_6l.html`）+ Case 6（2L `review_matrix_v2.html` / `review_ring_v1.html` / `matrix_studio_v3.html`）全上线 Pages |
| **G5** | P0 | 双版本自动化 CI 回归、隐私零泄露与独立媒体分支规范 | GitHub Actions 在 Python 3.11 / 3.12 自动运行 `check_no_secrets.py` + 7 项测试案例 + 6L/2L 严格 CAM/物理审计；主仓与大视频分离 | 10% | **PASS** | GitHub Actions 双矩阵 CI 全绿；`check_no_secrets.py` 0 违规；`main` 分支保持轻量化，76.8s MP4 独立存于 `media` 分支 |
| **G6** | P1 | 无版权程序化配乐 1080p 演示成片与一键重渲管线 | 提供跨平台 Chrome CDP + FFmpeg + 125 BPM 纯 Python DSP 成片渲染器，并交付 76.8s 1080p 工业白棚成片 | 5% | **PASS** | `tools/render_studio_video.py` 已脱敏并内置纯 DSP 音效；`BREATH_555_Matrix_Studio_V3.mp4` 归档于 `media` 分支 |
| **G7** | P1 | **6 层高复杂旗舰板（Case 0 V2：100W USB-C PD 3.1 双向升降压智能数控电源）落地与实测** | `STM32G431CBU6`（原生 UCPD）+ `SC8815` + `INA226` 4 线开尔文 6 层板完成 Phase 0 → 3 页原理图（0 P0/0 P1）→ V2 零碰撞重排与 95 枚 0° 丝印 → 官方严格 PCB DRC 0 违例（独立重开回读）→ 6L Gerber/BOM/PnP → 6L 4 内电爆炸 3D 审板台 | 5% | **PASS** | `PD100W_SmartPower_6L` V2 官方严格 DRC **`681 → 0`（独立重开 `passed: true`）**，95 器件 / 347 过孔 / 16 实心铺铜；`eprj3_audit --expect-layers 6` 与 `physics_audit` 均 `PASS`（0 P0 / 0 实体外框碰撞 / 0 非 45° / 0 阻容穿线 / 0 内电层污染 / 3 组差分偏差 `0.100–0.122 mm`）；1016-DPI 正反面放大图核验清晰 |
| **G8** | P1 | 多厂商大模型横向实测扩展（目标 ≥ 4 家厂商）与可选实物上电实拍 | 使用统一版本与任务卡扩展验证更多大模型厂商；视周期补充实板打样通电实拍 | 5% | **UNMEASURED**（已完成 2 家） | 已完成 Google Gemini 与 OpenAI Codex 2 家实测（见 `docs/multi_model_eval.md`）；DeepSeek / Claude / Qwen 及实物上电实拍诚实保留 `UNMEASURED` |

---

## 2. 本机全量复现记录（v2.2.0 · 2026-12-26）

运行环境：Windows 11 · Python 3.12.10 · JLCEDA Pro CLI `v4.1.128.eafc08c8`

```text
$ python tools/check_no_secrets.py
[PASS] Secret & hardcoded-path hygiene scan clean (0 violations).

$ python tools/verify_cases.py --case all
[PASS] Case 0 (pd100w_6l): 70.0x50.0mm 6L .eprj3 + Gerber (G36 GTL=20/GBL=13/G1=1/G3=6/G4=1, vias=347), 95 comps, 0 P0 / 0 courtyard_overlap / 0 non45 / 0 passthrough / 0 In1-In3-In4 signal, diff/Kelvin skew (INA_SP=0.1mm, SNS1P=0.121mm, USB_DP=0.122mm), 6L 4-inner-plane 3D studio verified.
[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.
[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.
[PASS] Case 3 (fault_guard): 5/5 CAM & tri-state negative controls verified — caught empty G36* pour, missing GKO, non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing.
[PASS] Case 4 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.
[PASS] Case 5 (physics_guard): real .epcb2 IPC-2152 & geometry baselines PASS + 6/6 injected physics/courtyard faults caught (IPC-2152 undersized, inner-plane signal, outward acute trap, R-passthrough, diff-pair skew, courtyard overlap) + SVG diagnostic verified.
[PASS] Case 6 (studio_gen): live universal 3D PBR + iBOM HTML generated (..., 57 3D comps, 71 vias, verdict=PASS).

ALL 7/7 VERIFICATION CASE(S) PASSED.
```
