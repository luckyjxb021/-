# RW-03-02 基于 YOLO 的目标检测

> 对应活页任务：RW-03-02
> 建议课时：4 学时 | 难度：★★★

## 功能

加载 YOLOv8 预训练模型，对图像/视频做目标检测，输出车辆、行人等目标的检测框与置信度。

## 依赖

```bash
pip install ultralytics opencv-python numpy
```

> 首次运行会自动下载 `yolov8n.pt`（约 6 MB）。CPU 可运行但较慢，有 GPU 更快。

## 运行

```bash
# 图像检测
python3 yolo_detect.py

# 实时摄像头检测（改脚本末尾取消注释）
# detect_video(model)
```

## 输出

| 文件 | 说明 |
|---|---|
| `yolo_detection.jpg` | 标注检测框的结果图 |

## 参数

- `conf_threshold`：置信度阈值（默认 0.5），低于此值的检测被过滤

## 对应活页

详见 `活页手册/模块三/RW-03-02_YOLO目标检测.md`。