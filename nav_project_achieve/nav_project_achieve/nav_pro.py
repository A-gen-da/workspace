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
        self.publisher_ = self.create_publisher(Bool, '/navigation_status', 10)
        self.subscription_detect = self.create_subscription(
            Bool,
            '/red_detection_status',
            self.detector_callback,
            10)
        self.subscription_arm = self.create_subscription(
            Bool,
            '/arm',
            self.get_kuai_callback, 
            10)
        self.subscription_detect  # prevent unused variable warning
        self.flag_pause = False
        self.navigator = BasicNavigator()
        self.fl_getkuai = False
        self.count_red = 0

    def detector_callback(self, msg):
        self.get_logger().info(f'Received red detector status: {msg.data}')
        if msg.data:
            self.count_red = 0
            self.flag_pause = True
        elif msg.data == False:
            self.count_red = self.count_red + 1
            if (self.count_red >= 20):
                self.flag_pause = False  
    def get_kuai_callback(self,msg):
        self.get_logger().info(f'Received arm state: {msg.data}')
        if msg.data:
            self.fl_getkuai = True
        else :
            self.fl_getkuai = False
    def publish_arrive_goal_point(self):
        msg = Bool()
        msg.data = True
        self.publisher_.publish(msg)
    def goto_goal_pose(self,pose):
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
            self.publish_arrive_goal_point()
            count = count + 1
            if count == 50:
                break
            time.sleep(0.01)
        # while self.fl_getkuai == False:
        #     time.sleep(1)
        self.goto_goal_pose(Point_state3)
        time.sleep(3)
        while True:
            if self.flag_pause == False:
                break
        self.goto_goal_pose(Point_release)
        count = 0 
        while True:
            self.publish_arrive_goal_point()
            count = count + 1
            if count == 50:
                break
            time.sleep(0.01)
        time.sleep(5)
        self.goto_goal_pose(Point_stop)
        time.sleep(10)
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
