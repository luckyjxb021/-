# RW-03-05 感知算法评估

> 对应活页任务：RW-03-05
> 建议课时：2 学时 | 难度：★★

## 功能

计算感知指标并可视化：
- **Precision / Recall / F1**：分类检测质量
- **PR 曲线 + AP**：排序质量
- **混淆矩阵**：TP/FP/FN/TN 分布

## 依赖

```bash
pip install numpy matplotlib scikit-learn seaborn
```

## 运行

```bash
python3 metrics_calc.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `pr_curve.png` | Precision-Recall 曲线（含 AP 值） |
| `confusion_matrix.png` | 混淆矩阵热力图 |

## 指标定义

| 指标 | 公式 |
|---|---|
| 精确率 Precision | TP / (TP + FP) |
| 召回率 Recall | TP / (TP + FN) |
| F1 | 2·P·R / (P + R) |
| AP | PR 曲线下面积 |

## 对应活页

详见 `活页手册/模块三/RW-03-05_感知算法评估.md`。