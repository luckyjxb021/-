#!/usr/bin/env python3
"""
图像预处理流水线
对应活页任务：RW-03-01 图像预处理与 OpenCV 基础
功能：灰度化→高斯去噪→均衡化→Canny边缘→形态学闭运算
"""

# 导入 OpenCV 图像处理库
import cv2
# 导入 numpy 数值计算库
import numpy as np


def preprocess_pipeline(image):
    """
    完整预处理流水线
    :param image: BGR 格式输入图像（numpy 数组）
    :return: 各阶段结果字典
    """
    # 步骤 1：灰度化——把三通道彩色图转成单通道灰度图
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    # 步骤 2：高斯去噪——5×5 高斯核平滑，去除传感器噪声
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    # 步骤 3：直方图均衡化——拉伸对比度，改善光线不均
    equalized = cv2.equalizeHist(blurred)
    # 步骤 4：Canny 边缘检测——低阈值 50、高阈值 150
    edges = cv2.Canny(equalized, 50, 150)
    # 步骤 5：形态学闭运算——3×3 矩形核，连接断裂的车道线边缘
    kernel = np.ones((3, 3), np.uint8)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

    # 返回各阶段结果
    return {
        'gray': gray,
        'blurred': blurred,
        'equalized': equalized,
        'edges': edges,
        'closed': closed,
    }


def make_comparison(image):
    """生成六阶段对比图"""
    results = preprocess_pipeline(image)
    # 整理结果列表和标题
    items = [
        (image, '原图'),
        (results['gray'], '灰度化'),
        (results['blurred'], '高斯去噪'),
        (results['equalized'], '均衡化'),
        (results['edges'], 'Canny'),
        (results['closed'], '闭运算'),
    ]
    # 创建 2×3 画布
    h, w = image.shape[:2]
    canvas = np.zeros((h * 2, w * 3, 3), dtype=np.uint8)
    for idx, (img, title) in enumerate(items):
        row, col = idx // 3, idx % 3
        display = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if len(img.shape) == 2 else img
        canvas[row * h:(row + 1) * h, col * w:(col + 1) * w] = display
        cv2.putText(canvas, title, (col * w + 10, row * h + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imwrite('preprocess_comparison.jpg', canvas)
    return results


if __name__ == '__main__':
    # 读取测试图像
    img = cv2.imread('undistorted.jpg')
    if img is None:
        # 生成模拟道路图
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.rectangle(img, (200, 300), (440, 480), (80, 80, 80), -1)
        cv2.line(img, (300, 480), (220, 300), (255, 255, 255), 5)
        cv2.line(img, (340, 480), (420, 300), (255, 255, 255), 5)
    results = make_comparison(img)
    print('预处理对比图已保存为 preprocess_comparison.jpg')
