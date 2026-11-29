# RW-02-02 相机内参标定

> 对应活页任务：RW-02-02
> 建议课时：4 学时 | 难度：★★

## 功能

用 OpenCV 完成棋盘格相机标定，输出内参 K 与畸变系数 D，并验证去畸变效果。

## 依赖

```bash
pip install opencv-python numpy
```

## 数据准备

在 `calib/images/` 目录下放入 15–20 张棋盘格图像（9×6 内角点，格宽 25mm）。

## 运行

```bash
python3 calibrate_camera.py
```

## 输出

| 文件 | 说明 |
|---|---|
| `cam_param.yaml` | 内参 K + 畸变系数 D |
| `undistorted.jpg` | 去畸变结果 |
| `calib/images/*_corners.jpg` | 角点检测可视化 |

**合格标准**：平均重投影误差 ≤ 0.5 像素。

## 对应活页

详见 `活页手册/模块二/RW-02-02_相机内参标定.md`。