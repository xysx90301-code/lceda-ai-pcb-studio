# 目标验收表（ACCEPTANCE）

> 参赛话题：**#嘉立创EDA AI生态热身赛**  
> 裁决原则：严格执行三态裁决 **`PASS` / `FAIL` / `UNMEASURED`**——凡缺少真实文件、实跑命令或外部复核证据的项目，一律诚实标为 `UNMEASURED`，绝不虚标 `PASS`。

## 1. 加权目标达成总览（v2.5.0 · 6 层 V7 全零缺陷 · 19 类负对照 · 只读 MCP stdio + 语义 Diff 版）

本验收表与赛事立项目标严格 1 对 1 对齐：核心 **P0 目标权重 85%**，进阶 **P1 目标权重 15%**。

- **当前实测加权完成度：`95%`**（P0：`85% / 85%` 全部 `PASS`；P1：`10% / 15%` 已 `PASS`（含 G6 视频重渲管线 + G7 6 层 100W PD 3.1 旗舰板 V7 落地），余下 `5%`（G8 其余模型厂商扩展与实物打样上电实测）诚实标为 `UNMEASURED`，远超赛事 `≥ 80%` 核心验收门槛）。

| 编号 | 级别 | 验收目标 | 量化验收标准与核验命令 | 权重 | 当前状态 | 实测证据摘要 |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **G1** | P0 | Phase 0 HTML-First 预审门禁与可一键安装的 AI Agent Skill | 输出可跨宿主挂载的 `SKILL.md`、一键安装脚本、知识库与 4 阶段提示词模板；实板案例均具备独立 Phase 0 交互式 HTML 预审页 | 15% | **PASS** | `skills/lceda-ai-pcb-studio/SKILL.md`、`scripts/install.ps1` / `install.sh` 及 Case 0 / Case 1 / Case 2 Phase 0 交互预审 HTML 全部就绪 |
| **G2** | P0 | 原生 `lceda-pro` CLI 端到端落地多套 0-DRC 实板工程与完整制造包 | 公开真实 `.eprj3` + RS-274X Gerber + BOM + PnP + 官方原理图只读审查报告；运行 `python tools/eprj3_audit.py --case <dir> --strict` 全部 `PASS` | 20% | **PASS** | Case 0 V7（6L `70×50mm`, 95 comps, 292 vias, 614 teardrops, `G36*` GTL=158/GBL=354/G1=1/G3=6/G4=1）、Case 1（2L `60×35mm`, 71 vias）、Case 2（2L `52×45mm`, 127 vias）全部 `PASS` |
| **G3** | P0 | 原生 `.epcb2` 物理深审、BOM/PnP/DFM 三向对账、语义改版防作弊与 19 类确定性负对照守卫（反循环论证） | 零依赖多区段 `.epcb2` 解析、实体外框碰撞（`COURTYARD_OVERLAP`）、BOM↔PnP 位号与同立创 C 码规格冲突、JLCPCB 经济钻孔/`G85` 槽孔/板框预检、差分同组同层、RT-32 未切开 T 分支、语义 Diff + `BASELINE_DRIFT` 防作弊与可审计豁免、5 工具纯标准库只读 MCP stdio；`verify_cases.py --case all` 9/9 PASS（19/19 故障全拦截） | 25% | **PASS** | Case 0 V7（`DRC 681 → 0` + **`0 P0 / 0 P1 / 0 外框碰撞 / 0 同组异层 / 0 RT-32 未切开 T / 60/60 规范网名 / BOM 95↔PnP 95 0 C 码冲突 / JLCPCB 本地项合规`**）与 Case 1（`DRC 6 → 0`）自愈落盘；Case 3（8 类）+ Case 5（8 类）+ Case 7（3 类 `BASELINE_DRIFT`/豁免/回归）共 **19/19 拦截**，Case 8 实测 5 工具只读 MCP stdio 全通 |
| **G4** | P0 | 通用 1016-DPI Gerber PBR 光栅化 + 任意 2/4/6 层板卡一键 3D 审板台与立创 C 码 iBOM | `tools/gerber_to_pbr.py` 自动识别任意 `.GKO` 板框并支持多轮廓空洞填充；`tools/build_3d_studio.py` 输入任意 `.eprj3` + Gerber ZIP 自动产出单文件交互 3D PBR（含 4 内电爆炸）+ 立创 `Cxxxx` 速搜 iBOM + JLCPCB 预检卡 + 报错飞镜 HTML 并上线 Pages | 15% | **PASS** | Case 4 实时光栅化 `2400×1400 px`；Case 0（6L V7 4 内电爆炸 `review_pd100w_6l.html`，95/95 器件标齐立创 C 码）+ Case 6（2L `review_matrix_v2.html` / `review_ring_v1.html` / `matrix_studio_v3.html`）全上线 Pages |
| **G5** | P0 | 双版本自动化 CI 回归、隐私零泄露与独立媒体分支规范 | GitHub Actions（Actions v6）在 Python 3.11 / 3.12 自动运行 `check_no_secrets.py` + 9 项测试案例（含 MCP stdio 与语义 Diff）+ 6L/2L 严格 CAM/物理/防作弊审计；主仓与大视频分离 | 10% | **PASS** | GitHub Actions 双矩阵 CI 全绿；`check_no_secrets.py` 0 违规；`main` 分支保持轻量化，76.8s MP4 独立存于 `media` 分支 |
| **G6** | P1 | 无版权程序化配乐 1080p 演示成片与一键重渲管线 | 提供跨平台 Chrome CDP + FFmpeg + 纯 Python DSP 成片渲染器，并交付 1080p 旗舰演示成片 | 5% | **PASS** | 72s 6 层 100W 旗舰实拍演示成片已上线 [抖音](https://www.douyin.com/video/7724743690270281014)；`tools/render_studio_video.py` 已脱敏并内置纯 DSP 音效，`BREATH_555_Matrix_Studio_V3.mp4` 归档于 `media` 分支 |
| **G7** | P1 | **6 层高复杂旗舰板（Case 0 V7：100W USB-C PD 3.1 双向升降压智能数控电源）双模型交叉审计落地** | `STM32G431CBU6` + `SC8815`（`VCC` 直供 `VDRV`）+ `INA226` 6 层板完成 3 页原理图（0 P0/0 P1、322 脚 0 差异）→ V7 贴芯晶振/去耦/反馈布局 + 614 泪滴 + 功率走廊加粗 → 独立重开官方严格 PCB DRC 0 违例 → 6L Gerber/BOM/PnP → 6L 4 内电爆炸 3D 审板台 | 5% | **PASS** | `PD100W_SmartPower_6L` V7 官方严格 DRC **`681 → 0`（独立重开 `passed: true`）**，95 器件 / 292 过孔 / 1,014 走线 / 614 泪滴 / 16 实心铺铜；`eprj3_audit --expect-layers 6` 与 `physics_audit` 均 `PASS`（**`0 P0 / 0 P1 / 0 外框碰撞 / 0 锐角 / 0 非 45° / 0 阻容穿线 / 0 内电污染` / 3 组差分偏差 `0.001–0.004 mm`**） |
| **G8** | P1 | 多厂商大模型横向实测扩展（目标 ≥ 4 家厂商）与可选实物上电实拍 | 使用统一版本与任务卡扩展验证更多大模型厂商；视周期补充实板打样通电实拍 | 5% | **UNMEASURED**（已完成 2 家深度交叉实测） | 已完成 Google Gemini（Antigravity）与 OpenAI Codex 2 家深度双向实测（见 `docs/multi_model_eval.md` 与 `docs/review_v2_2.md`）；DeepSeek / Claude / Qwen 及实物上电实拍诚实保留 `UNMEASURED` |

---

## 2. 本机全量复现记录（v2.5.0 · 2027-01-02）

运行环境：Windows 11 · Python 3.12.10 · JLCEDA Pro CLI `v4.1.128.eafc08c8`

```text
$ python tools/check_no_secrets.py
[PASS] Secret & hardcoded-path hygiene scan clean (0 violations).

$ python tools/verify_cases.py --case all
[PASS] Case 0 (pd100w_6l): 70.0x50.0mm 6L V7 .eprj3 + Gerber (G36 GTL=158/GBL=354/G1=1/G3=6/G4=1, vias=292, teardrops=614), 95 comps (BOM=95/PnP=95, 0 C-code conflicts), 0 P0 / 0 P1 / 0 courtyard / 0 split-layer / 0 unsplit-T / 0 net-naming / 0 acute, diff/Kelvin skew (INA_SP=0.001mm, SNS1P=0.001mm, USB_DP=0.004mm), 6L 4-inner-plane 3D studio verified.
[PASS] Case 1 (matrix_v2): 60.0x35.0mm 2L .eprj3 + Gerber (G36 Top=5/Bot=1, vias=71), DRC 6->0 (passed), 57 comps, matrix_pitch=[4.8, 4.8, 4.8]mm, via_in_pad=0, non45=0, 7x 2400x1400 PBR textures.
[PASS] Case 2 (ring_v1): 52.0x45.0mm 2L .eprj3 + Gerber (G36 Top=14/Bot=2, vias=127), BOM (29 rows) & PnP (57 rows) + Phase 0 HTML verified.
[PASS] Case 3 (fault_guard): 8/8 CAM, BOM/PnP, JLCPCB DFM & tri-state negative controls verified — caught empty G36* pour, missing GKO, non-45° trace, 2L Via-in-Pad, tri-state UNMEASURED gate, BOM/PnP mismatch, same-C-code spec conflict, and 2L drill/oversize surcharge.
[PASS] Case 4 (gerber_pbr): live 1016-DPI rasterization succeeded -> 2400x1400 px, 7 PBR masks + composite preview, drill_hits=154.
[PASS] Case 5 (physics_guard): real .epcb2 IPC-2152 & geometry baselines PASS + 8/8 injected physics faults caught (IPC-2152 undersized, inner-plane signal, outward acute trap, R-passthrough, diff-pair skew, courtyard overlap, split-group layer, RT-32 unsplit-T) + SVG verified.
[PASS] Case 6 (studio_gen): live universal 3D PBR + LCSC iBOM + DFM HTML generated (161.3 KB, 57 3D comps, 52 LCSC C-codes, 71 vias, verdict=PASS).
[PASS] Case 7 (diff_guard): semantic .epcb2 fingerprint (2C34E264F547) + 3/3 revision guards verified (BASELINE_DRIFT component/net block, expired vs valid auditable waiver, P0 physics regression).
[PASS] Case 8 (mcp_stdio): live JSON-RPC 2.0 MCP stdio server verified (5 read-only tools: audit_board_case, audit_epcb2_physics, check_jlcpcb_dfm_cost, diff_epcb2_revisions, generate_3d_review_studio; live 6L audit, 2L JLCPCB DFM & self-diff PASS).

ALL 9/9 VERIFICATION CASE(S) PASSED.
```

> 交接复核与边界详见 [`docs/review_v2_2.md`](docs/review_v2_2.md) 与 [`docs/limitations.md`](docs/limitations.md)：整条电源路径 5 A 实载流、样机温升、U1.49 7 处盘中孔填孔工艺确认及器件耐压降额实测均诚实标为 `UNMEASURED`；3D 审板页加载 Three.js 需要访问 jsDelivr。
