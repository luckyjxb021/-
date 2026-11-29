#!/usr/bin/env python3
"""
基于 YOLOv8 的目标检测
对应活页任务：RW-03-02 基于 YOLO 的目标检测
功能：加载 YOLOv8 模型，对图像/视频推理，输出检测框
依赖：pip install ultralytics opencv-python
"""

# 导入 ultralytics 的 YOLO 模型类
from ultralytics import YOLO
# 导入 OpenCV 图像处理库
import cv2
# 导入 numpy 数值计算库
import numpy as np


def detect_image(model, image_path='undistorted.jpg', conf_threshold=0.5):
    """对单张图像做目标检测"""
    # 读取图像
    image = cv2.imread(image_path)
    if image is None:
        # 若文件不存在，创建模拟道路图
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.rectangle(image, (0, 300), (640, 480), (100, 100, 100), -1)
        cv2.rectangle(image, (200, 250), (350, 350), (50, 150, 50), -1)
        cv2.putText(image, 'car', (210, 280), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    # 推理（verbose=False 关闭控制台日志）
    results = model(image, verbose=False, conf=conf_threshold)
    # 解析并绘制检测框
    result = results[0]
    for box in result.boxes:
        # 提取 bbox 坐标（x1, y1 左上角；x2, y2 右下角）
        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
        # 提取置信度
        conf = float(box.conf[0].cpu().numpy())
        # 提取类别 ID
        cls_id = int(box.cls[0].cpu().numpy())
        # 获取类别名
        cls_name = model.names[cls_id]
        # 画矩形框（绿色）
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        # 标注类别名和置信度
        label = f'{cls_name} {conf:.2f}'
        cv2.putText(image, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    # 保存结果
    cv2.imwrite('yolo_detection.jpg', image)
    print(f'检测完成，共 {len(result.boxes)} 个目标')
    return result


def detect_video(model, source=0, conf_threshold=0.5):
    """对视频流/摄像头做实时检测"""
    cap = cv2.VideoCapture(source)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        results = model(frame, verbose=False, conf=conf_threshold)
        for box in results[0].boxes:
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
            conf = float(box.conf[0].cpu().numpy())
            cls_id = int(box.cls[0].cpu().numpy())
            cls_name = model.names[cls_id]
            if conf < conf_threshold:
                continue
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f'{cls_name} {conf:.2f}'
            cv2.putText(frame, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        cv2.imshow('YOLO 实时检测', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    # 加载预训练模型（首次会自动下载 yolov8n.pt，约 6 MB）
    model = YOLO('yolov8n.pt')
    # 图像检测
    detect_image(model)
    # 实时检测（摄像头）：detect_video(model)
