# import rclpy
# from rclpy.node import Node
# from interbotix_xs_msgs.msg import JointSingleCommand, JointGroupCommand
# from sensor_msgs.msg import JointState
# from tf2_ros import TransformListener, Buffer
# from geometry_msgs.msg import TransformStamped
# import roboticstoolbox as rtb
# from spatialmath import SE3
# import numpy as np
# from scipy.spatial.transform import Rotation as scipyR
# import queue
# from time import sleep

# class ArmController(Node):
#     def __init__(self):
#         super().__init__("ArmController")
        
#         self.arm_cmd_pub = self.create_publisher(JointSingleCommand, "/px100/commands/joint_single", 10)
#         self.arm_group_pub = self.create_publisher(JointGroupCommand, "/px100/commands/joint_group", 10)
        
#         self.arm_timer_pub = self.create_timer(0.1, self.timer_cb)
        
#         self.joint_states_sub = self.create_subscription(JointState, "/joint_states", self.joint_states_cb, 10)
        
#         self.tf_buffer = Buffer()
#         self.tf_listener = TransformListener(self.tf_buffer, self)
        
#         self.target_buffer = queue.Queue(maxsize=10)
#         self.target_position = []
#         self.current_position = []

#         self.arm_group_command = JointGroupCommand()
#         self.arm_group_command.name = "arm"
#         # self.arm_group_command.cmd = [0.0, 0.0, 0.0, 0.0]
#         self.arm_group_command.cmd = [1.0, 0.0, 0.0, 0.0]
#         # self.arm_group_command.cmd = [0.0, -0.3, 0.8, 1.0]

#         self.gripper_command = JointSingleCommand()
#         self.gripper_command.name = "gripper"
#         self.gripper_command.cmd = 0.0
#         # self.gripper_command.cmd = 1.0

#         self._joint_pos = []
#         self._cnt = 0
#         self.robot = rtb.models.px100()
        

#     def joint_states_cb(self, msg):
#         if len(msg.name) == 7:
#             self._joint_pos.clear()
#             for i in range(4):
#                 self._joint_pos.append(msg.position[i])
#             self.getCurrent(self._joint_pos)

#     def get_transform(self, target_frame: str, source_frame: str):
#         try:
#             transform = self.tf_buffer.lookup_transform(target_frame, source_frame, rclpy.time.Time())
#             print(f'x = {transform.transform.translation.x},y = {transform.transform.translation.y},z = {transform.transform.translation.z}')
#             return transform
#         except Exception as e:
#             self.get_logger().warn(f"Failed to get transform: {e}")
#             return None

#     def getTranslation(self,t):
#         return [t.transform.translation.x, t.transform.translation.y, t.transform.translation.z]
    
#         camera_frame_pos_msg = t.transform.translation
#         camera_frame_rot_msg = t.transform.rotation
#         camera_frame_quat = np.array([ camera_frame_rot_msg.x, camera_frame_rot_msg.y, camera_frame_rot_msg.z, camera_frame_rot_msg.w ])
#         camera_frame_pos = np.array([ camera_frame_pos_msg.x, camera_frame_pos_msg.y, camera_frame_pos_msg.z ])
#         # Rotation matrix
#         R = scipyR.from_quat(camera_frame_quat).as_matrix()
#         # Construct the corresponding homogeneous transformation matrix
#         T = np.eye(4)  # Initialize homogeneous transformation matrix
#         T[0:3, 0:3] = R
#         T[0:3, 3] = camera_frame_pos
#         T[3, 3] = 1.
#         # Compute the transformed target position wrt arm base frame 
#         # target_pos_wrt_arm_frame = T @ self.target_pos_wrt_camera_frame_tilde

#         # self.get_logger().info('target_pos_wrt_arm_frame: {}'.format(T[:3]))
#         return [[0],target_pos_wrt_arm_frame[1],target_pos_wrt_arm_frame[2]]
    
#     @staticmethod
#     def kinematics(robot, target_position, q_init=None, learning_rate=0.08, threshold=1e-2, max_iterations=1000):
#         if q_init is None:
#             q_init = np.zeros(4)
#         tpos = SE3(*target_position)
#         q_current = q_init

