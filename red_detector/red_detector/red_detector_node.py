import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Bool
from cv_bridge import CvBridge
import cv2
import numpy as np

class RedDetectorNode(Node):
    def __init__(self):
        
        super().__init__('red_detector')
        self.subscription = self.create_subscription(
            Image,
            '/camera/camera/color/image_raw',  # 根据你的话题名来调整
            self.image_callback,
            10
        )
        self.publisher = self.create_publisher(Bool, 'red_detection_status', 10)
        self.bridge = CvBridge()
        self.red_detected = False

    def image_callback(self, msg):
        # 使用cv_bridge将ROS的Image消息转换为OpenCV的图像
        cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # 转换为HSV色彩空间以便更容易地检测红色
        hsv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

        # 设置红色的HSV范围
        lower_red1 = np.array([0, 120, 70])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 120, 70])
        upper_red2 = np.array([180, 255, 255])

        # 创建红色掩码
        mask1 = cv2.inRange(hsv_image, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv_image, lower_red2, upper_red2)
        mask = cv2.bitwise_or(mask1, mask2)

        # 计算红色区域的总像素数量
        if np.sum(mask) > 10000:  # 阈值可以根据需要调整
            if not self.red_detected:
                self.get_logger().info("Red color detected!")
                self.red_detected = True

        else:
            if self.red_detected:
                self.get_logger().info("Red color lost.")
                self.red_detected = False

        self.publish_detection_status()

    def publish_detection_status(self):
        # 发布红色检测状态的布尔消息
        msg = Bool()
        msg.data = self.red_detected
        self.publisher.publish(msg)
        self.get_logger().info(f"Published: {'True' if self.red_detected else 'False'}")

def main(args = None):
    rclpy.init(args = args)
    node = RedDetectorNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
