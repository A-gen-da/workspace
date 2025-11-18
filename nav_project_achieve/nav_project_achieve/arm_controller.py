# import rclpy
# from rclpy.node import Node
# from interbotix_xs_msgs.msg import JointSingleCommand, JointGroupCommand
# from tf_transformations import euler_from_quaternion, quaternion_matrix
# from pan_tilt_msgs.msg import PanTiltCmdDeg
# from sensor_msgs.msg import JointState
# from tf2_ros import TransformListener, Buffer
# from geometry_msgs.msg import TransformStamped
# import roboticstoolbox as rtb
# from spatialmath import SE3
# from std_msgs.msg import Bool
# import modern_robotics as mr
# import numpy as np
# from scipy.spatial.transform import Rotation as scipyR
# import queue
# from geometry_msgs.msg import Twist
# from time import sleep
# from enum import Enum
# import math
# from scipy.spatial.transform import Rotation as R
# from interbotix_xs_modules.xs_robot import mr_descriptions as mrd
# from geometry_msgs.msg import PoseStamped, Pose, Point, Quaternion, Twist

# class armControl(Enum):
#     Home = [1.5, -0.2, 0.5, 0.8]
#     INIT = [1.4, -0.35, 0.7, 1.0]
#     ToGrasp = [0.0, -0.2, 0.0 , 0.0]

#     def __init__(self,m_pos):
#         self.m_pos = m_pos

# class FSM(Enum):
#     IDLE = 0
#     INIT = 1
#     DETECTION = 2
#     NAVIGATION = 3
#     REACH = 4
#     GRASP = 5
#     RELEASE = 6

#     def __init__(self,m_state):
#         self.m_state = m_state  


# class ArmController(Node):
#     def __init__(self):
#         super().__init__("ArmController")
        
#         self.arm_cmd_pub = self.create_publisher(JointSingleCommand, "/px100/commands/joint_single", 10)
#         self.arm_group_pub = self.create_publisher(JointGroupCommand, "/px100/commands/joint_group", 10)
#         self.pantil_pub = self.create_publisher(PanTiltCmdDeg, '/pan_tilt_cmd_deg', 10)
#         self.pose_pub = self.create_publisher(PoseStamped, '/go_position', 10)
#         self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
#         self.arm_pub = self.create_publisher(Bool, '/arm', 10)
#         self.catch_pub = self.create_publisher(Bool,'/catch_pose_finish',10)

#         self.timer = self.create_timer(0.1, self.go_to_position(self.base2map_Matrix))
#         self.arm_timer_pub = self.create_timer(0.1, self.controllerCallBack)

#         self.robot_position_sub = self.create_subscription(PoseStamped,'/robot_position', self.robot_position_callback,10)
#         self.arm_catch_sub = self.create_subscription(Bool, '/navigation_catch', self.arm_catch_call_back, 10)
#         self.arm_release_sub = self.create_subscription(Bool, '/navigation_release', self.arm_release_call_back, 10)

#         self.arm_cnt = 0
#         self.catch_action = False
#         self.release_action =False
#         self.move_cmd = Twist()
        
#         self.tf_buffer = Buffer()
#         self.tf_listener = TransformListener(self.tf_buffer, self)

#         self.arm_group_command = JointGroupCommand()
#         self.arm_group_command.name = "arm"
#         self.arm_group_command.cmd = [1.0, 0.0, 0.0, 0.0]

#         self.gripper_command = JointSingleCommand()
#         self.gripper_command.name = "gripper"
#         self.gripper_command.cmd = 0.0

#         self.gripper2base = None
#         self.intimarker2base = None
#         self.marker2base = None
#         self.marker2baseYaw = None

#         self.marker2base_Matrix = np.eye(4)
#         self.base2map_Matrix = np.eye(4)
#         self.marker2map_Matrix = np.eye(4)

#         self.posdiff = 0.0

#         self.posTarget = None
#         self.solver = rtb.IK_LM()

#         self._joint_pos = []
#         self._cnt = 0
#         self.robot = rtb.models.px100()

#         self.m_state = FSM.IDLE.m_state    # "IDLE" "MOVE" "GRASP" "RELEASE"
#         self.execute_time = 2.5

#         self.yaw_low_limit = -0.2
#         self.yaw_high_limit = 0.2
#         self.yaw_target = 0.0
#         self.robot_des: mrd.ModernRoboticsDescription = getattr(mrd, 'px100')

#         self.target = [0.0, 0.0, 0.0, 0.0]
#         self.lastx = 0.0
#         self.lasty = 0.0
  