#         for i in range(max_iterations):
#             fk_current = robot.fkine(q_current, end=robot[11], start=robot[0])
#             current_position = fk_current.t
#             error = tpos.t - current_position
#             error_norm = np.linalg.norm(error)
#             print(f"Iteration {i + 1}, Error Norm: {error_norm}")
#             if error_norm < threshold:
#                 print("Converged to a solution!")
#                 break
#             J = robot.jacobe(q_current, end=robot[11], start=robot[0])[:3, :]
#             dq = learning_rate * J.T @ error
#             q_current += dq[:4]
        
#         fk_final = robot.fkine(q_current, end=robot[11], start=robot[0])
#         final_position = fk_final.t
#         print(f"Final Joint Angles (q): {q_current}")
#         print(f"Target Position (tpos): {target_position}")
#         print(f"Final Position (fk): {final_position}")
        
#         return q_current.tolist()

#     @staticmethod
#     def inverse_kinematics(target_position):
#         robot = rtb.models.px100()

#         tx = target_position[0]
#         ty = target_position[1]
#         tz = target_position[2]

#         # tx = 0.4
#         # ty = 0.0
#         # tz = 0.0
#         tpos = SE3(tx, ty, tz)

#         # robot[11] is the index of ee_gripper_link in the urdf
#         ik_sol = robot.ikine_LM(tpos, end=robot[11])

#         if ik_sol.success:
#             print("Valid Solution: {}".format(ik_sol.q))
#             print("Type of solution:", type(ik_sol.q))
#             print("Type of solution:", type(ik_sol.q.tolist()))
#             return ik_sol.q.tolist()
#             # Uncomment the following lines to validate the solution
#             # print("FK Validation:")
#             # fk_val = robot.fkine(np.array( [0, 0, 0, 0] ), end=robot[11], start=robot[0])
#             # print(fk_val.t)
#         else:
#             print("Invalid Input!!!")
#             return None

#     def getTarget(self):
        
#         positions = list(self.target_buffer.queue)
#         avg_x = sum(pos[0] for pos in positions) / len(positions)
#         avg_y = sum(pos[1] for pos in positions) / len(positions)
#         avg_z = sum(pos[2] for pos in positions) / len(positions)

#         self.target_position = [avg_x, avg_y, avg_z]

#     def getCurrent(self,current_joint):
#         fk_val = self.robot.fkine(np.array(current_joint), end=self.robot[11], start=self.robot[0])
#         self.current_position = fk_val.t.tolist()
#         print(f"Current Position : {self.current_position}")

#     def timer_cb(self):
#         marker2px100 = self.get_transform('px100/base_link', 'marker_frame')
        
#         if marker2px100:
#             translation = self.getTranslation(marker2px100)

#             if(not self.target_buffer.full()):
#                 self.target_buffer.put(translation)
#                 print(f"translation: x = {translation[0]}, y = {translation[1]} z = {translation[2]}")
            
#             self.getTarget()
#             target_position = self.target_position
#             print(f"target_position: x = {translation[0]}, y = {translation[1]} z = {translation[2]}")

#             # target_position = translation
#             # tmp = self.inverse_kinematics(target_position)
#             joint_group = self.kinematics(self.robot, target_position)
            
#             if joint_group is not None:
#                 # print("Valid Solution: {}".format(joint_group))
#                 self.arm_group_command.cmd = joint_group
            
#             self.arm_group_pub.publish(self.arm_group_command)
#             self.move_gripper()
#             # self.arm_cmd_pub.publish(self.gripper_command)
#             self._cnt += 1

#             if self._cnt % 10 == 0:
#                 if len(self._joint_pos) == 4:
#                     print(self._joint_pos)

#     def move_gripper(self):
#         error = 0
#         if self.current_position is not None and self.target_position is not None:
#             for i in range(3):
#                 error += np.abs(self.current_position[i] - self.target_position[i])

#             if error < 1e-1:
#                 self.gripper_command.cmd = 1.0
#                 self.arm_cmd_pub.publish(self.gripper_command)
#                 sleep(2)
#                 self.gripper_command.cmd = 0.8
#                 self.arm_cmd_pub.publish(self.gripper_command)

