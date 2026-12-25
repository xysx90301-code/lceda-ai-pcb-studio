# 现有局限性与工程边界声明（Limitations）

为确保评审透明、杜绝夸大宣传，以下列出本仓库截至 **2026-12-25** 的已知工程边界与尚未验证项：

1. **高复杂 6 层旗舰板（Case 0）与实板打样通电正在推进**：当前基线工程（Case 1–2）均已通过官方严格 DRC 0 错误、实心铺铜 `G36*` 复核及完整 Gerber/BOM/PnP 导出；6 层 100W USB-C PD 双向升降压智能数控电源（Case 0）及实板打样上电实测目前处于 `UNMEASURED` 状态，计划在提交截止日（2027-02-12）前完成落地与补充验证。
2. **多模型兼容矩阵目前仅覆盖 2 家厂商**：当前已完成 Google Gemini 与 OpenAI Codex 的实际任务验证（详见 `docs/multi_model_eval.md`）；Anthropic、DeepSeek、Qwen 等厂商尚未完成本机端到端实测，均如实标注为 `UNMEASURED`。
3. **高密器件封装固有极限间距**：Case 1 中 `J1`（Type-C 16P，0.20 mm）、`U3`（SOT-23-5，0.35 mm）、`SW1`（0.45 mm）的引脚中心距受器件封装本身决定，满足嘉立创制板工艺（官方严格 DRC 0 报错），手工焊接建议使用钢网与热风枪。
4. **原理图审查低风险启发式提示**：`BREATH_555_Matrix_V2_Schematic_Review.html` 实测 **0 P0 / 0 P1**；仅保留 2 条低风险 P2（`U4.7` DISCH 引脚在 50% 占空比三角波呼吸电路中按设计悬空；`BAT_N` 命名被启发式规则误判为差分对负端）及若干 P3 物料值标注提示。
5. **CLI 实机运行依赖桌面端**：`tools/verify_cases.py`、`tools/eprj3_audit.py` 与 `tools/gerber_to_pbr.py` 支持在无 EDA 环境的 Linux/macOS/Windows CI 上 100% 离线复现；若需重新修改 `.eprj3` 并调用官方实时 DRC 或导出新 Gerber，则需在本机安装嘉立创 EDA 专业版 `v4.1.128+`。
6. **视频重渲与音频差异说明**：`media` 分支中已归档的 `BREATH_555_Matrix_Studio_V3.mp4` 包含实录微距音效叠层；开源主仓中的 `tools/render_studio_video.py` 为避免任何第三方音频素材版权风险，已将全部背景乐与交互音效替换为 **100% 纯 Python DSP 实时合成**，重渲结果在视觉帧与 125 BPM 音乐骨架上保持一致，微距点击质感为纯 DSP 合成版本。
