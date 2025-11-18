# arm_controller.launch.py
import launch
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, LogInfo, PushRosNamespace
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 可以设置一些启动时的参数
        DeclareLaunchArgument('namespace', default_value='px100', description='Namespace for robot'),

        # 可以推送一个命名空间
        PushRosNamespace('px100'),

        # 启动 arm_controller 节点
        Node(
            package='arm_controller',  # 包名
            executable='arm_controller',  # 可执行文件（对应Python脚本）
            name='ArmController',  # 节点名称
            output='screen',  # 输出方式
            parameters=[],  # 这里可以传递参数
            remappings=[  # 这里可以做话题重映射（可选）
                ('/px100/commands/joint_single', '/px100/commands/joint_single'),
                ('/px100/commands/joint_group', '/px100/commands/joint_group'),
                ('/joint_states', '/joint_states')
            ]
        ),

        # 可选：输出一些日志
        LogInfo(
            condition=launch.substitutions.LaunchConfiguration('namespace'),
            msg="Launching arm_controller in namespace: {}".format(launch.substitutions.LaunchConfiguration('namespace'))
        )
    ])
