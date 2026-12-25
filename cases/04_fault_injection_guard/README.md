# Case 4：异常 / 故障注入与反循环论证守卫（Fault-Injection Guard）

本案例专门对齐 **#嘉立创EDA AI生态热身赛** 对「条件变化或异常处理」及「防止审计器恒报 PASS（循环论证）」的核心评审要求。

## 1. 测试原理（负对照变异验证）

`tools/verify_cases.py --case fault_guard` 以已通过 0-DRC 验收的 `Case 1 (BREATH-555 Matrix V2)` 真实 Gerber 与 CAD 几何为基线，在临时隔离目录中**确定性注入 5 类真实工程故障**，逐项断言审计器 `tools/eprj3_audit.py` 必须给出明确错误码与非零裁决，绝不允许虚报 `PASS`：

| 序号 | 注入故障类型 | 工程物理风险 | 预期裁决与拦截代码 |
| :---: | :--- | :--- | :--- |
| 1 | 剥离顶层 `G36*` 实心铺铜多边形 | 铺铜未重建导出空心框，打样回来无地平面 | `FAIL` · `MISSING_SOLID_POUR` |
| 2 | 移除 `Gerber_BoardOutlineLayer.GKO` 板框层 | 板厂无法铣削成型，投板直接退单 | `FAIL` · `MISSING_REQUIRED_LAYERS` |
| 3 | 注入一条 `22.5°` 非 45° 活跃走线（`> 0.20 mm`） | AI 乱拉斜线引发间距风险与工艺退化 | `FAIL` · `NON_45_TRACE`（含精确坐标与角度） |
| 4 | 在 2 层板 SMD 焊盘中心注入盘中孔（Via-in-Pad） | 2/4 层经济工艺漏锡、虚焊与立碑风险 | `FAIL` · `VIA_IN_PAD`（含位号与过孔坐标） |
| 5 | 构造缺少外部 BOM / PnP CSV 的半完整工程 | 防止仅凭单一文件自洽误判可贴片 | `UNMEASURED`（严格三态裁决，禁止虚报 `PASS`） |

## 2. 一键复现命令

```bash
python tools/verify_cases.py --case fault_guard
```

## 3. 预期输出

```text
[PASS] Case 4 (fault_guard): 5/5 negative controls verified — caught empty G36* pour, missing GKO layer, non-45° trace, 2L Via-in-Pad, and enforced tri-state UNMEASURED gate when BOM/PnP missing.

ALL 1/1 VERIFICATION CASE(S) PASSED.
```