# def main():
#     rclpy.init(args=None)
#     controller = ArmController()
#     rclpy.spin(controller)
#     rclpy.shutdown()

# if __name__ == '__main__':
#     main()



# import rclpy
# from rclpy.node import Node
# from interbotix_xs_msgs.msg import JointSingleCommand, JointGroupCommand
# from tf_transformations import euler_from_quaternion
# from pan_tilt_msgs.msg import PanTiltCmdDeg
# from sensor_msgs.msg import JointState
# from tf2_ros import TransformListener, Buffer
# from geometry_msgs.msg import TransformStamped
# import roboticstoolbox as rtb
# from spatialmath import SE3
# import numpy as np
# from scipy.spatial.transform import Rotation as scipyR
# import queue
# from geometry_msgs.msg import Twist
# from time import sleep
# from enum import Enum
# import math

# class armControl(Enum):
#     Home = [1.5, -0.2, 0.0, 0.0]
#     INIT = [1.5, -0.2, 0.0, 0.0]
#     ToGrasp = [0.0, -0.2, 0.0 , 0.0]

#     def __init__(self,m_pos):
#         self.m_pos = m_pos

# class FSM(Enum):
#     IDLE = 0
#     INIT = 1
#     ADJUSTROTATION = 2
#     ADJUSTTRANSLATION = 3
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
#         self.vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        
#         self.arm_timer_pub = self.create_timer(0.1, self.controllerCallBack)
        
#         # self.joint_states_sub = self.create_subscription(JointState, "/joint_states", self.joint_states_cb, 10)
        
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

#         self.posdiff = 0.0

#         self.posTarget = None
#         self.solver = rtb.IK_LM()

#         self._joint_pos = []
#         self._cnt = 0
#         self.robot = rtb.models.px100()

#         self.m_state = FSM.IDLE.m_state    # "IDLE" "MOVE" "GRASP" "RELEASE"
#         self.execute_time = 2.5
#         # self.yaw_low_limit = -1.63
#         # self.yaw_high_limit = -1.55
#         # self.yaw_target = -1.59

#         self.yaw_low_limit = 1.6
#         self.yaw_high_limit = 1.7
#         self.yaw_target = 1.65
#     # def joint_states_cb(self, msg):
#     #     if len(msg.name) == 7:
#     #         self._joint_pos.clear()
#     #         for i in range(4):
#     #             self._joint_pos.append(msg.position[i])
#     #         self.getCurrent(self._joint_pos)

#     def get_transform(self, source_frame: str, target_frame: str):
#         try:
#             transform = self.tf_buffer.lookup_transform(source_frame, target_frame, rclpy.time.Time())
#             translation = transform.transform.translation
#             rotation = transform.transform.rotation
            
#             # Extract translation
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
    
    
#     def getRotation(self,tf,mode = 'euler'):
#         if mode == 'quaternion':
#             return [tf.transform.rotation.x, tf.transform.rotation.y, tf.transform.rotation.z, tf.transform.rotation.w]
#         else:
#             q = (tf.transform.rotation.x, tf.transform.rotation.y, tf.transform.rotation.z, tf.transform.rotation.w)
#             return euler_from_quaternion(q)
    
#     def getPose(self,tf):
#         return [tf.transform.translation.x, tf.transform.translation.y, tf.transform.translation.z, \
#                 tf.transform.rotation.x, tf.transform.rotation.y, tf.transform.rotation.z, tf.transform.rotation.w]
    
#     def armController(self,joint_group):
#         print(joint_group)
#         print(type(joint_group))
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
    
#     def odomControl(self, linear_x=0.0, angular_z=0.0):
#         msg = Twist()
#         msg.linear.x = linear_x
#         msg.linear.y = 0.0
#         msg.linear.z = 0.0
#         msg.angular.x = 0.0
#         msg.angular.y = 0.0
#         msg.angular.z = angular_z

#         self.vel_pub.publish(msg)
#         self.get_logger().info(f"Published: linear=({linear_x}),"
#                                f"angular=({angular_z})")
            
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
    
