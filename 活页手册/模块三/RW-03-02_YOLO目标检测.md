# 基于 YOLO 的目标检测

> 活页编号：RW-03-02
> 所属模块：模块三 环境感知
> 建议课时：4 学时
> 难度等级：★★★
> 前置任务：RW-03-01 图像预处理

---

## 【情境导入】

自动驾驶要"看懂"道路：前方有没有车？有没有行人？交通灯是红是绿？本任务用 YOLO（You Only Look Once）模型对图像做实时目标检测，输出车辆、行人的位置和类别。

---

## 【学习目标】

| 维度 | 目标 |
|---|---|
| 知识 | 理解 CNN 基本原理、YOLO 单阶段检测思路；说明 bbox、置信度、类别概率 |
| 技能 | 能加载 YOLO 模型对图像 / 视频推理；能解析检测结果并画框 |
| 素养 | 理解"预训练模型 + 微调"的工程范式 |

---

## 【知识准备】

**YOLO 原理（简化版）**
- 把图像分成 S×S 网格，每个网格预测 B 个 bbox + 置信度 + C 个类别概率
- 单阶段：一次前向传播直接输出结果（快）
- 两阶段（如 Faster R-CNN）：先提候选框再分类（准但慢）
- YOLO 优势：速度快，适合实时自动驾驶场景

**YOLOv8（ultralytics）**
- 官方提供预训练权重（`yolov8n.pt`，n=nano 最小最快）
- 一行代码加载：`model = YOLO('yolov8n.pt')`
- 推理：`results = model(image)`

**检测输出解析**
- `results[0].boxes`：所有检测框
- `xyxy`：bbox 坐标（x1, y1, x2, y2）
- `conf`：置信度
- `cls`：类别 ID

---

## 【任务实施】

### 步骤 1｜安装 ultralytics

```bash
# 安装 ultralytics 库（包含 YOLOv8 模型与推理代码）
pip install ultralytics opencv-python
```

### 步骤 2｜图像推理

```python
#!/usr/bin/env python3
# 导入 ultralytics 的 YOLO 模型类
from ultralytics import YOLO
# 导入 OpenCV 图像处理库
import cv2

# 主程序
if __name__ == '__main__':
    # ---- 步骤 2.1：加载预训练模型 ----
    # 使用 YOLOv8 nano（最小最快，适合 CPU 演示）
    # 首次运行会自动下载 yolov8n.pt（约 6 MB）
    model = YOLO('yolov8n.pt')

    # ---- 步骤 2.2：读取待检测图像 ----
    # 用 RW-02-02 标定后的去畸变图像，或任意道路照片
    image = cv2.imread('undistorted.jpg')
    if image is None:
        # 若文件不存在，创建一张模拟图
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        # 画一条"路"
        cv2.rectangle(image, (0, 300), (640, 480), (100, 100, 100), -1)
        # 画一个"车"
        cv2.rectangle(image, (200, 250), (350, 350), (50, 150, 50), -1)
        cv2.putText(image, 'car', (210, 280), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

    # ---- 步骤 2.3：推理（检测） ----
    # verbose=False 关闭控制台日志输出
    results = model(image, verbose=False)

    # ---- 步骤 2.4：解析并绘制检测框 ----
    # results[0] 是第一张图的检测结果
    result = results[0]
    # 遍历所有检测框
    for box in result.boxes:
        # 提取 bbox 坐标（x1, y1 左上角；x2, y2 右下角）
        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
        # 提取置信度
        conf = float(box.conf[0].cpu().numpy())
        # 提取类别 ID
        cls_id = int(box.cls[0].cpu().numpy())
        # 用类别 ID 从模型名称列表中获取类别名
        cls_name = model.names[cls_id]
        # 只保留置信度 ≥ 0.5 的检测结果
        if conf < 0.5:
            continue
        # 画矩形框（绿色）
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        # 在框上方标注类别名和置信度
        label = f'{cls_name} {conf:.2f}'
        cv2.putText(image, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    # ---- 步骤 2.5：保存并显示 ----
    cv2.imwrite('yolo_detection.jpg', image)
    print(f'检测完成，共 {len(result.boxes)} 个目标')
    print(f'类别列表：{result.names}')
```

### 步骤 3｜视频推理（逐帧检测）

```python
#!/usr/bin/env python3
# 导入 YOLO 模型类
from ultralytics import YOLO
# 导入 OpenCV
import cv2

# 主程序
if __name__ == '__main__':
    # 加载模型
    model = YOLO('yolov8n.pt')
    # 打开摄像头（0=默认摄像头）或视频文件
    cap = cv2.VideoCapture(0)
    # 循环读取每一帧
    while True:
        # 读一帧
        ret, frame = cap.read()
        if not ret:
            break
        # 推理
        results = model(frame, verbose=False)
        # 画框（与图像推理相同逻辑）
        for box in results[0].boxes:
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
            conf = float(box.conf[0].cpu().numpy())
            cls_id = int(box.cls[0].cpu().numpy())
            cls_name = model.names[cls_id]
            if conf < 0.5:
                continue
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            label = f'{cls_name} {conf:.2f}'
            cv2.putText(frame, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        # 显示实时画面
        cv2.imshow('YOLO 实时检测', frame)
        # 按 q 键退出
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    # 释放摄像头
    cap.release()
    cv2.destroyAllWindows()
```

### 步骤 4｜评估指标（粗评 mAP）

```python
#!/usr/bin/env python3
# 导入 YOLO
from ultralytics import YOLO

# 主程序
if __name__ == '__main__':
    # 加载模型
    model = YOLO('yolov8n.pt')
    # 在验证集上评估（需要数据集文件夹，见 ultralytics 文档）
    # metrics 包含 mAP@50、mAP@50-95、精确率、召回率等
    metrics = model.val(data='coco128.yaml', split='val', verbose=False)
    # 打印 mAP@50（IoU 阈值 0.5 时的平均精度）
    print(f'mAP@50 = {metrics.box.map50:.3f}')
    print(f'mAP@50-95 = {metrics.box.map:.3f}')
    print(f'精确率 = {metrics.box.mp:.3f}')
    print(f'召回率 = {metrics.box.mr:.3f}')
```

> 注：完整 mAP 评估需要标注数据集（COCO / VOC 格式）。此处仅展示接口。

---

## 【成果提交】

1. `yolo_detection.jpg`（检测结果图，至少 5 个目标）
2. 实时检测视频截图（或录屏）
3. mAP 粗评结果（如无数据集，记录推理帧率 FPS）
4. 检测结果分析（误检/漏检原因，100 字）

---

## 【评价量表】

| 评价维度 | 权重 | 自评 | 互评 | 师评 |
|---|---|---|---|---|
| 代码可运行且框出目标 | 30% | | | |
| 检测框准确（类别+位置） | 25% | | | |
| 置信度阈值选择合理 | 20% | | | |
| 误检/漏检分析 | 15% | | | |
| 报告规范 | 10% | | | |

---

## 【拓展提升】

- **衔接**：检测结果 → RW-03-05 感知评估（计算 mAP）
- **岗课赛证**：感知算法工程师、技能大赛感知赛项
- **进阶**：在 COCO 数据集上微调 YOLO，提升车辆/行人检测精度

---

## 【反思改进】

记录：为什么 YOLO 对远小目标（远处车辆）容易漏检？如何改善？
