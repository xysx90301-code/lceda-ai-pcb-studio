# Case 4：异常 / 故障注入与反循环论证守卫（11 类确定性负对照）

本案例专门对齐 **#嘉立创EDA AI生态热身赛** 对「条件变化或异常处理」及「防止审计器恒报 PASS（循环论证）」的核心评审要求。

## 1. 测试原理（双层负对照变异验证 · 11/11 拦截）

以已通过 0-DRC 验收的真实工程为基线，在临时隔离目录中**确定性注入 11 类真实工程故障**（5 类 CAM/三态 + 6 类原生 `.epcb2` 物理与机械干涉故障），逐项断言审计器必须给出明确错误码与非零裁决，绝不允许虚报 `PASS`：

### A. CAM 与三态负对照（`verify_cases.py --case fault_guard`，5/5）

| 序号 | 注入故障类型 | 工程物理风险 | 预期裁决与拦截代码 |
| :---: | :--- | :--- | :--- |
| 1 | 剥离顶层 `G36*` 实心铺铜多边形 | 铺铜未重建导出空心框，打样回来无地平面 | `FAIL` · `MISSING_SOLID_POUR` |
| 2 | 移除 `Gerber_BoardOutlineLayer.GKO` 板框层 | 板厂无法铣削成型，投板直接退单 | `FAIL` · `MISSING_REQUIRED_LAYERS` |
| 3 | 注入一条 `22.5°` 非 45° 活跃走线（`> 0.20 mm`） | 非法斜线引发间距风险与工艺退化 | `FAIL` · `NON_45_TRACE`（含坐标与角度） |
| 4 | 在 2 层板 SMD 焊盘中心注入盘中孔（Via-in-Pad） | 2/4 层经济工艺漏锡、虚焊与立碑风险 | `FAIL` · `VIA_IN_PAD`（含位号与过孔坐标） |
| 5 | 构造缺少外部 BOM / PnP CSV 的半完整工程 | 防止仅凭单一文件自洽误判可贴片 | `UNMEASURED`（严格三态裁决，禁止虚报 `PASS`） |

### B. 原生 `.epcb2` 物理与机械干涉负对照（`verify_cases.py --case physics_guard`，6/6）

| 序号 | 注入故障类型 | 工程物理风险 | 预期裁决与拦截代码 |
| :---: | :--- | :--- | :--- |
| 6 | 3.0 A 电源总线使用 0.20 mm 细走线 | 超过 IPC-2152 载流上限导致烧断与过热 | `FAIL` · `IPC2152_AMPACITY_UNDERSIZED` |
| 7 | 在 4/6 层内电参考面（In1）注入高速信号走线 | 割裂完整回流地平面，引发严重 EMI | `FAIL` · `INNER_PLANE_SIGNAL_TRACE` |
| 8 | 注入 45° 接点向外锐角走线分支 | 蚀刻液滞留形成酸蚀陷阱（Acid Trap） | `P1` · `OUTWARD_ACUTE_ANGLE` |
| 9 | 注入同层异网走线穿过 0603 电阻两焊盘之间 | 阻容腹下穿线引起桥连与维修短路风险 | `P0/P1` · `COMPONENT_PASSTHROUGH` |
| 10 | 注入 3.0 mm 长度偏差的 USB 差分对 | 差分时序偏移导致高速通信眼图恶化 | `P1` · `DIFF_PAIR_SKEW` |
| 11 | 注入同层器件实体外框碰撞（如 TVS 撞入编码器外壳） | 即使官方 DRC 报 0，实物装机也会机械干涉/短路 | `FAIL` · `COURTYARD_OVERLAP`（P0 阻断） |

## 2. 一键复现命令

```bash
python tools/verify_cases.py --case fault_guard
python tools/verify_cases.py --case physics_guard
```
