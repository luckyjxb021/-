# RW-03-01 图像预处理与 OpenCV 基础

> 对应活页任务：RW-03-01
> 建议课时：2 学时 | 难度：★★

## 功能

图像预处理流水线：灰度化 → 高斯去噪 → 直方图均衡化 → Canny 边缘检测 → 形态学闭运算，并生成六阶段对比图。

## 依赖

```bash
pip install opencv-python numpy
```

## 运行

```bash
python3 preprocess_pipeline.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `preprocess_comparison.jpg` | 六阶段对比图（原图/灰度/去噪/均衡/边缘/闭运算） |

若无输入图像，脚本会自动生成模拟道路图。

## 对应活页

详见 `活页手册/模块三/RW-03-01_图像预处理与OpenCV基础.md`。