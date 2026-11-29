#!/usr/bin/env python3
"""
A* 路径规划
对应活页任务：RW-05-02 A* 路径规划
功能：在栅格地图上实现 A* 搜索，可视化路径
依赖：pip install numpy matplotlib
"""

# 导入堆队列模块（A* 用优先队列）
import heapq
# 导入 numpy 数值计算库
import numpy as np
# 导入 matplotlib 绘图库
import matplotlib.pyplot as plt


class AStarPlanner:
    """A* 路径规划器"""

    def __init__(self, grid):
        """
        :param grid: numpy 二维数组，1=障碍物 0=可通行
        """
        self.grid = grid
        self.rows, self.cols = grid.shape
        # 八方向移动（包括斜走）
        self.moves = [(-1, 0), (1, 0), (0, -1), (0, 1),
                      (-1, -1), (-1, 1), (1, -1), (1, 1)]

    def heuristic(self, a, b):
        """启发式函数：欧氏距离"""
        return np.hypot(b[0] - a[0], b[1] - a[1])

    def search(self, start, goal):
        """
        A* 主搜索函数
        :param start: 起点坐标 (row, col)
        :param goal: 终点坐标 (row, col)
        :return: 路径坐标列表，无路径返回 None
        """
        # Open List：优先队列（f 值, 节点坐标）
        open_list = []
        heapq.heappush(open_list, (0, start))
        # 记录每个节点从哪来（用于回溯路径）
        came_from = {}
        # g 值字典：起点到各节点的实际代价
        g_score = {start: 0}
        # Closed List：已访问节点集合
        closed = set()

        while open_list:
            # 取出 f 值最小的节点
            current = heapq.heappop(open_list)[1]
            # 到达终点 → 回溯路径
            if current == goal:
                path = [current]
                while current in came_from:
                    current = came_from[current]
                    path.append(current)
                return path[::-1]
            if current in closed:
                continue
            closed.add(current)
            # 遍历邻居
            for dx, dy in self.moves:
                nx, ny = current[0] + dx, current[1] + dy
                # 边界检查
                if not (0 <= nx < self.rows and 0 <= ny < self.cols):
                    continue
                # 障碍物检查
                if self.grid[nx, ny] == 1:
                    continue
                # 计算代价（斜走 = √2）
                cost = 1.0 if (dx == 0 or dy == 0) else 1.414
                new_g = g_score[current] + cost
                neighbor = (nx, ny)
                if neighbor not in g_score or new_g < g_score[neighbor]:
                    g_score[neighbor] = new_g
                    f = new_g + self.heuristic(neighbor, goal)
                    heapq.heappush(open_list, (f, neighbor))
                    came_from[neighbor] = current
        return None  # 无路径


if __name__ == '__main__':
    # 创建 20×20 栅格地图
    grid = np.zeros((20, 20), dtype=int)
    # 添加障碍墙（留一个"门"）
    grid[5:15, 10] = 1
    grid[9, 10] = 0
    start, goal = (2, 2), (17, 17)
    # 搜索路径
    planner = AStarPlanner(grid)
    path = planner.search(start, goal)
    if path:
        print(f'找到路径，共 {len(path)} 步')
    else:
        print('无路可走')
    # 可视化
    plt.figure(figsize=(8, 8))
    plt.imshow(grid, cmap='binary', origin='upper')
    if path:
        path_arr = np.array(path)
        plt.plot(path_arr[:, 1], path_arr[:, 0], 'r-', linewidth=2, label='A* 路径')
        plt.scatter(path_arr[:, 1], path_arr[:, 0], c='red', s=20)
    plt.scatter(start[1], start[0], c='green', s=200, marker='*', label='起点')
    plt.scatter(goal[1], goal[0], c='blue', s=200, marker='X', label='终点')
    plt.title('A* 路径规划可视化')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig('astar_result.png', dpi=150)
    plt.show()
