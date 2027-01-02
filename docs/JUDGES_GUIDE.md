# 评委 3 分钟快速复核指南（Judges Verification Guide）

> 参赛话题：**#嘉立创EDA AI生态热身赛** · 赛道：**AI Agent 赛道** · 版本：**v2.5.0**  
> 本指南提供**零环境折腾、3 分钟内可独立复跑**的核验路径，所有结论均严格遵守 `PASS / FAIL / UNMEASURED` 三态纪律，绝不虚标未实测项。

---

## 第 1 分钟：免安装在线可视化核验（GitHub Pages + 实拍成片）

1. **打开 6 层旗舰板 3D 爆炸审板台**：[review_pd100w_6l.html](https://xysx90301-code.github.io/lceda-ai-pcb-studio/studio/review_pd100w_6l.html)
   - 拉动底部 **「层爆炸」滑块至 80%**，直观透视真实 RS-274X Gerber 渲染的 6 层叠层（L1 功率岛 / In1 完整 PGND / In2 高速与开尔文 / In3 六分区电源 / In4 完整 GND / L6 底层控制面）。
   - 右侧 **「物理审计」** 页签：查看 `0 P0 / 0 P1 / 0 外框碰撞 / 0 锐角 / 0 非 45° / 0 内电污染` 结论，以及新增的 **JLCPCB 经济工艺预检卡**（清晰区分本地已验项与结账页 `UNMEASURED` 项）。
   - 右侧 **「交互 iBOM」** 页签：在搜索框输入立创 C 编号（例如 `C529356` 或 `C429908`）或位号，点击条目即 **3D 飞镜精确定位**到对应器件并支持焊接进度打卡。
2. **观看 72 秒 6 层旗舰实拍演示视频**：[抖音 1080p 在线播放](https://www.douyin.com/video/7724743690270281014)（原理图 → 双面布局 → 6 层 1,014 走线与 614 泪滴 → 官方严格 DRC `全部 (0)` → 原生 3D → 套件 3D 爆炸审板台）。

---

## 第 2 分钟：一条命令离线跑通全部 9 项测试与 19 类负对照

无需安装嘉立创桌面端、无需 Node/Webpack、无需 API Key，任意 Python 3.11+ 环境 15 秒完成全量离线复现：

```bash
git clone https://github.com/xysx90301-code/lceda-ai-pcb-studio.git
cd lceda-ai-pcb-studio
pip install -r requirements.txt

# 1. 隐私、密钥与本机绝对路径零泄露扫描（预期 0 违规）
python tools/check_no_secrets.py

# 2. 全量 9 大自动化案例 + 19 类确定性负对照（预期 ALL 9/9 PASSED）
python tools/verify_cases.py --case all
```

### 重点关注三组反循环论证断言

- **Case 3 (`fault_guard`, 8/8)**：剥离 `G36*` 空铺铜、缺 `.GKO`、非 45° 线、2L 盘中孔、缺 BOM 强制 `UNMEASURED`、BOM↔PnP 错配、同 C 码规格冲突、2L `<0.30mm` 过孔加价与 `>100mm` 超板框。
- **Case 5 (`physics_guard`, 8/8)**：载流不足、内电层信号污染、向外锐角酸蚀陷阱、阻容穿线、差分超偏、实体外框碰撞 `COURTYARD_OVERLAP`、差分异层 `SPLIT_GROUP_LAYER`、RT-32 未切开 T 分支 `UNSPLIT_T_JUNCTION`。
- **Case 7 (`diff_guard`, 3/3)**：语义改版指纹比对 + 防 AI 静默删件假修复（`BASELINE_DRIFT_COMPONENT_REMOVED`）、静默删网（`BASELINE_DRIFT_NET_REMOVED` + 过期豁免拦截 vs 合规可审计豁免放行）、新引入 P0 碰撞回归（`PHYSICS_P0_REGRESSION`）。

---

## 第 3 分钟：验证零依赖只读 MCP Server、语义 Diff 与诚实边界

```bash
# 1. 验证语义 .epcb2 改版 Diff 与防作弊门禁
python tools/eprj3_diff.py \
  --base cases/00_pd100w_smartpower_6l/project/pcb/PCB1.epcb2 \
  --head cases/00_pd100w_smartpower_6l/project/pcb/PCB1.epcb2 \
  --fail-on-drift --fail-on-regression

# 2. 验证纯标准库只读 MCP stdio 服务（已内置于 Case 8 自动拉起子进程实测 5 个只读工具）
python tools/verify_cases.py --case mcp_stdio

# 3. 验证 6 层旗舰板严格 CAM + JLCPCB 经济工艺 + 原生 .epcb2 物理审计
python tools/eprj3_audit.py --case cases/00_pd100w_smartpower_6l --expect-layers 6 --strict
python tools/physics_audit.py --case cases/00_pd100w_smartpower_6l --strict
```

### 评委核验文档与诚实 `UNMEASURED` 边界索引

| 核验维度 | 文档入口 | 实测结论 / 诚实边界 |
| :--- | :--- | :--- |
| 加权验收表 | [ACCEPTANCE.md](../ACCEPTANCE.md) | 实测完成度 **95%**（P0 `85%/85%` 全绿，P1 `10%/15%` 已达，G8 其余模型扩展与实物上电实测诚实标 `UNMEASURED`） |
| 双模型交叉复核 | [docs/review_v2_2.md](review_v2_2.md) · [docs/multi_model_eval.md](multi_model_eval.md) | 完整记录 Google Gemini（Antigravity）+ OpenAI Codex 在 6L V7 上的真实找错与修复闭环 |
| 工程局限声明 | [docs/limitations.md](limitations.md) | 明确列出 5 A 整路径实测温升、U1.49 7 处盘中孔树脂塞孔确认、结账页板厚/铜厚/沉金面积等 `UNMEASURED` 项 |
| GitHub Actions CI | [.github/workflows/ci.yml](../.github/workflows/ci.yml) | Python 3.11 / 3.12 双矩阵每次 push 自动复跑 9/9 测试、19/19 负对照与 6L/2L 严格审计 |
