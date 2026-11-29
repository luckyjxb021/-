# RW-03-03 车道线检测

> 对应活页任务：RW-03-03
> 建议课时：2 学时 | 难度：★★

## 功能

传统车道线检测：ROI 掩膜 → Canny 边缘 → 霍夫直线检测 → 左右车道线拟合 → 输出车道中心线。

## 依赖

```bash
pip install opencv-python numpy
```

## 运行

```bash
python3 lane_detect.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `lane_detection.jpg` | 标注车道线（绿）与中心线（红）的结果图 |

## 函数说明

| 函数 | 作用 |
|---|---|
| `roi_mask` | 提取道路下半部分梯形 ROI |
| `detect_lines` | 霍夫直线检测 |
| `classify_lines` | 按斜率分左右车道线 |
| `fit_line` | 最小二乘拟合 |
| `lane_center` | 计算中心线两点 |

## 对应活页

详见 `活页手册/模块三/RW-03-03_车道线检测.md`。