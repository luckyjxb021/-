# 图像预处理与 OpenCV 基础

> 活页编号：RW-03-01
> 所属模块：模块三 环境感知
> 建议课时：2 学时
> 难度等级：★★
> 前置任务：RW-02-02 相机内参标定（已获得去畸变图像）

---

## 【情境导入】

车载摄像头拍到的图像不是"干净"的：有噪声、光线不均、车道线模糊。如果直接把原始图丢给目标检测模型，精度会大幅下降。本任务用 OpenCV 做一套预处理流水线，让图像"更适合算法"。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 说明色彩空间转换、滤波去噪、边缘检测、形态学操作的原理 |
| 技能 | 能用 OpenCV 完成一套完整的预处理流水线 |
| 素养 | 理解"预处理质量决定感知上限" |

---

## 【知识准备】

**色彩空间**
- BGR（OpenCV 默认）：蓝-绿-红三通道
- HSV：色调-饱和度-明度，适合按颜色过滤（如识别黄色车道线）

**滤波去噪**
- 均值滤波：取邻域平均，去噪但模糊边缘
- 高斯滤波：加权平均，去噪同时保留一定边缘
- 中值滤波：取邻域中值，对椒盐噪声效果好

**边缘检测**
- Canny：高斯滤波 → 梯度计算 → 非极大值抑制 → 双阈值 → 边缘连接
- 输出二值边缘图（边缘=白，非边缘=黑）

**形态学操作**
- 腐蚀：缩小白色区域（去噪点）
- 膨胀：扩大白色区域（连接断裂）
- 开运算：先腐蚀后膨胀（去噪点不改变形状）
- 闭运算：先膨胀后腐蚀（填充小孔）

---

## 【任务实施】

### 步骤 1｜搭建预处理流水线

```python
#!/usr/bin/env python3
# 导入 OpenCV 图像处理库
import cv2
# 导入 numpy 数值计算库
import numpy as np

# 定义预处理流水线函数：输入 BGR 图像，输出处理后图像
def preprocess_pipeline(image):
    # ---- 步骤 1：灰度化 ----
    # 把三通道彩色图转成单通道灰度图，减少计算量
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # ---- 步骤 2：高斯去噪 ----
    # 用 5×5 高斯核平滑，去除传感器噪声
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # ---- 步骤 3：直方图均衡化 ----
    # 拉伸对比度，改善光线不均（尤其隧道/阴影区域）
    equalized = cv2.equalizeHist(blurred)

    # ---- 步骤 4：Canny 边缘检测 ----
    # 低阈值 50、高阈值 150，检测强边缘
    edges = cv2.Canny(equalized, 50, 150)

    # ---- 步骤 5：形态学闭运算 ----
    # 用 3×3 矩形核，连接断裂的车道线边缘
    kernel = np.ones((3, 3), np.uint8)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

    # 返回各阶段结果，便于对比
    return gray, blurred, equalized, edges, closed

# 主程序
if __name__ == '__main__':
    # 读取测试图像（用 RW-02-02 标定后的去畸变图）
    image = cv2.imread('undistorted.jpg')
    if image is None:
        # 若文件不存在，生成一张模拟道路图
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.rectangle(image, (200, 300), (440, 480), (80, 80, 80), -1)
        cv2.line(image, (300, 480), (220, 300), (255, 255, 255), 5)
        cv2.line(image, (340, 480), (420, 300), (255, 255, 255), 5)

    # 执行预处理流水线
    gray, blurred, eq, edges, closed = preprocess_pipeline(image)

    # 把各阶段结果拼成一张对比图（2 行 3 列）
    results = [image, gray, blurred, eq, edges, closed]
    titles = ['原图', '灰度化', '高斯去噪', '均衡化', 'Canny', '闭运算']
    # 创建对比画布
    canvas = np.zeros((480 * 2, 640 * 3, 3), dtype=np.uint8)
    for idx, (img, title) in enumerate(zip(results, titles)):
        row = idx // 3
        col = idx % 3
        # 灰度图转 BGR 以便拼色图
        display = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if len(img.shape) == 2 else img
        canvas[row * 480:(row + 1) * 480, col * 640:(col + 1) * 640] = display
        # 在每张图上加标题
        cv2.putText(canvas, title, (col * 640 + 10, row * 480 + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # 保存对比图
    cv2.imwrite('preprocess_comparison.jpg', canvas)
    print('预处理对比图已保存为 preprocess_comparison.jpg')
```

### 步骤 2｜参数调优
- Canny 阈值过低 → 噪声边缘多；过高 → 车道线断
- 核大小影响：太大模糊细节，太小去噪不足
- 自己调参数，对比效果

### 步骤 3｜与下游衔接
说明：预处理输出 `edges` 直接作为 RW-03-03 车道线检测的输入。

---

## 【成果提交】

- `preprocess_comparison.jpg`（6 阶段对比图）
- 参数调优记录表（至少 3 组参数 + 效果说明）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 代码可运行 | 30% | | | |
| 对比图完整 | 25% | | | |
| 调优记录 | 25% | | | |
| 与下游衔接说明 | 20% | | | |

---

## 【拓展提升】

- **衔接**：预处理结果 → RW-03-03 车道线检测
- **岗课赛证**：感知算法预处理岗

---

## 【反思改进】

记录：为什么去畸变（RW-02-02）必须在预处理之前做？
