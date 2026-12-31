# 参与贡献指南

欢迎一起完善 **嘉立创 EDA AI 工程绘板与 3D 物理审板套件（LCEDA AI PCB Studio）**！无论你是硬件工程师、画板爱好者还是 AI 开发者，都非常欢迎提 Issue 或 PR。

## 你可以参与的方向

- **反馈误报 / 漏报或 Bug**：在你的 2/4/6 层嘉立创 `.eprj3` 工程上跑完 `physics_audit.py`、`eprj3_audit.py` 或 `build_3d_studio.py` 后，遇到任何异常欢迎直接提 Issue。
- **补充新的确定性体检规则**：例如更多封装外框解析、电源压降、丝印避让或制造 DFM 规则（每新增一条规则，建议在 `tools/verify_cases.py` 补一个对应的故障注入负对照测试）。
- **分享开源测试板或打磨 Skill**：欢迎贡献开源可复现的嘉立创 `.eprj3` 案例，或优化 `skills/lceda-ai-pcb-studio/` 中的工程规范。

## 提交 PR 前本地一键自检

```bash
pip install -r requirements.txt
python tools/check_no_secrets.py
python tools/verify_cases.py --case all
```

确保全部 7 项测试（含 15/15 负对照）与隐私扫描均为 0 违规通过。

## 工程底线

1. 保持零 Node 构建依赖，工具脚本尽量仅依赖 Python 标准库 + Pillow / NumPy。
2. 坚持诚实三态裁决（`PASS / FAIL / UNMEASURED`），缺少输入证据时绝不假绿灯。
3. 严禁提交任何本机绝对路径、API 密钥或未授权的第三方商业板卡工程。