#     def distanceCal(self,posCurrent):
#         posCurrent = posCurrent
#         posTarget = self.posTarget
#         dx = posCurrent[0] - self.posTarget[0]
#         dy = posCurrent[1] - self.posTarget[1]
#         dz = posCurrent[2] - self.posTarget[2]
#         distance = math.sqrt(dx*dx + dy*dy + dz*dz)
#         return distance
    
#     def kinematics(robot,joint_group):
#         fk = robot.fkine(joint_group, end=robot[11], start=robot[0])
#         return fk.t
    
#     def inverseKinematics(self,pose):
#         tpos = SE3(pose[0], pose[1], pose[2])
#         ik_sol = self.robot.ikine_LM(tpos, end=self.robot[11])
#         return ik_sol.q.tolist()

#     def moveControl(self, robot, target_position, q_init=None, learning_rate=0.08, threshold=1e-2, max_iterations=1000):
#         try:
#             if q_init is None:
#                 q_init = np.zeros(4)
#             tpos = SE3(*target_position)
#             q_current = q_init

#             for i in range(max_iterations):
#                 fk_current = robot.fkine(q_current, end=robot[11], start=robot[0])
#                 current_position = fk_current.t
#                 error = tpos.t - current_position
#                 error_norm = np.linalg.norm(error)
#                 if error_norm < threshold:
#                     self.get_logger().info("Converged to a solution!")
#                     break
#                 J = robot.jacobe(q_current, end=robot[11], start=robot[0])[:3, :]
#                 dq = learning_rate * J.T @ error
#                 q_current += dq[:4]

#             return q_current.tolist()
#         except Exception as e:
#             self.get_logger().error(f"Error in moveControl: {e}")
#             return None

#     def controllerCallBack(self):
#         if self.m_state == FSM.IDLE.m_state:
#             self.get_logger().info('IDLE state for arm') 
#             self.armController(armControl.Home.m_pos)

#             self.panTiltControl(yaw=0.0,pitch=15.0,speed=5)

#             sleep(self.execute_time*2)

#             # test
#             # self.odomControl(linear_x=0.0,angular_z=1.57)
#             # sleep(self.execute_time*2)
#             # self.odomControl(linear_x=0.0,angular_z=1.57)
#             # sleep(self.execute_time*2)
#             # self.odomControl(linear_x=0.1,angular_z=0.0)
#             # sleep(self.execute_time*2)

#             self.m_state = FSM.INIT.m_state

#         elif self.m_state == FSM.INIT.m_state:
#             self.get_logger().info('MOVE state for arm')
#             self.armController(armControl.INIT.m_pos)
#             sleep(self.execute_time)

#             marker2base = self.get_transform('px100/base_link','marker_frame')
#             self.m_state = FSM.IDLE.m_state
#             # self.m_state = FSM.ADJUSTROTATION.m_state

#         elif self.m_state == FSM.ADJUSTROTATION.m_state:
#             self.get_logger().info('ADJUST ROTATION state for arm')
#             # intimarker2base = self.get_transform('marker_frame','px100/base_link')

#             marker2base = self.get_transform('px100/base_link','marker_frame')
#             if marker2base:
#                 self.marker2base = marker2base
                
#                 _,_,yaw = self.getRotation(marker2base)

#                 self.marker2baseYaw = yaw

#                 if (yaw < self.yaw_low_limit or yaw > self.yaw_high_limit): 
#                     diff_yaw = self.yaw_target-yaw
#                     self.odomControl(angular_z=diff_yaw)
#                     sleep(self.execute_time*2)
#                     self.m_state = FSM.ADJUSTTRANSLATION.m_state
#                     self.get_logger().warn('Continue rotation adjustment')
#                 else:
#                     tvecM2B = self.getTranslation(marker2base)
#                     self.m_state = FSM.ADJUSTROTATION.m_state
#                     self.posdiff = tvecM2B[1]
#             else:
#                 self.get_logger().warn('Failed to get transform from marker to base')
#                 self.m_state = FSM.ADJUSTROTATION.m_state

