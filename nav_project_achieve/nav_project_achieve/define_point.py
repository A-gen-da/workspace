from geometry_msgs.msg import PoseStamped, Pose, Point, Quaternion, Twist
from std_msgs.msg import Header
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
import rclpy
from rclpy.duration import Duration
from threading import Thread, Event
import time
from rclpy.node import Node
from interbotix_xs_msgs.msg import JointSingleCommand, JointGroupCommand
from sensor_msgs.msg import JointState
import numpy as np
import modern_robotics as mr
# from interbotix_xs_modules.xs_robot import mr_descriptions as mrd
from scipy.spatial.transform import Rotation as R
from math import radians
import datetime
from tf2_ros.buffer import Buffer
from geometry_msgs.msg import PoseArray
from pan_tilt_msgs.msg import PanTiltCmdDeg
from tf2_ros.transform_listener import TransformListener
from tf_transformations import quaternion_from_euler

# qA = quaternion_from_euler(0.0, 0.0, 1.07158)
Point_start = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=-1.5160356760025024, y=1.2041349411010742, z=0.0),
        # orientation=Quaternion(x=qA[0], y=qA[1], z=qA[2], w=qA[3])
        orientation=Quaternion(x=0.0, y=0.0, z= -0.7225613395517765, w=0.6913068136400381)
    )
)


Point_state1 = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=-1.6044531411743164, y=-0.23739898204803467, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=0.020049951874914033, w=0.9997989795102882)
    )
)

Point_state11 = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=-0.1061357706785202, y=-0.18885497748851776, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=0.0016893754895493049, w=0.9999985730042095)
    )
)

Point_red = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=1.2867660522460938, y=-0.09374403953552246, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=-0.022100244684497502, w=0.9997557597657967)
    )
)

Point_state2 = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=2.1097400188446045, y=-0.07793861627578735, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=0.6913067973144306, w=0.7225613551712164)
    )
)

Point_get = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=2.1179347038269043, y=3.0474338150024414, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=0.7060238038119736, w=0.7081881024493929)
    )
)


Point_state3 = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=1.1772974729537964, y=3.642117738723755, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=-0.9993471295923233, w= 0.03612913748740986)
    )
)

Point_release = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=-1.5315544605255127, y=3.5395426750183105, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=-0.9997856501297111, w=0.020703956015963348)
    )
)

Point_stop = PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=-0.21098773181438446, y=0.7517049908638, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=0.6931553492353016, w=0.7207882225914121)
    )
)

Point_state4= PoseStamped(
    header=Header(frame_id='map'),
    pose=Pose(
        position=Point(x=-0.6115864515304565, y=2.371429204940796, z=0.0),
        orientation=Quaternion(x=0.0, y=0.0, z=0.9988292812114825, w=0.04837423895580569)
    )
)