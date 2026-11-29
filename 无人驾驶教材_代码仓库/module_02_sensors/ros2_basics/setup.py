from setuptools import setup
import os

# 获取当前目录下的所有 Python 脚本
package_name = 'my_perception'
setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        # 安装 package.xml
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        # 安装 package.xml
        ('share/' + package_name, ['package.xml']),
        # 安装 launch 文件
        (os.path.join('share', package_name, 'launch'),
            [os.path.join('launch', f) for f in os.listdir('launch') if f.endswith('.py')]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Student',
    maintainer_email='user@example.com',
    description='无人驾驶教材配套 ROS2 功能包',
    license='MIT',
    entry_points={
        'console_scripts': [
            'camera_node = my_perception.camera_node:main',
            'detector_node = my_perception.detector_node:main',
            'tf_node = my_perception.tf_node:main',
        ],
    },
)
