# 目标验收表（ACCEPTANCE）

> 参赛话题：**#嘉立创EDA AI生态热身赛**  
> 裁决原则：严格执行三态裁决 **`PASS` / `FAIL` / `UNMEASURED`**——凡缺少真实文件、实跑命令或外部复核证据的项目，一律诚实标为 `UNMEASURED`，绝不虚标 `PASS`。

## 1. 加权目标达成总览

本验收表与赛事立项目标严格 1 对 1 对齐：核心 **P0 目标权重 85%**，进阶 **P1 目标权重 15%**。

- **当前实测加权完成度：`90%`**（P0：`85% / 85%` 全部 `PASS`；P1：`5% / 15%` 已 `PASS`，余下 `10%` 诚实标为 `UNMEASURED` 待后续里程碑补齐，满足赛事 `≥ 80%` 核心验收门槛）。

| 编号 | 级别 | 验收目标 | 量化验收标准与核验命令 | 权重 | 当前状态 | 实测证据摘要 |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **G1** | P0 | Phase 0 HTML-First 预审门禁与可安装 AI Agent Skill | 输出可独立挂载的 `SKILL.md`、知识库与 4 阶段提示词模板；3 套实板均具备独立 Phase 0 交互式 HTML 预审页，核对板框、引脚序与净空 | 15% | **PASS** | `skills/lceda-ai-pcb-studio/SKILL.md` 及 3 套预审页（`BREATH_555_Grid_Preview.html` / `BREATH_555_Fresh_Preview.html` / `V2_preview.html`）全部就绪 |
| **G2** | P0 | 原生 `lceda-pro` CLI 端到端落地 ≥ 3 套 0-DRC 实板工程（覆盖 2 层与 4 层） | 公开 ≥ 3 套真实 `.eprj3` + RS-274X Gerber + BOM + PnP；覆盖 2 层与 4 层实心铺铜（含 `In1`/`In2` 完整平面），运行 `python tools/eprj3_audit.py --case <dir> --strict` 全部 `PASS` | 25% | **PASS** | Case 1（2L `60×35mm`, `G36*` Top=5/Bot=1, 71 vias）、Case 2（2L `52×45mm`, `G36*` Top=14/Bot=2, 127 vias）、Case 3（4L `96×78mm`, `G36*` Top=34/In1=1/In2=1/Bot=41, 81 vias）全部 `PASS` |
| **G3** | P0 | 异常场景处理、真实 DRC 自愈与反循环论证负对照守卫 | 既有真实工程 `DRC 6 → 0` 修复与保存-重开独立回读记录，又具备 `fault_guard` 负对照注入 ≥ 5 类故障并 100% 拦截；运行 `python tools/verify_cases.py --case fault_guard` 返回 0 | 20% | **PASS** | Case 1 修复 `J1` 槽孔/边沿冲突 `DRC 6 → 0` 且官方原理图审查 0 P0/0 P1；Case 4 注入空铜皮/缺板框/非 45° 线/2L 盘中孔/缺 BOM 触发 `UNMEASURED` 全部 5/5 拦截 |
| **G4** | P0 | 通用 1016-DPI RS-274X Gerber PBR 光栅化与交互式 3D 审板工作室 | `tools/gerber_to_pbr.py` 自动识别任意 `.GKO` 板框并导出 7 层 1016-DPI PNG；浏览器零 `npm install` 即可通过 `python tools/studio_server.py` 交互审阅白棚 Studio V3 与黑金 Cinema V2 | 15% | **PASS** | Case 5 实时光栅化输出 `2400×1400 px` 7 层贴图 + 合成预览（`drill_hits=154`）；`studio/matrix_studio_v3.html` 与 `matrix_cinema_v2.html` 已改用 CDN Three.js 零构建直开 |
| **G5** | P0 | 自动化 CI 回归、隐私零泄露与独立媒体分支规范 | GitHub Actions 在 Python 3.11 / 3.12 自动运行 `check_no_secrets.py` + `verify_cases.py` + 3 板严格审计；主分支不塞大视频，成片与封面置于 `media` 分支 | 10% | **PASS** | `.github/workflows/ci.yml` 已配置；本机 `check_no_secrets.py` 0 违规、`verify_cases.py --case all` 5/5 `PASS` |
| **G6** | P1 | 无版权程序化配乐 1080p 演示成片与一键重渲管线 | 提供可跨机运行的 Chrome CDP + FFmpeg + 125 BPM Python DSP 成片渲染器，并交付 76.8s 1080p 工业白棚成片 | 5% | **PASS** | `tools/render_studio_video.py` 已脱敏并内置纯 DSP 音效；`BREATH_555_Matrix_Studio_V3.mp4`（76.8s 1080p 30fps）归档于 `media` 分支 |
| **G7** | P1 | 多厂商大模型横向实测扩展（目标 ≥ 4 家厂商） | 使用同一版本与统一任务卡实测多家云端/本地大模型，公开脱敏运行日志与逐项得分 | 5% | **UNMEASURED**（已完成 2 家） | 已完成 Google Gemini 与 OpenAI Codex 2 家实测（见 `docs/multi_model_eval.md`）；DeepSeek / Claude / Qwen 待后续里程碑补充实测后更新 |
| **G8** | P1 | 实物打样焊接与上电呼吸波形实拍验证 | 将 Case 1 `BREATH_555_MATRIX_V2` 投板打样焊接，拍摄实板通电呼吸与 RV1 调频实拍视频并入库 | 5% | **UNMEASURED**（进行中） | 制造包 Gerber / BOM / PnP 已就绪，实物打样与实拍将在截止日前（2027-02-12）补充提交 |

---

## 2. 本机全量复现记录（2026-12-25）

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

ALL 5/5 VERIFICATION CASE(S) PASSED.
```
