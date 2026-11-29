# RW-06-03 自动紧急制动（AEB）

> 对应活页任务：RW-06-03
> 建议课时：4 学时 | 难度：★★★★

## 功能

CARLA 中实现 AEB：检测前方障碍物 → 计算 TTC → 分级制动（预警/预制动/紧急制动）→ 可视化 TTC 曲线。

## 前置

1. 启动 CARLA Server：
   ```bash
   cd ~/carla/CARLA_0.9.15 && ./CarlaUE4.sh -quality-level=Low
   ```

## 依赖

```bash
pip install carla numpy matplotlib
```

## 运行

```bash
python3 aeb_controller.py
```

## TTC 分级

| TTC | 等级 | 制动强度 |
|---|---|---|
| > 2.0s | SAFE | 0 |
| 1.5~2.0s | WARNING | 0（仅提示） |
| 0.8~1.5s | PRE_BRAKE | 0.5 |
| < 0.8s | EMERGENCY | 1.0 |

## 输出

| 文件 | 说明 |
|---|---|
| `aeb_result.png` | TTC 曲线 + 距离曲线 + 制动强度曲线 |

## 核心公式

```
TTC = 相对距离 / 相对速度
```

## 对应活页

详见 `活页手册/模块六/RW-06-03_自动紧急制动AEB.md`。