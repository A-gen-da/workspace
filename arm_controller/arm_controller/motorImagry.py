import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from interbotix_xs_msgs.msg import JointSingleCommand, JointGroupCommand
from sensor_msgs.msg import JointState
from tf2_ros import TransformListener, Buffer
from geometry_msgs.msg import TransformStamped
import roboticstoolbox as rtb
import numpy as np
import queue
from time import sleep

class ArmController(Node):
    def __init__(self):
        super().__init__("ArmController")
        
        self.arm_cmd_pub = self.create_publisher(JointSingleCommand, "/px100/commands/joint_single", 10)
        self.arm_group_pub = self.create_publisher(JointGroupCommand, "/px100/commands/joint_group", 10)
        
        # self.arm_timer_pub = self.create_timer(0.1, self.timer_cb)
        
        # self.joint_states_sub = self.create_subscription(JointState, "/joint_states", self.joint_states_cb, 10)
        
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        
        self.target_buffer = queue.Queue(maxsize=10)
        self.target_position = []
        self.current_position = []

        self.arm_group_command = JointGroupCommand()
        self.arm_group_command.name = "arm"
        self.arm_group_command.cmd = [0.0, -0.3, 0.8, 1.0]

        self.gripper_command = JointSingleCommand()
        self.gripper_command.name = "gripper"
        self.gripper_command.cmd = 0.0

        self._joint_pos = []
        self._cnt = 0
        self.robot = rtb.models.px100()

        # 订阅 processed_inference_results 话题
        self.inference_results_sub = self.create_subscription(
            String,
            'processed_inference_results',
            self.listener_callback,
            10
        )

    def listener_callback(self, msg):
        """Callback to process the received message and control arm movement"""
        try:
            result = int(msg.data)  # Convert message to integer
            self.get_logger().info(f"Received result: {result}")

            if result == 0:
                self.move_arm_left()
            elif result == 1:
                self.move_arm_right()
            else:
                self.get_logger().warn(f"Received invalid result: {result}. No action taken.")

        except ValueError:
            self.get_logger().error(f"Error parsing the message: {msg.data}. Expected an integer.")

    def move_arm_left(self):
        """Move the arm to the left by adjusting the joint angles"""
        self.get_logger().info("Moving the arm left.")
        # Adjust the joint angles to move the arm left
        self.arm_group_command.cmd = [1.0, -0.2, 0.8, 0.0]  # Example joint values for left movement
        self.arm_group_pub.publish(self.arm_group_command)

    def move_arm_right(self):
        """Move the arm to the right by adjusting the joint angles"""
        self.get_logger().info("Moving the arm right.")
        # Adjust the joint angles to move the arm right
        self.arm_group_command.cmd = [-1.0, -0.2, 0.8, 0.0]  # Example joint values for right movement
        self.arm_group_pub.publish(self.arm_group_command)

    # def joint_states_cb(self, msg):
    #     if len(msg.name) == 7:
    #         self._joint_pos.clear()
    #         for i in range(4):
    #             self._joint_pos.append(msg.position[i])
    #         self.getCurrent(self._joint_pos)

    def get_transform(self, target_frame: str, source_frame: str):
        try:
            transform = self.tf_buffer.lookup_transform(target_frame, source_frame, rclpy.time.Time())
            return transform
        except Exception as e:
            self.get_logger().warn(f"Failed to get transform: {e}")
            return None

    def getTranslation(self,t):
        return [t.transform.translation.x, t.transform.translation.y, t.transform.translation.z]

    def kinematics(self, robot, target_position, q_init=None, learning_rate=0.08, threshold=1e-2, max_iterations=1000):
        if q_init is None:
            q_init = np.zeros(4)
        tpos = SE3(*target_position)
        q_current = q_init

        for i in range(max_iterations):
            fk_current = robot.fkine(q_current, end=robot[11], start=robot[0])
            current_position = fk_current.t
            error = tpos.t - current_position
            error_norm = np.linalg.norm(error)
            if error_norm < threshold:
                break
            J = robot.jacobe(q_current, end=robot[11], start=robot[0])[:3, :]
            dq = learning_rate * J.T @ error
            q_current += dq[:4]
        
        fk_final = robot.fkine(q_current, end=robot[11], start=robot[0])
        final_position = fk_final.t
        return q_current.tolist()

    def timer_cb(self):
        marker2px100 = self.get_transform('px100/base_link', 'marker_frame')
        
        if marker2px100:
            translation = self.getTranslation(marker2px100)

            if not self.target_buffer.full():
                self.target_buffer.put(translation)
            
            self.getTarget()
            target_position = self.target_position

            joint_group = self.kinematics(self.robot, target_position)
            
            if joint_group is not None:
                self.arm_group_command.cmd = joint_group
            
            self.arm_group_pub.publish(self.arm_group_command)
            self.move_gripper()
            self._cnt += 1

    def move_gripper(self):
        error = 0
        if self.current_position is not None and self.target_position is not None:
            for i in range(3):
                error += np.abs(self.current_position[i] - self.target_position[i])

            if error < 1e-1:
                self.gripper_command.cmd = 1.0
                self.arm_cmd_pub.publish(self.gripper_command)
                sleep(2)
                self.gripper_command.cmd = 0.8
                self.arm_cmd_pub.publish(self.gripper_command)

def main():
    rclpy.init(args=None)
    controller = ArmController()
    rclpy.spin(controller)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