#     def robot_position_callback(self, msg):
#         position = msg.pose.position
#         x, y, z = position.x, position.y, position.z

#         orientation = msg.pose.orientation
#         qx, qy, qz, qw = orientation.x, orientation.y, orientation.z, orientation.w
#         position = np.array([position.x, position.y, position.z])
#         orientation = np.array([orientation.x, orientation.y, orientation.z, orientation.w])
#         self.base2map_Matrix = self.quat2matrix(orientation, position)

#     def arm_catch_call_back(self,msg):
#         if msg.data:
#             self.catch_action = True
            
    
#     def arm_release_call_back(self,msg):
#         if msg.data:
#             self.release_action = True
    
#     def go_to_position(self, transform_matrix):
#         if transform_matrix.shape != (4, 4):
#             self.get_logger().error("Transform matrix must be 4x4.")
#             return

#         position = transform_matrix[:3, 3]  

#         rotation_matrix = transform_matrix[:3, :3]
#         orientation = self.matrix_to_quaternion(rotation_matrix)

#         msg = PoseStamped()
#         msg.header.stamp = self.get_clock().now().to_msg()
#         msg.header.frame_id = 'map'  

#         msg.pose.position.x = position[0]
#         msg.pose.position.y = position[1]
#         msg.pose.position.z = position[2]

#         msg.pose.orientation.x = orientation[0]
#         msg.pose.orientation.y = orientation[1]
#         msg.pose.orientation.z = orientation[2]
#         msg.pose.orientation.w = orientation[3]

#         self.publisher.publish(msg)
#         self.get_logger().info(f"Published Position: {msg.pose.position}, Orientation: {msg.pose.orientation}")


#     def matrix_to_quaternion(self, rotation_matrix):
#         import tf_transformations as tf 
#         quaternion = tf.quaternion_from_matrix(np.vstack((rotation_matrix, [0, 0, 0, 1])))
#         return quaternion

#     def quat2matrix(self,quat,pos):
#         position = pos[:,np.newaxis]
#         share_vector = np.array([0,0,0,1],dtype = float)[np.newaxis,:]
#         r = R.from_quat(quat)
#         rotation_matrix = r.as_matrix()
#         m34 = np.concatenate((rotation_matrix, position),axis = 1)
#         matrix = np.concatenate((m34,share_vector),axis = 0)

#         return matrix

#     def transform_to_matrix(self, trans):
#         position = trans.transform.translation
#         orientation = trans.transform.rotation
#         position = np.array([position.x, position.y, position.z])
#         orientation = np.array([orientation.x, orientation.y, orientation.z, orientation.w])
#         return self.quat2matrix(orientation, position)

#     def get_transform(self, source_frame: str, target_frame: str):
#         try:
#             transform = self.tf_buffer.lookup_transform(source_frame, target_frame, rclpy.time.Time())
#             translation = transform.transform.translation
#             rotation = transform.transform.rotation
            
#             x = translation.x
#             y = translation.y
#             z = translation.z
#             rx = rotation.x
#             ry = rotation.y
#             rz = rotation.z
#             rw = rotation.w

#             quaternion = (rotation.x, rotation.y, rotation.z, rotation.w)
#             roll, pitch, yaw = euler_from_quaternion(quaternion)
            
#             print(f'Translation: x = {x}, y = {y}, z = {z}')
#             print(f'Rotation: yaw = {yaw}, pitch = {pitch}, roll = {roll}')

#             return transform
        
#         except Exception as e:
#             self.get_logger().warn(f"Failed to get transform: {e}")
#             return None

#     def getTranslation(self,tf):
#         return [tf.transform.translation.x, tf.transform.translation.y, tf.transform.translation.z]
    
#     def getRotation(self,tf):
#         q = (tf.transform.rotation.x, tf.transform.rotation.y, tf.transform.rotation.z, tf.transform.rotation.w)
#         return euler_from_quaternion(q)
    
#     def armController(self,joint_group):
#         self.arm_group_command.cmd = joint_group
#         self.arm_group_pub.publish(self.arm_group_command)

#     def gripperControl(self,cmd):
#         self.gripper_command.cmd = cmd
#         self.arm_cmd_pub.publish(self.gripper_command)
    
#     def panTiltControl(self, pitch, yaw, speed):
#         pan_tilt_deg_cmd = PanTiltCmdDeg()
#         pan_tilt_deg_cmd.pitch = pitch
#         pan_tilt_deg_cmd.yaw = yaw
#         pan_tilt_deg_cmd.speed = speed
#         self.pantil_pub.publish(pan_tilt_deg_cmd)

