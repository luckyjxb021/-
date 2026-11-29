#!/usr/bin/env python3
"""
车道线检测
对应活页任务：RW-03-03 车道线检测
功能：ROI掩膜→Canny→霍夫直线→拟合→中心线输出
依赖：pip install opencv-python numpy
"""

# 导入 OpenCV
import cv2
# 导入 numpy
import numpy as np


def roi_mask(image):
    """提取 ROI（图像下半部分梯形区域）"""
    h, w = image.shape[:2]
    vertices = np.array([[
        (int(w * 0.1), h),
        (int(w * 0.4), int(h * 0.6)),
        (int(w * 0.6), int(h * 0.6)),
        (int(w * 0.9), h),
    ]], dtype=np.int32)
    mask = np.zeros_like(image)
    cv2.fillPoly(mask, vertices, 255)
    return cv2.bitwise_and(image, mask)


def detect_lines(edge_img):
    """霍夫直线检测"""
    lines = cv2.HoughLinesP(edge_img, 1, np.pi / 180, threshold=50,
                            minLineLength=50, maxLineGap=20)
    return lines if lines is not None else []


def classify_lines(lines, w, h):
    """按斜率分为左/右车道线"""
    left_lines, right_lines = [], []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if x2 == x1:
            continue
        slope = (y2 - y1) / (x2 - x1)
        if slope < 0 and x1 < w / 2:
            left_lines.append(line[0])
        elif slope > 0 and x1 > w / 2:
            right_lines.append(line[0])
    return left_lines, right_lines


def fit_line(lines):
    """最小二乘法拟合直线：x = a*y + b"""
    xs, ys = [], []
    for x1, y1, x2, y2 in lines:
        xs.extend([x1, x2])
        ys.extend([y1, y2])
    coeffs = np.polyfit(ys, xs, 1)
    return coeffs[0], coeffs[1]


def lane_center(left_coeffs, right_coeffs, h):
    """计算车道中心线"""
    ys = np.array([h, int(h * 0.6)])
    left_x = left_coeffs[0] * ys + left_coeffs[1]
    right_x = right_coeffs[0] * ys + right_coeffs[1]
    center_x = (left_x + right_x) / 2
    return list(zip(center_x.astype(int), ys.tolist()))


if __name__ == '__main__':
    # 读取去畸变图像
    img = cv2.imread('undistorted.jpg')
    if img is None:
        img = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.rectangle(img, (200, 300), (440, 480), (80, 80, 80), -1)
        cv2.line(img, (300, 480), (220, 300), (255, 255, 255), 5)
        cv2.line(img, (340, 480), (420, 300), (255, 255, 255), 5)
    h, w = img.shape[:2]
    # 预处理流水线
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 50, 150)
    masked = roi_mask(edges)
    # 检测→分类→拟合
    lines = detect_lines(masked)
    left_lines, right_lines = classify_lines(lines, w, h)
    if left_lines and right_lines:
        l_a, l_b = fit_line(left_lines)
        r_a, r_b = fit_line(right_lines)
        center = lane_center((l_a, l_b), (r_a, r_b), h)
        # 画中心线（红色）
        cv2.line(img, center[0], center[1], (0, 0, 255), 3)
        for y in range(h, int(h * 0.6), -10):
            xl = int(l_a * y + l_b)
            xr = int(r_a * y + r_b)
            cv2.line(img, (xl, y), (xr, y), (0, 255, 0), 2)
    cv2.imwrite('lane_detection.jpg', img)
    print('车道线检测完成，已保存 lane_detection.jpg')
