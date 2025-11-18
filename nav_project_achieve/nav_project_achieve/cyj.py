from nav_project_achieve.define_point import *
from std_msgs.msg import Bool
from rclpy.action import ActionClient
from rclpy.executors import MultiThreadedExecutor
import time 
def rclpySpin(controller):
    rclpy.spin(controller)

class Navigation(Node):
    def __init__(self):
        super().__init__('nav')
        self.publisher_catch = self.create_publisher(Bool, '/navigation_catch', 10)
        self.publisher_release = self.create_publisher(Bool, '/navigation_release', 10)
        self.green_begin_pub = self.create_publisher(Bool, '/green_begin', 10)
        # self.position_publisher = self.create_publisher(PoseStamped, '/robot_position', 10)
        
        # self.go_pose_subscriper = self.create_subscription(PoseStamped, '/go_position', self.go_position_callback,10)
        self.subscription_detect = self.create_subscription(Bool,'/red_detection_status',self.detector_callback,10)
        # self.subscription_arm = self.create_subscription(Bool,'/arm',self.get_kuai_callback, 10)
        self.subCatchNavigation = self.create_subscription(Bool,'/catch_pose_finish',self.catch_pos_callback,10)
        self.subRelease = self.create_subscription(Bool,'/drop',self.release_callback,10)
        self.subscription_detect  # prevent unused variable warning
        # self.subscription_arm
        self.subCatchNavigation
        self.subRelease
        
        self.flag_pause = False
        self.navigator = BasicNavigator()
        # self.fl_getkuai = False
        self.isCatchFinish = False
        self.isReleaseFinish = False
        self.count_red = 0
        self.catchPose = PoseStamped()

        self.create_timer(0.1, self.publish_robot_position)

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

    def detector_callback(self, msg):
        self.get_logger().info(f'Received red detector status: {msg.data}')
        if msg.data:
            self.count_red = 0
            self.flag_pause = True
        elif msg.data == False:
            self.count_red = self.count_red + 1
            if (self.count_red >= 15):
                self.flag_pause = False  

    # def get_kuai_callback(self, msg):
    #     self.get_logger().info(f'Received arm state: {msg.data}')
    #     if msg.data:
    #         self.fl_getkuai = True
    #     else:
    #         self.fl_getkuai = False

    def catch_pos_callback(self,msg):
        self.get_logger().info(f'Received catch pose state: {msg.data}')
        if msg.data:
            self.isCatchFinish = True
        else :
            self.isCatchFinish = False
    def release_callback(self,msg):
        self.get_logger().info(f'Release already state: {msg.data}')
        if msg.data:
            self.isReleaseFinish = True
        else :
            self.isReleaseFinish = False

    def publish_catch(self):
        msg = Bool()
        msg.data = True
        self.publisher_catch.publish(msg)
    
    def publish_release(self):
        msg = Bool()
        msg.data = True
        self.publisher_release.publish(msg)
    

    def publish_green(self, data):
        msg = Bool()
        msg.data = data
        self.green_begin_pub.publish(msg)
    

    def publish_robot_position(self):
        try:
            trans = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
            
            position_msg = PoseStamped()
            position_msg.header.stamp = self.get_clock().now().to_msg()
            position_msg.header.frame_id = 'map'
            position_msg.pose.position.x = trans.transform.translation.x
            position_msg.pose.position.y = trans.transform.translation.y
            position_msg.pose.position.z = trans.transform.translation.z
            position_msg.pose.orientation = trans.transform.rotation
            
            self.position_publisher.publish(position_msg)
            self.get_logger().info(f'Published robot position: {position_msg}')
        except Exception as e:
            self.get_logger().warn(f'Failed to get transform: {e}')

    def go_position_callback(self, msg):
        self.get_logger().info(f"Received Position: {msg.pose.position}")
        self.get_logger().info(f"Received Orientation: {msg.pose.orientation}")
        
        self.catchPose.pose.postion.x = msg.pose.position.x
        self.catchPose.pose.postion.y = msg.pose.position.y
        self.catchPose.pose.postion.z = msg.pose.position.z

        self.catchPose.pose.orientation.x = msg.pose.orientation.x
        self.catchPose.pose.orientation.y = msg.pose.orientation.y
        self.catchPose.pose.orientation.z = msg.pose.orientation.z
        self.catchPose.pose.orientation.w = msg.pose.orientation.w
        
        self.get_logger().info(f"Updated Position: {msg.pose.position}")
        self.get_logger().info(f"Updated Orientation: {msg.pose.orientation}")
    
    def goto_goal_pose(self, pose):
        self.navigator.goToPose(pose)
        while not self.navigator.isTaskComplete():
            feedback = self.navigator.getFeedback()
            if feedback:
                # Some navigation timeout to demo cancellation
                if Duration.from_msg(feedback.navigation_time) > Duration(seconds=60.0):
                    self.navigator.cancelTask()
        # Do something depending on the return code
        result = self.navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            print('Goal reached')
        elif result == TaskResult.CANCELED:
            print('Goal was canceled!')
        elif result == TaskResult.FAILED:
            print('Goal failed!')
        else:
            print('Goal has an invalid return status!')

    def do_task(self):
        self.navigator.setInitialPose(Point_start)
        self.navigator.waitUntilNav2Active()
        self.goto_goal_pose(Point_state1)
        self.goto_goal_pose(Point_state11)
        time.sleep(3)
        while True: 
            if self.flag_pause == False:
                break
        self.goto_goal_pose(Point_red)
        self.goto_goal_pose(Point_state2)
        self.goto_goal_pose(Point_get)
        count = 0 
        while True:
            self.publish_catch()
            count = count + 1
            if count == 50:
                break
            time.sleep(0.01)
            
        while True:
            if self.isCatchFinish:
                break
        
        self.goto_goal_pose(Point_state3)
        # count = 0
        # while True:
        #     self.publish_green(True)
        #     count = count + 1
        #     if count == 15:
        #         break
        #     time.sleep(0.01)

        time.sleep(5)
        while True:
            if self.flag_pause == False:
                break
        
        # count = 0
        # while True:
        #     self.publish_green(False)
        #     count = count + 1
        #     if count == 15:
        #         break
        #     time.sleep(0.01)
        
        self.goto_goal_pose(Point_release)
        count = 0 
        while True:
            self.publish_release()
            count = count + 1
            if count == 50:
                break
            time.sleep(0.01)

        while True:
            if self.isReleaseFinish:
                break

        # time.sleep(10)
        self.goto_goal_pose(Point_stop)
        time.sleep(7)
        self.goto_goal_pose(Point_state4)
        self.goto_goal_pose(Point_start)

def main(args=None):
    rclpy.init(args=args)
    node = Navigation()

    # 使用多线程执行器来同时运行节点的do_task方法和事件循环
    executor = MultiThreadedExecutor()
    
    executor.add_node(node)

    # 在一个线程中运行do_task方法
    import threading
    thread = threading.Thread(target=node.do_task)
    thread.start()

    # 在主线程中启动事件循环
    try:
        executor.spin()
    except KeyboardInterrupt:
        node.get_logger().info('KeyboardInterrupt (SIGINT) caught')
    finally:
        # 关闭节点和执行器
        node.destroy_node()
        executor.shutdown()

    # 等待do_task线程结束
    thread.join()

if __name__ == '__main__':
    main()
