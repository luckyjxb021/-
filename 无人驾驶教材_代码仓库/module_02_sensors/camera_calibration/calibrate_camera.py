#!/usr/bin/env python3
"""
相机内参标定
对应活页任务：RW-02-02 相机内参标定
功能：用棋盘格图像完成 OpenCV 标定，输出内参与畸变系数
"""

# 导入 OpenCV 图像处理库
import cv2
# 导入 glob（文件路径匹配）
import glob
# 导入 numpy 数值计算库
import numpy as np


def calibrate_camera(board_size=(9, 6), square_size=25.0, image_dir='calib/images'):
    """
    相机内参标定主函数
    :param board_size: 棋盘格内角点数量（列, 行）
    :param square_size: 棋盘格格宽（毫米）
    :param image_dir: 标定图像存放目录
    :return: 内参 K、畸变系数 D、重投影误差
    """
    # 构建世界坐标系下的理想点（Z=0 的平面）
    objp = np.zeros((board_size[0] * board_size[1], 3), np.float32)
    objp[:, :2] = np.mgrid[0:board_size[0], 0:board_size[1]].T.reshape(-1, 2)
    objp = objp * square_size  # 按实际格宽缩放

    # 存储所有图像的世界坐标点和图像坐标点
    objpoints, imgpoints = [], []

    # 读取所有标定图像
    images = sorted(glob.glob(f'{image_dir}/*.jpg'))
    if not images:
        print(f'警告：在 {image_dir} 中未找到 jpg 图像')
        return None, None, None

    for f in images:
        # 读取图像
        img = cv2.imread(f)
        if img is None:
            continue
        # 转灰度图
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # 查找棋盘格角点
        ok, corners = cv2.findChessboardCorners(gray, board_size, None)
        if ok:
            # 角点精化：亚像素级精度
            corners = cv2.cornerSubPix(
                gray, corners, (11, 11), (-1, -1),
                (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001))
            # 保存结果
            objpoints.append(objp)
            imgpoints.append(corners)
            # 可视化角点
            cv2.drawChessboardCorners(img, board_size, corners, ok)
            cv2.imwrite(f.replace('.jpg', '_corners.jpg'), img)

    print(f'成功检测到 {len(objpoints)} 张图像的角点')

    if len(objpoints) < 5:
        print('错误：至少需要 5 张有效图像才能标定')
        return None, None, None

    # 执行标定
    ret, K, D, rvecs, tvecs = cv2.calibrateCamera(
        objpoints, imgpoints, gray.shape[::-1], None, None)

    # 计算平均重投影误差
    total_err = 0
    for i in range(len(objpoints)):
        imgpts2, _ = cv2.projectPoints(objpoints[i], rvecs[i], tvecs[i], K, D)
        err = cv2.norm(imgpoints[i], imgpts2, cv2.NORM_L2) / len(imgpts2)
        total_err += err
    mean_err = total_err / len(objpoints)

    # 打印结果
    print(f'重投影误差 = {mean_err:.4f} px（合格标准: ≤ 0.5 px）')
    print(f'内参矩阵 K =\n{K}')
    print(f'畸变系数 D = {D.ravel()}')

    # 保存参数到 YAML
    fs = cv2.FileStorage('cam_param.yaml', cv2.FILE_STORAGE_WRITE)
    fs.write('K', K)
    fs.write('D', D)
    fs.release()
    print('参数已保存到 cam_param.yaml')

    return K, D, mean_err


def undistort_image(image_path, K, D):
    """用标定结果去畸变验证"""
    img = cv2.imread(image_path)
    if img is None:
        print(f'无法读取图像: {image_path}')
        return
    # 获取最优新相机矩阵
    h, w = img.shape[:2]
    new_K, roi = cv2.getOptimalNewCameraMatrix(K, D, (w, h), 0, (w, h))
    # 去畸变
    undist = cv2.undistort(img, K, D, None, new_K)
    # 裁剪无效区域
    x, y, w_roi, h_roi = roi
    undist = undist[y:y+h_roi, x:x+w_roi]
    # 保存
    cv2.imwrite('undistorted.jpg', undist)
    print('去畸变图像已保存为 undistorted.jpg')


if __name__ == '__main__':
    # 执行标定
    K, D, err = calibrate_camera()
    # 验证（用第一张有效图像）
    if K is not None:
        import glob
        images = sorted(glob.glob('calib/images/*.jpg'))
        if images:
            undistort_image(images[0], K, D)
