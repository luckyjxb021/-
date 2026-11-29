# RW-04-02 GNSS-RTK 定位实践

> 对应活页任务：RW-04-02
> 建议课时：2 学时 | 难度：★★

## 功能

模拟 RTK 轨迹数据 → 经纬度转 ENU → 绘制轨迹图 + 定位误差分析图。

## 依赖

```bash
pip install numpy matplotlib
```

## 运行

```bash
python3 rtk_visualization.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `rtk_trajectory.png` | 双子图：轨迹（绿=固定解/橙=浮动解）+ 误差曲线 |

终端打印：平均定位误差、最大定位误差（cm）。

## 模拟说明

- 前 150 点 RTK 固定解（2cm 精度）
- 后 50 点浮动解（10cm），模拟进入遮挡区
- 可替换为真实 GNSS 日志数据

## 对应活页

详见 `活页手册/模块四/RW-04-02_GNSS-RTK定位实践.md`。