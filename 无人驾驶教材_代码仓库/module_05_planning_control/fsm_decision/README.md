# RW-05-01 有限状态机（FSM）行为决策

> 对应活页任务：RW-05-01
> 建议课时：2 学时 | 难度：★★

## 功能

FSM 行为决策节点：订阅点云 → 计算前方距离 → 状态转移（巡航/跟车/变道/停车）→ 发布决策状态。

## 依赖

```bash
pip install rclpy numpy
source /opt/ros/humble/setup.bash
```

## 状态转移逻辑

```
CRUISE ──(dist<15m)──→ FOLLOW
FOLLOW ──(dist>30m)──→ CRUISE
FOLLOW ──(dist<8m) ──→ STOP
STOP   ──(dist>15m)──→ FOLLOW
```

## 运行

```bash
python3 fsm_decision_node.py
```

## 输出

- 终端打印状态转移日志（含距离）
- 发布 `/decision/state` 话题（String）

## 对应活页

详见 `活页手册/模块五/RW-05-01_有限状态机行为决策.md`。