#         elif self.m_state == FSM.ADJUSTTRANSLATION.m_state:
#             self.get_logger().info('ADJUST TRANSLATION state for arm')

#             if(self.posdiff > 0.01):
#                 self.odomControl(linear_x=0.0,angular_z=1.57)
#                 sleep(self.execute_time*2)
#                 self.odemControl(linear_x=self.posdiff,angular_z=0)
#                 sleep(self.execute_time*2)
#                 self.odomControl(linear_x=0.0,angular_z=-1.57)
#                 sleep(self.execute_time*2)

#             elif(self.posdiff < -0.01):
#                 self.odomControl(linear_x=0.0,angular_z=-1.57)
#                 sleep(self.execute_time*2)
#                 self.odemControl(linear_x=self.posdiff,angular_z=0)
#                 sleep(self.execute_time*2)
#                 self.odomControl(linear_x=0.0,angular_z=1.57)
#                 sleep(self.execute_time*2)

#             marker2base = self.get_transform('px100/base_link','marker_frame')
#             if marker2base:
#                 self.marker2base = marker2base
                
#                 _,_,yaw = self.getRotation(self.marker2base)

#                 self.marker2baseYaw = yaw

#                 if (yaw < self.yaw_low_limit or yaw > self.yaw_high_limit): 
#                     self.get_logger().warn('Back to  rotation adjustment')
#                     self.m_state = FSM.ADJUSTROTATION.m_state
#                 else:
#                     self.posTarget = self.getTranslation(self.marker2base)
#                     self.m_state = FSM.REACH.m_state
#             else:
#                 self.get_logger().warn('Failed to get transform from marker to base')
#                 self.m_state = FSM.ADJUSTROTATION.m_state

#         elif self.m_state == FSM.REACH.m_state:
#             self.armController(armControl.ToGrasp.m_pos)
#             sleep(self.execute_time)
#             # self.armController([0.0, -0.3, 0.0, 1.0])
#             # sleep(self.execute_time)
#             # self.armController([0.0, -0.3, 0.5, 1.0])
#             # sleep(self.execute_time)
#             # self.armController([0.0, -0.3, 0.0, -1.0])
#             # sleep(self.execute_time)
#             # self.armController(armControl.ToGrasp.m_pos)
#             # sleep(self.execute_time)

#             # marker2base = self.get_transform('px100/base_link','marker_frame')
#             gripper2base = self.get_transform('px100/base_link','px100/ee_gripper_link')
            
#             if gripper2base:
#                 self.get_logger().info('REACH state')
#                 self.gripper2base = gripper2base
#                 tvecG2B = self.getTranslation(gripper2base)
#                 # rvecG2B = self.getRotation(gripper2base)

#                 # currentPose = self.getPose(gripper2base)
#                 # q_current = self.inverseKinematics(currentPose)
#                 q_current = self.inverseKinematics(self.posTarget)
#                 # joint_group = self.moveControl(self.robot, self.posTarget, q_current)
#                 # self.armController(joint_group)
                
#                 self.armController(q_current)
#                 sleep(self.execute_time*4)

#                 # gripper2base = self.get_transform('px100/base_link','px100/ee_arm_link')
#                 # gripper2base = self.get_transform('px100/base_link','px100/ee_gripper_link')
#                 # gripper2base = self.get_transform('px100/ee_gripper_link','px100/base_link')

#                 # posCurrent = self.getTranslation(gripper2base)

#                 # if self.distanceCal(posCurrent) < 1e-1:
#                 #     self.m_state = FSM.GRASP.m_state
#                 # else:
#                 #     self.m_state = FSM.REACH.m_state
#                 #     self.get_logger().info('continue REACH state')
#                 self.m_state = FSM.GRASP.m_state
#             else:
#                 self.get_logger().warn('Failed to get transform from gripper to base')
#                 self.m_state = FSM.REACH.m_state

#         elif self.m_state == FSM.GRASP.m_state:
#             self.get_logger().info('GRASP state')
#             self.gripperControl(0.5)
#             sleep(self.execute_time)
#             self.m_state = FSM.RELEASE.m_state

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
