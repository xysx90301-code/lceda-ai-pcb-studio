# 异常 / 故障注入与反循环论证守卫（19 类确定性负对照）

本案例专门对齐 **#嘉立创EDA AI生态热身赛** 对「条件变化或异常处理」及「防止审计器恒报 PASS（循环论证）」的核心评审要求。

## 1. 测试原理（三层负对照变异验证 · 19/19 拦截）

以已通过 0-DRC 验收的真实工程为基线，在临时隔离目录中**确定性注入 19 类真实工程故障**（8 类 CAM/BOM/JLCPCB DFM/三态 + 8 类原生 `.epcb2` 物理/外框/同层/RT-32 + 3 类改版防作弊 `BASELINE_DRIFT` / 豁免过期 / P0 回归），逐项断言审计器必须给出明确错误码与非零裁决，绝不允许虚报 `PASS`：

### A. CAM、BOM/PnP、JLCPCB DFM 与三态负对照（`verify_cases.py --case fault_guard`，8/8）

| 序号 | 注入故障类型 | 工程物理 / 制造成本风险 | 预期裁决与拦截代码 |
| :---: | :--- | :--- | :--- |
| 1 | 剥离顶层 `G36*` 实心铺铜多边形 | 铺铜未重建导出空心框，打样回来无地平面 | `FAIL` · `MISSING_SOLID_POUR` |
| 2 | 移除 `Gerber_BoardOutlineLayer.GKO` 板框层 | 板厂无法铣削成型，投板直接退单 | `FAIL` · `MISSING_REQUIRED_LAYERS` |
| 3 | 注入一条 `22.5°` 非 45° 活跃走线（`> 0.20 mm`） | 非法斜线引发间距风险与工艺退化 | `FAIL` · `NON_45_TRACE` |
| 4 | 在 2 层板 SMD 焊盘中心注入盘中孔（Via-in-Pad） | 2/4 层经济工艺漏锡、虚焊与立碑风险 | `FAIL` · `VIA_IN_PAD` |
| 5 | 构造缺少外部 BOM / PnP CSV 的半完整工程 | 防止仅凭单一文件自洽误判可贴片 | `UNMEASURED`（严格三态裁决） |
| 6 | BOM 与 PickAndPlace 位号错配（PnP 缺失 `U1`） | 贴片厂漏贴关键芯片导致废板 | `FAIL` · `BOM_PNP_MISMATCH` |
| 7 | 同一立创 C 编号映射到冲突阻值 / MPN 规格 | 配单与贴片物料错装烧板 | `FAIL` · `C_CODE_SPEC_CONFLICT` |
| 8 | 2 层板 `<0.30 mm` 过孔且板框 `125×80 mm > 100 mm` | 触发嘉立创钻孔加价与超出免费打样尺寸 | `free_prototype_local_eligible=False` · `VIA_DRILL_SURCHARGE_RISK` + `ECONOMY_BOARD_OVERSIZED` |

### B. 原生 `.epcb2` 物理、外框、同层与 RT-32 负对照（`verify_cases.py --case physics_guard`，8/8）

| 序号 | 注入故障类型 | 工程物理风险 | 预期裁决与拦截代码 |
| :---: | :--- | :--- | :--- |
| 9 | 3.0 A 电源总线使用 0.20 mm 细走线 | 超过 IPC-2221 载流上限导致烧断与过热 | `FAIL` · `IPC2152_AMPACITY_UNDERSIZED` |
| 10 | 在 4/6 层内电参考面（In1）注入高速信号走线 | 割裂完整回流地平面，引发严重 EMI | `FAIL` · `INNER_PLANE_SIGNAL_TRACE` |
| 11 | 注入 45° 接点向外锐角走线分支 | 蚀刻液滞留形成酸蚀陷阱（Acid Trap） | `P1` · `OUTWARD_ACUTE_ANGLE` |
| 12 | 注入同层异网走线穿过 0603 电阻两焊盘之间 | 阻容腹下穿线引起桥连与维修短路风险 | `P1` · `COMPONENT_PASSTHROUGH` |
| 13 | 注入 3.0 mm 长度偏差的 USB 差分对 | 差分时序偏移导致高速通信眼图恶化 | `P1` · `DIFF_PAIR_SKEW` |
| 14 | 注入同层器件实体外框碰撞（Layer 48 实体重叠） | 即使官方 DRC 报 0，实物装机也会机械干涉 | `FAIL` · `COURTYARD_OVERLAP` |
| 15 | 差分/开尔文对分布在异层（`USB_DP` L1 vs `USB_DM` L2） | 参考平面与传播时延失配破坏共模抑制 | `FAIL` · `SPLIT_GROUP_LAYER` |
| 16 | RT-32 未切开 T 分支（分支端点落入主干线段内部） | 拓扑断点/酸蚀角与后续改线失联风险 | `P1` · `UNSPLIT_T_JUNCTION` |

### C. 语义 `.epcb2` 改版 Diff、防作弊与可审计豁免负对照（`verify_cases.py --case diff_guard`，3/3）

| 序号 | 注入故障类型 | 工程防作弊 / 改版回归风险 | 预期裁决与拦截代码 |
| :---: | :--- | :--- | :--- |
| 17 | 候选版本静默删除 1 颗器件以“消除”冲突 | 拦截 AI 删件假修复（Baseline Drift） | `FAIL` · `BASELINE_DRIFT_COMPONENT_REMOVED` |
| 18 | 候选版本静默删除 `USB_DP` 网络（对比过期豁免 vs 有效可审计豁免） | 过期豁免拒签，仅含 `reason/owner/expires` 的有效豁免可放行 | `FAIL` · `BASELINE_DRIFT_NET_REMOVED`（有效豁免后 `PASS`） |
| 19 | 候选版本新引入 1 处同层外框碰撞（P0 物理回归） | 防止改版修复旧问题时引入新阻断缺陷 | `FAIL` · `PHYSICS_P0_REGRESSION`（`COURTYARD_OVERLAP`） |

## 2. 一键复现命令

```bash
python tools/verify_cases.py --case fault_guard
python tools/verify_cases.py --case physics_guard
python tools/verify_cases.py --case diff_guard
```
