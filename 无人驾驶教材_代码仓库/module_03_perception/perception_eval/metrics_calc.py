#!/usr/bin/env python3
"""
感知算法评估指标计算
对应活页任务：RW-03-05 感知算法评估
功能：计算 Precision/Recall/F1、PR 曲线、混淆矩阵
依赖：pip install numpy matplotlib scikit-learn seaborn
"""

# 导入 numpy 数值计算库
import numpy as np
# 导入 matplotlib 绘图库
import matplotlib.pyplot as plt
# 导入 sklearn 评估工具
from sklearn.metrics import confusion_matrix, precision_recall_curve, average_precision_score
# 导入 seaborn 美化绘图
import seaborn as sns


def calc_precision_recall(y_true, y_pred):
    """
    计算精确率和召回率
    :param y_true: 真实标签列表（1=正样本, 0=负样本）
    :param y_pred: 预测标签列表
    :return: 精确率、召回率、F1
    """
    # TP（预测为正且实际为正）
    TP = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    # FP（预测为正但实际为负）
    FP = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    # FN（预测为负但实际为正）
    FN = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    # 精确率
    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    # 召回率
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    # F1 分数
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0
    return precision, recall, f1, TP, FP, FN


def plot_pr_curve(y_true, confidences, save_path='pr_curve.png'):
    """绘制 Precision-Recall 曲线"""
    # 按置信度从高到低排序
    pairs = sorted(zip(confidences, y_true), key=lambda x: x[0], reverse=True)
    precisions, recalls = [], []
    TP, FP = 0, 0
    total_pos = sum(y_true)
    for conf, t in pairs:
        if t == 1:
            TP += 1
        else:
            FP += 1
        precisions.append(TP / (TP + FP))
        recalls.append(TP / total_pos if total_pos > 0 else 0)
    # 计算 AP（PR 曲线下面积）
    ap = np.trapz(precisions, recalls)
    # 绘制
    plt.figure(figsize=(6, 5))
    plt.plot(recalls, precisions, 'b-o', label=f'AP = {ap:.3f}')
    plt.xlabel('召回率 Recall')
    plt.ylabel('精确率 Precision')
    plt.title('Precision-Recall 曲线')
    plt.legend()
    plt.grid(True)
    plt.savefig(save_path, dpi=150)
    plt.show()
    return ap


def plot_confusion_matrix(y_true, y_pred, save_path='confusion_matrix.png'):
    """绘制混淆矩阵"""
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=['预测负', '预测正'],
                yticklabels=['实际负', '实际正'])
    plt.xlabel('预测标签')
    plt.ylabel('真实标签')
    plt.title('混淆矩阵')
    plt.savefig(save_path, dpi=150)
    plt.show()
    return cm


if __name__ == '__main__':
    # 示例数据
    y_true = [1, 1, 1, 1, 1, 1, 0, 0]
    y_pred = [1, 1, 1, 1, 1, 1, 1, 0]
    confidences = [0.92, 0.85, 0.60, 0.78, 0.90, 0.70, 0.55, 0.40]
    # 计算指标
    p, r, f1, TP, FP, FN = calc_precision_recall(y_true, y_pred)
    print(f'TP={TP}, FP={FP}, FN={FN}')
    print(f'精确率={p:.3f}, 召回率={r:.3f}, F1={f1:.3f}')
    # 绘制 PR 曲线
    ap = plot_pr_curve(y_true, confidences)
    print(f'AP = {ap:.3f}')
    # 绘制混淆矩阵
    y_true_all = [1]*60 + [0]*40
    y_pred_all = [1]*55 + [0]*5 + [1]*10 + [0]*30
    cm = plot_confusion_matrix(y_true_all, y_pred_all)
    print(f'混淆矩阵:\n{cm}')