#     def armPublisher(self):
#         arm_cmd = Bool()
#         arm_cmd.data = True
#         self.arm_pub.publish(arm_cmd)

#     def quaternion_from_euler(ai, aj, ak):
#         ai /= 2.0
#         aj /= 2.0
#         ak /= 2.0
#         ci = math.cos(ai)
#         si = math.sin(ai)
#         cj = math.cos(aj)
#         sj = math.sin(aj)
#         ck = math.cos(ak)
#         sk = math.sin(ak)
#         cc = ci*ck
#         cs = ci*sk
#         sc = si*ck
#         ss = si*sk

#         q = np.empty((4, ))
#         q[0] = cj*sc - sj*cs
#         q[1] = cj*ss + sj*cc
#         q[2] = cj*cs - sj*sc
#         q[3] = cj*cc + sj*ss

#         return q
    
#     def kinematics(robot,joint_group):
#         fk = robot.fkine(joint_group, end=robot[11], start=robot[0])
#         return fk.t
    
#     def inverseKinematics(self,pose):
#         tpos = SE3(pose[0], pose[1], pose[2])
#         ik_sol = self.robot.ikine_LM(tpos, end=self.robot[11])
#         return ik_sol.q.tolist()

#     def matrix_control(self, T_sd, custom_guess: list[float]=None, execute: bool=True):
#         if custom_guess is None:
#             initial_guesses = self.initial_guesses
#         else:
#             initial_guesses = [custom_guess]

#         for guess in initial_guesses:

#             thetalist = np.array(guess).copy()
#             i = 0
#             maxiterations = 400
#             Tsb = mr.FKinSpace(self.robot_des.M, self.robot_des.Slist, thetalist)
#             err = Tsb[0:3, 3] - T_sd[0:3, 3]
#             len0 = 0.07
#             len = (err[0] ** 2 + err[1] ** 2) ** 0.5 * np.sign(err[0]) - len0
#             step = 0.005
#             while (err[2] > 0.005 or abs(len) > 0.005) and i < maxiterations:
#                 print('err: ', err)
#                 print('len: ', len)
#                 if abs(len) > 0.002:
#                     if len < 0:
#                         if thetalist[2] < 0:
#                             if thetalist[1] < 0.9:
#                                 thetalist = thetalist + np.array([0.0, step, -step, 0.0])
#                             print('strech')
#                         else:
#                             thetalist = thetalist + np.array([0.0, 0.0, -step, step])
#                     else:
#                         thetalist = thetalist - np.array([0.0, 0.0, -step, step])
#                 if abs(err[2]) > 0.002:
#                     if err[2] < 0:
#                         thetalist = thetalist + np.array([0.0, 0.0, -step, -step])
#                     else:
#                         thetalist = thetalist - np.array([0.0, 0.0, -step, -step])
#                 Tsb = mr.FKinSpace(self.robot_des.M, self.robot_des.Slist, thetalist)
#                 err = Tsb[0:3, 3] - T_sd[0:3, 3]
#                 len = (err[0] ** 2 + err[1] ** 2) ** 0.5 * np.sign(err[0]) - len0
#                 i = i + 1
#                 print(i)
#             return thetalist, True

#     def joint_to_pose(self, joint_state):
#         return mr.FKinSpace(self.robot_des.M, self.robot_des.Slist, joint_state)
    
#     def controllerCallBack(self):
#         if self.m_state == FSM.IDLE.m_state:
#             self.get_logger().info('IDLE state for arm') 
#             self.armController(armControl.Home.m_pos)

#             self.panTiltControl(yaw=0.0,pitch=22.0,speed=5)
#             sleep(self.execute_time)

#             # marker2base = self.get_transform('base_link','marker_frame')
#             # marker2base = self.get_transform('px100/base_link','marker_frame')

#             # self.armController([0.0, -0.3, 0.9, -1.3])
#             # sleep(self.execute_time*2)
#             # self.armController([0.0,-0.1,0.3,0.0])
#             # sleep(self.execute_time)
#             # self.armController([0.0, -0.3, 0.9, -1.3])
#             # sleep(self.execute_time)
#             # self.m_state = FSM.IDLE.m_state
            
#             # marker2base = self.get_transform('base_link','marker_frame')
#             # if marker2base:
#             #     self.marker2base = marker2base
#             #     self.marker2base_Matrix = self.transform_to_matrix(marker2base)
#             #     roll,pitch,yaw = self.getRotation(marker2base)
#             #     print(f'Rotation: yaw = {yaw}, pitch = {pitch}, roll = {roll}')
#             # self.m_state = FSM.IDLE.m_state

