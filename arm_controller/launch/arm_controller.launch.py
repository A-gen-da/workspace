from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='arm_controller',  # 替换为包含 ArmController 节点的包名
            executable='arm_controller',  # 替换为 ArmController 节点的可执行文件名
            name='arm_controller',  # 节点名
            output='screen',  # 将日志输出到屏幕
            parameters=[]  # 如果有参数文件，可以在此指定
        )
    ])

