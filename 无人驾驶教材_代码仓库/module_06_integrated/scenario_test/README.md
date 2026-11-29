# RW-06-04 场景库构建与 SIL 测试验证

> 对应活页任务：RW-06-04
> 建议课时：2 学时 | 难度：★★★

## 功能

- **场景库生成**：参数化（道路/天气/车速/障碍物）笛卡尔积组合
- **批量 SIL 测试**：逐场景在 CARLA 中运行，判定通过/失败
- **测试报告**：输出 CSV + 通过率统计 + 失败场景清单

## 前置

启动 CARLA Server：
```bash
cd ~/carla/CARLA_0.9.15 && ./CarlaUE4.sh -quality-level=Low
```

## 依赖

```bash
pip install carla numpy
```

## 运行

```bash
python3 scenario_library.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `scenario_library.json` | 场景库（参数组合） |
| `sil_test_report.csv` | 各场景测试结果 |

终端打印：每个场景 PASS/FAIL + 总通过率 + 失败场景清单。

## 场景参数

| 维度 | 取值 |
|---|---|
| 道路类型 | highway, urban |
| 天气 | clear, rain, fog |
| 自车速度 | 40, 60, 80 km/h |
| 障碍物 | vehicle, pedestrian |

默认 2×3×3×2 = 36 个场景。

## 判定标准

- 通过：无碰撞 且 最小距离 > 3m
- 失败：发生碰撞 或 最近距离 ≤ 3m

## 对应活页

详见 `活页手册/模块六/RW-06-04_场景库构建与SIL测试.md`。