#             if self.catch_action:
#                 self.m_state = FSM.INIT.m_state
#             else:
#                 self.m_state = FSM.IDLE.m_state

#         elif self.m_state == FSM.INIT.m_state:
#             self.get_logger().info('MOVE state for arm')
#             self.armController(armControl.INIT.m_pos)
#             sleep(self.execute_time)           
#             self.m_state = FSM.DETECTION.m_state

#         elif self.m_state == FSM.DETECTION.m_state:
#             self.get_logger().info('DETECTION state for arm')
#             marker2base = self.get_transform('base_link','marker_frame')
#             if marker2base:
#                 self.marker2base = marker2base
#                 self.marker2base_Matrix = self.transform_to_matrix(marker2base)
#                 safe_distance = 0.2 + 0.065
#                 targetByMarker = np.array([0.0, 0.0, safe_distance, 1.0])
#                 targetByBase = self.marker2base_Matrix @ targetByMarker

#                 print(f'NewTrans: x = {targetByBase[0]}, y = {targetByBase[1]}, z = {targetByBase[2]}')
#                 relative = [targetByBase[0], targetByBase[1]]

#                 relative = [self.marker2base_Matrix[0,3], 
#                             self.marker2base_Matrix[1,3]]
#                 angle = np.arctan2(relative[1], relative[0])
#                 print('position: ', relative, 'angle: ', angle)

#                 if abs(angle) < np.deg2rad(3.0):
#                     self.move_cmd.angular.z = 0.0
#                     self.cmd_pub.publish(self.move_cmd)
#                     self.posdiff = math.sqrt(targetByBase[0]**2 + targetByBase[1]**2)
#                     self.m_state = FSM.ADJUSTTRANSLATION.m_state        
#                 else:
#                     self.get_logger().warn('DETECTION: Continue detection')
#                     z = angle / 3
#                     self.move_cmd.angular.z = z
#                     print('z: ', z)
#                     self.cmd_pub.publish(self.move_cmd)
#                     self.m_state = FSM.DETECTION.m_state
#             else:
#                 self.get_logger().warn('Failed to get transform from marker to base')
#                 self.move_cmd.angular.z = 0.01
#                 self.cmd_pub.publish(self.move_cmd)
#                 self.m_state = FSM.DETECTION.m_state

        
                
#         elif self.m_state == FSM.NAVIGATION.m_state:  

#             self.m_state = FSM.REACH.m_state
            
#         elif self.m_state == FSM.REACH.m_state:

#             self.armController([1.0, 0.0, 0.8, -1.3])
#             sleep(self.execute_time*2)
#             self.gripperControl(1.0)
#             sleep(self.execute_time*2)

#             # angle = np.arctan2(self.marker2base_Matrix[1, 0], self.marker2base_Matrix[0, 0])
#             angle = np.arctan2(self.marker2base_Matrix[1, 2], -self.marker2base_Matrix[2, 2])
#             self.armController([angle, -0.3, 0.9, -1.3])
#             # sleep(self.execute_time*2)


#             guess2 = [angle, -0.1, 0.3, 0.0]
#             mlist, mflag = self.matrix_control(self.marker2base_Matrix, custom_guess=guess2)
#             self.fk = self.joint_to_pose(mlist)

#             self.armController([mlist[0], mlist[1], mlist[2], mlist[3]])
#             # self.armController([angle, -0.1, 0.3, 0.0])
#             # self.armController([0.0, -0.1, 0.3, 0.0])
#             sleep(self.execute_time*2)

#             self.m_state = FSM.GRASP.m_state
            

#         elif self.m_state == FSM.GRASP.m_state:
#             self.get_logger().info('GRASP state')
#             self.gripperControl(0.6)
#             sleep(self.execute_time)
#             self.armController(armControl.ToGrasp.m_pos)
#             sleep(self.execute_time)
#             if self.release_action:
#                 self.m_state = FSM.RELEASE.m_state
#             else:
#                 self.m_state = FSM.GRASP.m_state
#         elif self.m_state == FSM.RELEASE.m_state:
#             self.get_logger().info('GRASP state')
#             self.gripperControl(1.0)
#             sleep(self.execute_time)
#             self.armController(armControl.Home.m_pos)
#             self.m_state = FSM.IDLE.m_state


# def main():
#     rclpy.init(args=None)
#     controller = ArmController()
#     rclpy.spin(controller)
#     rclpy.shutdown()

# if __name__ == '__main__':
#     main()
