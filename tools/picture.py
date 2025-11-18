import cv2
import numpy as np

# 读取图像
image = cv2.imread("/home/tony/workspace/wjk_ws/src/iqr_tb4_ros/iqr_tb4_navigation/maps/map.pgm")
# 判断图像文件是否正确读取
if image is None:
    print("文件不存在.")
else:
    # 文件顺利读取, 首先输出一些基本信息，图像尺度信息
    print("原图像宽为", image.shape[1], ",高为", image.shape[0], ",通道数为", image.shape[2])
    cv2.imshow("image", image)
    # #cv2.waitKey(0)

    # 1.灰度图转换,默认的色彩空间是BGR
    src_gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    cv2.imshow("srcGray", src_gray)
    print("灰度图像宽为", src_gray.shape[1], ",高为", src_gray.shape[0], ",通道数为", 1)
    #cv2.waitKey(0)

    # 2.对灰度图像进行高斯滤波
    gaus3_image = cv2.GaussianBlur(src_gray, (3, 3), 2)
    cv2.imshow("Gaus3_image", gaus3_image)
    print("高斯滤波图像宽为", gaus3_image.shape[1], ",高为", gaus3_image.shape[0], ",通道数为", 1)
    #cv2.waitKey(0)

    # 3.canny算子检测边缘
    can_image = cv2.Canny(gaus3_image, 200, 350)
    cv2.imshow("srcGray_line", can_image)
    print("canny算子提线图像宽为", can_image.shape[1], ",高为", can_image.shape[0], ",通道数为", 1)
    #cv2.waitKey(0)

    # 4.检测后图像恢复3通道，并显示在原图像中
    dst = np.zeros_like(image)
    image1 = image.copy()
    dst[can_image > 0] = image1[can_image > 0]
    cv2.imshow("image_line", dst)
    #cv2.waitKey(0)

    image2 = image - dst
    cv2.imshow("image2", image2)
    #cv2.waitKey(0)

    # 5.遍历图片，阈值判断
    for i in range(image2.shape[0]):
        for j in range(image2.shape[1]):
            if np.all(image2[i, j] == image2[i, j, 0]):
                if 0 <= image2[i, j, 0] <= 55:
                    image2[i, j] = [0, 0, 0]
                elif 55 < image2[i, j, 0] < 170:
                    image2[i, j] = [128, 128, 128]

    cv2.imshow("image3", image2)
    gray_image = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY)
    print("image2_f", can_image.shape[1])
    cv2.imwrite("./map.pgm", gray_image)
    #cv2.waitKey(0)

    cv2.destroyAllWindows()