# 多厂商大模型兼容性实测矩阵（Multi-Model Evaluation）

> 遵循 **#嘉立创EDA AI生态热身赛** 官方计数规则：使用同一作品规范与同一组测试任务验证不同模型厂商；**仅统计实测通过的厂商，未实测厂商一律如实标注 `UNMEASURED`**。

## 1. 实测兼容总表（截至 2026-12-26）

| 厂商 | 模型名称与版本 | 接入宿主 | 实测任务范围 | 自动化复核结果 | 状态 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **Google** | Gemini（Gemini Neon / Antigravity） | Google Antigravity | Case 0（6 层 `PD100W_SmartPower_6L` 全流程 0-DRC + V2 零碰撞规整布局与统一丝印）、Case 1（`BREATH_555_MATRIX_V2` DRC `6→0` + Studio V3）、Case 2（`BREATH_555_V1`）、Case 3–6 工具链与物理/故障守卫 | 真实 6L + 2L `.eprj3` + Gerber + 物理深审全部 `PASS`；官方原理图审查 0 P0/0 P1；7/7 自动化验收集与 11/11 故障守卫 `PASS` | **PASS** |
| **OpenAI** | Codex（GPT-6.3） | OpenAI Codex CLI / IDE | Case 1 Matrix Phase 0 HTML 交互预审（`BREATH_555_Grid_Preview.html`）、矩阵板初版布局迭代与离线验板脚本兼容验证 | Phase 0 HTML 预审与离线验证链路实测通过；`skills/lceda-ai-pcb-studio/SKILL.md` 与 `AGENTS.md` 双端同步无语法差异 | **PASS**（Phase 0 与离线验证通过；全自动 CLI 终版由 Gemini 完成，后续将补跑完整单端端到端复测） |
| **Anthropic** | Claude（待指定版本） | Claude Code | 同套 Case 1–5 标准任务卡 | 尚未在本机跑完端到端实测 | **UNMEASURED** |
| **DeepSeek** | DeepSeek-V3 / R1（待指定版本） | OpenAI-Compatible API / Agent | 同套 Case 1–5 标准任务卡 | 尚未在本机跑完端到端实测 | **UNMEASURED** |
| **Alibaba Qwen** | Qwen-Coder / Qwen3（待指定版本） | OpenAI-Compatible API / Agent | 同套 Case 1–5 标准任务卡 | 尚未在本机跑完端到端实测 | **UNMEASURED** |

---

## 2. 统一可复现多模型评测协议（供后续补测与社区复现）

为确保不同模型厂商在完全公平的条件下对比，所有新增厂商测试须执行以下统一步骤并提交日志：

1. **挂载同一 Skill**：加载本仓库 `skills/lceda-ai-pcb-studio/SKILL.md` 及 `references/`。
2. **输入同一任务提示词**：发送 `skills/lceda-ai-pcb-studio/references/prompt_templates.md` 中的标准模板 A → B → C（或官方 CLI 练习题：「做一块锂电池供电的 555 呼吸灯板，要能 Type-C 充电」）。
3. **运行同一组确定性门禁**：

```bash
python tools/eprj3_audit.py --case <your_generated_case_dir> --strict
python tools/verify_cases.py --case fault_guard
python tools/gerber_to_pbr.py --gerber <your_gerber.zip> --out tmp/model_pbr_check --preview
```

4. **记录真实字段**：在表中登记「厂商名称 / 确切模型版本号 / 宿主平台 / 命令输出原文 / 失败与修复次数 / Gerber SHA-256」，通过全部门禁后方可记为 `PASS`。


## 2026-12-27 Codex + Antigravity 双模型交叉实测（v2.2.0 → v2.3.0）

- **OpenAI Codex 独立复核与 V6r/V7 深化**：以 `3622ae1` 为基线，完成全仓工具链代码审计（修正 R 格式板框、多轮廓 Gerber 空洞光栅、3D 包络双旋转、XSS 转义与 Actions v6）、两套独立第三方 Skill 交叉体检（见 [`review_v2_2.md`](review_v2_2.md)），并对照南芯 `SC8815` 官方手册在 Case 0 6 层板上揪出 `SC_VDRV` 无直流来源、`C18.2` 回流地与 `R8/R9` 阻值缺陷，同时将晶振 `Y1`、去耦 `C18/C19`、反馈 `R11/R12` 移近芯片并加粗功率/驱动线。
- **Google Gemini（Antigravity）接棒 V7 闭环与验收**：修复 V7 遗留的最后 4 处几何净距/45° 角问题，经嘉立创 EDA 专业版 `v4.1.128` CLI 完成 16 块铺铜重建、独立重开官方严格 PCB DRC = 0（8 组全 0）、3 页原理图官方审查 0 P0 / 0 P1、322 有效连接引脚 0 差异交叉校验、1016-DPI 正反面放大图目检与 7/7 自动化回归（Case 0 V7 达成 `0 P0 / 0 P1`、`292` 过孔、`614` 原生泪滴、`0.001–0.004 mm` 差分偏差，Gerber SHA-256 `86FADF20...ADE9D9F5`）。
- **诚实边界**：其余厂商模型（Anthropic / DeepSeek / Qwen）与实物样机上电温升仍诚实标注为 `UNMEASURED`。
