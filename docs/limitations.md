# 现有局限性与工程边界声明（Limitations）

为确保评审透明、杜绝夸大宣传，以下列出本仓库截至 **2026-12-26（v2.2.0）** 的已知工程边界与尚未验证项：

1. **实物打样上电实测仍为 `UNMEASURED`**：当前 3 套公开实板工程——**Case 0 6 层 70×50mm 100W USB-C PD 3.1 智能数控电源（V2 零碰撞重排版）**（95 器件 / 347 过孔 / 4 内电层 / 官方严格 DRC `681→0` / `0` 器件外框碰撞 / 95 颗 0° 统一丝印）、**Case 1 2 层 60×35mm 矩阵板**（DRC `6→0`）与 **Case 2 2 层 52×45mm 环形板**——均已完成官方严格 DRC 0 违例（含保存关闭独立重开二次回读）、实心铺铜 `G36*` 复核、原生 `.epcb2` 物理深审及完整 Gerber / BOM / PnP / 3D 审板台交付；但 **100W 满载温升与实物打样通电实拍**尚未执行，诚实标注为 `UNMEASURED`（计划在截止日 2027-02-12 前视周期补充）。
2. **多模型兼容矩阵目前仅覆盖 2 家厂商**：当前已完成 Google Gemini 与 OpenAI Codex 的实际任务验证（详见 `docs/multi_model_eval.md`）；Anthropic、DeepSeek、Qwen 等厂商尚未完成本机端到端实测，均如实标注为 `UNMEASURED`。
3. **Case 0 6 层板的非阻断 P1 提示与 6 层工艺豁免**：
   - V2 重排后，`physics_audit.py` 检出 **`0` 处 P0 阻断项、`0` 处机械外框碰撞（`COURTYARD_OVERLAP`）与 `0` 处丝印碰撞**，仅保留 **9 处非阻断 `P1` 级 45° T 型分支接点向外锐角提醒**（较 V1 的 16 处进一步收敛，已在 `studio/review_pd100w_6l.html` 与 `docs/images/pd100w_6l_physics_diag.svg` 中逐一标定，支持 3D 飞镜复核）；
   - `U1 (STM32G431)` 与 `U2 (SC8815)` 底部中心散热焊盘内的 8 颗散热地孔属于 6 层板常规盘中散热过孔，嘉立创 6 层板免费标配树脂塞孔+电镀盖帽工艺，审计器按层数自动豁免 2/4 层盘中孔阻断项。
4. **高密器件封装固有极限间距**：Case 0 中 `U2`（QFN-32，0.40 mm 间距）、`U1`（UFQFPN-48，0.50 mm 间距）及 Case 1 中 `J1`（Type-C 16P）的引脚中心距受器件封装本身决定，满足嘉立创制板工艺（官方严格 DRC 0 报错），贴装建议使用 SMT 贴片或钢网+热风枪。
5. **原理图审查低风险启发式提示**：Case 0 与 Case 1 的官方只读原理图审查报告均实测 **0 P0 / 0 P1**；仅保留若干低风险 P2/P3 启发式命名或未用引脚提示（如 Case 1 中 `U4.7` DISCH 引脚在 50% 占空比三角波电路中按设计悬空、`BAT_N` 命名被误判为差分负端）。
6. **CLI 实机运行依赖桌面端**：`tools/verify_cases.py`、`tools/eprj3_audit.py`、`tools/physics_audit.py` 与 `tools/build_3d_studio.py` 支持在无 EDA 环境的 Linux/macOS/Windows CI 上 100% 离线复现；若需重新修改 `.eprj3` 并调用官方实时 DRC 或导出新 Gerber，则需在本机安装嘉立创 EDA 专业版 `v4.1.128+`。
7. **视频重渲与音频差异说明**：`media` 分支中已归档的 `BREATH_555_Matrix_Studio_V3.mp4` 包含实录微距音效叠层；开源主仓中的 `tools/render_studio_video.py` 为避免任何第三方音频素材版权风险，已将全部背景乐与交互音效替换为 **100% 纯 Python DSP 实时合成**，重渲结果在视觉帧与 125 BPM 音乐骨架上保持一致。
