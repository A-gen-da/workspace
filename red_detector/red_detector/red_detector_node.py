import cv2
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Bool
from cv_bridge import CvBridge
import cv2
import numpy as np
import easyocr
import time
import torch
from . import model, infer
from ament_index_python.packages import get_package_share_directory

class RedDetectorNode(Node):
    def __init__(self):
        
        super().__init__('red_detector')
        self.subscription = self.create_subscription(
            Image,
            '/camera/color/image_raw',  # 根据你的话题名来调整
            self.image_callback,
            10
        )
        self.publisher = self.create_publisher(Bool, '/red_detection_status', 10)

        self.green_begin = False
        self.green_sub = self.create_subscription(Bool,'/green_begin',self.green_begin_callback,10)
        self.bridge = CvBridge()
        self.red_detected = False
        self.ocr = easyocr.Reader(['en'])
        self.last_det = time.time()
        self.idx = 0
        net_path = get_package_share_directory('red_detector') + '/red_net'
        torch.serialization.add_safe_globals([model.LeNet])
        self.net = model.LeNet()
        self.net.load_state_dict(torch.load(net_path, weights_only = True))
        self.net.eval()
        self.symbol = False

    def green_begin_callback(self, msg):
        if msg.data:
            self.green_begin = True
        else:
            self.green_begin = False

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
        
        conts, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        roi_bounding = [cv2.boundingRect(cont) for cont in conts]
        roi_bounding = filter(lambda r: (r[2] * r[3] > 100 and 0.5 < r[2] / r[3] < 2), roi_bounding)
        roi = [cv_image[y:y+h, x:x+w] for (x, y, w, h) in roi_bounding]
        # for idx, img in enumerate(roi):
        #     cv2.imshow(f'{idx}', img)

        # record roi
        # for r in roi:
        #     cv2.imwrite(f'red_data/{self.idx}.png', r)
        #     self.idx += 1
        # print(self.idx)
        
        txt = [self.ocr.readtext(roi_, detail = 0) for roi_ in roi]

        txt = [t for tl in txt for t in tl]
        if 'STOP' in txt:
            print('stop')
            self.symbol = True
            self.red_detected = True
            self.last_det = time.time()
            self.get_logger().info('pub true(stop)')

        red_light = [infer.infer(self.net, r).detach().numpy()[0][1] for r in roi]
        #print(red_light)
        if len(red_light) != 0:
            light_rate = max(red_light)
            if light_rate > 0.8:
                self.red_detected = True
                self.last_det = time.time()
                self.get_logger().info('pub true(red light)')

        # roi_prop = [cv2.cvtColor(r, cv2.COLOR_BGR2GRAY) for r in roi if 0.6 < (r.shape[0] / r.shape[1]) < 1.5]
        # roi_prop_color = [r for r in roi if 0.6 < (r.shape[0] / r.shape[1]) < 1.5]
        # for (idx, r) in enumerate(roi_prop):
        #     # cv2.imshow(f'{idx}', roi_prop_color[idx])
        #     # cv2.waitKey(1)
        #     # print(r)
        #     r_circles = cv2.HoughCircles(r, cv2.HOUGH_GRADIENT, 1, r.shape[0] / 2,
        #                                  param1=100, param2=30, minRadius=1, maxRadius=30)
        #     if r_circles is not None:
        #         print('found red light circle')
        #         r_circles = np.uint16(np.around(r_circles))
        #         self.get_logger().info(f'detected {len(r_circles)}')
        #         self.red_detected = True
        #         self.last_det = time.time()
        #         break
        '''
        if self.green_begin:
            lower_green = np.array([45, 43, 46])
            upper_green = np.array([77, 255, 255])
            # 创建green掩码
            mask_green = cv2.inRange(hsv_image, lower_green, upper_green)
            conts_green, _ = cv2.findContours(mask_green, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
            self.get_logger().info(f'{len(conts_green)}')
            roi_bounding_green = [cv2.boundingRect(cont) for cont in conts_green]
            roi_bounding_green = filter(lambda r: (r[2] * r[3] > 50 and 0.5 < r[2] / r[3] < 2 and r[1] + r[3] < 0.4 * cv_image.shape[0]), roi_bounding_green)
            roi_green = [cv_image[y:y+h, x:x+w] for (x, y, w, h) in roi_bounding_green]
            # for idx, img in enumerate(roi_green):
            #for (idx, r) in enumerate(roi_green):
            #cv2.imshow(f'{idx}', r)
            #cv2.imwrite(f'green_data/{self.idx}.png', r)
            #self.idx += 1
            #self.get_logger().info(f'{self.idx}')
            green_light = []
            for r in roi_green:
                gr = infer.infer(self.net, r)
                
                green_light.append(gr[0][2])
                #self.get_logger().info(f'{gr}')
            #self.get_logger().info(f'{green_light}')
            if len(green_light) != 0:
                light_rate = max(green_light)
                if light_rate > 0.7:
                    #self.get_logger().info(f'{light_rate}')
                    self.red_detected = False
                    self.last_det = time.time()
                    self.get_logger().info('pub false(green light)')
        '''
        if time.time() - self.last_det > 2.5:# and self.symbol:
            #self.symbol = False
            self.red_detected = False
            self.get_logger().info('missing stop symbol?')
        #shape = cv_image.shape
        #filter(lambda c: 0 < c[0] < shape[1] and 0 < c[1] < shape[0],
        #       r_circles)

        #for m 
            
        #image = cv2.bitwise_and(cv_image, cv_image, mask = mask)
        #cv2.imshow('test', image)
        # [cv2.imshow(f"{idx}", roi_) for (idx, roi_) in enumerate(roi)]
        #cv2.waitKey(1)
        
        # 计算红色区域的总像素数量
        # if np.sum(mask) > 10000:  # 阈值可以根据需要调整
        #     if not self.red_detected:
        #         self.get_logger().info("Red color detected!")
        #         self.red_detected = True

        # else:
        #     if self.red_detected:
        #         self.get_logger().info("Red color lost.")
        #         self.red_detected = False

        self.publish_detection_status()
        

    def publish_detection_status(self):
        # 发布红色检测状态的布尔消息
        msg = Bool()
        msg.data = self.red_detected
        self.publisher.publish(msg)
        #self.get_logger().info(f"Published: {'True' if self.red_detected else 'False'}")

def main(args = None):
    rclpy.init(args = args)
    node = RedDetectorNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
