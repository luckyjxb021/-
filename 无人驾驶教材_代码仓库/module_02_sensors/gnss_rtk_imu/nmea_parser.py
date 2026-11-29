#!/usr/bin/env python3
"""
NMEA 0183 报文解析
对应活页任务：RW-02-05 GNSS/RTK 与 IMU 组合定位
功能：解析 $GPGGA 报文，提取经纬度、定位状态、海拔
"""

# 导入正则表达式模块（备用）
import re
# 导入 numpy 数值计算库
import numpy as np


def parse_gga(line):
    """
    解析一条 $GPGGA 报文
    :param line: 原始 NMEA 字符串，如 "$GPGGA,312304.00,312304.00,N,1214737.00,E,1,8,1.2,15.5,M,1.2,M,,*47"
    :return: 字典（含 lat/lon/fix/alt），非 GGA 行返回 None
    """
    # 按逗号切分报文
    fields = line.split(',')
    # 判断是否为 GGA 报文
    if not fields or fields[0] != '$GPGGA':
        return None
    # 提取纬度（ddmm.mmmm 格式，dd=度，mm.mmmm=分）
    lat_raw = fields[2]
    # 纬度半球 N/S
    lat_dir = fields[3]
    # 提取经度（dddmm.mmmm 格式）
    lon_raw = fields[4]
    # 经度半球 E/W
    lon_dir = fields[5]
    # 提取定位状态（0=无效, 1=单点, 2=差分, 4=RTK固定解, 5=RTK浮动解）
    fix = fields[6]
    # 提取海拔高度（米）
    altitude = float(fields[9]) if fields[9] else 0.0

    # ddmm.mmmm 转十进制度
    lat = int(lat_raw[:2]) + float(lat_raw[2:]) / 60.0
    if lat_dir == 'S':
        lat = -lat
    # dddmm.mmmm 转十进制度
    lon = int(lon_raw[:3]) + float(lon_raw[3:]) / 60.0
    if lon_dir == 'W':
        lon = -lon

    return {
        'lat': lat,        # 纬度（十进制度）
        'lon': lon,        # 经度（十进制度）
        'fix': int(fix),   # 定位状态
        'alt': altitude,   # 海拔（米）
    }


def read_gnss_log(path):
    """
    读取 GNSS 日志文件并解析所有 GGA 行
    :param path: 日志文件路径
    :return: 记录列表
    """
    records = []
    with open(path, 'r') as f:
        for line in f:
            rec = parse_gga(line.strip())
            if rec:
                records.append(rec)
    return records


def latlon_to_enu(lat, lon, lat0, lon0):
    """
    经纬度转 ENU（东北天）局部平面坐标
    :param lat, lon: 当前经纬度
    :param lat0, lon0: 参考点经纬度
    :return: (东向 e, 北向 n) 单位：米
    """
    # WGS84 地球长半轴（米）
    a = 6378137.0
    # 第一偏心率平方
    e2 = 6.69437999014e-3
    # 参考纬度（弧度）
    lat0_rad = np.radians(lat0)
    # 当前纬度（弧度）
    lat_rad = np.radians(lat)
    # 经度差（弧度）
    dlon = np.radians(lon - lon0)
    # 子午圈半径
    N0 = a / np.sqrt(1 - e2 * np.sin(lat0_rad) ** 2)
    # 东向坐标（米）
    e = N0 * np.cos(lat0_rad) * dlon
    # 北向坐标（米）
    n = N0 * (lat_rad - lat0_rad)
    return e, n


if __name__ == '__main__':
    # 示例：解析模拟日志
    sample = "$GPGGA,312304.00,312304.00,N,1214737.00,E,1,8,1.2,15.5,M,1.2,M,,*47"
    rec = parse_gga(sample)
    if rec:
        print(f"纬度: {rec['lat']:.6f}°")
        print(f"经度: {rec['lon']:.6f}°")
        print(f"定位状态: {rec['fix']}")
        print(f"海拔: {rec['alt']:.1f} m")
        # 转 ENU（参考点为自身）
        e, n = latlon_to_enu(rec['lat'], rec['lon'], rec['lat'], rec['lon'])
        print(f"ENU 坐标: 东={e:.2f}m, 北={n:.2f}m")
