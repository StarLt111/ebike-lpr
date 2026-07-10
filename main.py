import cv2
import numpy as np
from matplotlib import pyplot as plt
import os
import math

import re
# import pytesseract

# import easyocr
# import ddddocr

from paddleocr import PaddleOCR


import tkinter as tk
from tkinter import filedialog
import os
os.environ['DISABLE_MODEL_SOURCE_CHECK'] = 'True'

class ImagePreprocessor:
    def __init__(self):
        self.input_path = ""
        self.file_name = ""
        self.output_path = "./output"

    def input_image(self,input_path):
        img = cv2.imread(input_path)
        if img is None:
            print("错误：无法读取图片")
            return None
        filename = os.path.basename(input_path)
        return img, filename
    
    def convex_hull(self,points):
        """计算凸包（Graham扫描算法简化版）"""
        if len(points) <= 1:
            return points
        
        # 找到最左下角的点
        start = min(points, key=lambda p: (p[1], p[0]))
        
        # 按极角排序
        def polar_angle(p):
            return math.atan2(p[1] - start[1], p[0] - start[0])
        
        sorted_points = sorted(points, key=polar_angle)
        
        # 简单的凸包计算（对于四边形足够）
        return sorted_points

    def quadrilateral_area_auto_order(self, points):
        """
        自动排序点后计算面积
        适用于任意顺序的4个点
        """
        if len(points) != 4:
            raise ValueError("需要恰好4个点")
        
        # 如果确保是凸四边形，可以排序
        ordered_points = self.convex_hull(points)
        
        # 计算面积
        area = 0
        n = len(ordered_points)
        
        for i in range(n):
            x1, y1 = ordered_points[i]
            x2, y2 = ordered_points[(i + 1) % n]
            area += x1 * y2 - x2 * y1
        
        return abs(area) / 2

    def denoise_image(self, img, filename, method='gaussian'):
        """
        图片去噪函数
        
        参数:
        input_path: 输入图片路径
        output_path: 输出图片路径（可选）
        method: 去噪方法，可选 'gaussian', 'median', 'bilateral', 'nlmeans'
        """
        
        # filename = os.path.basename(input_path)
        filename_without_ext = os.path.splitext(filename)[0]

        output_filename = f"{method}_{filename_without_ext}.jpg"
        output_path = os.path.join(self.output_path, output_filename)


        # 读取图片
        # img = cv2.imread(input_path)
        # if img is None:
        #     print("错误：无法读取图片")
        #     return None
        
        # 转换为RGB（如果使用matplotlib显示）
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        if method == 'gaussian':
            # 高斯模糊去噪
            denoised = cv2.GaussianBlur(img, (5, 5), 0)
        
        elif method == 'median':
            # 中值滤波去噪（对椒盐噪声效果好）
            denoised = cv2.medianBlur(img, 5)
        
        elif method == 'bilateral':
            # 双边滤波（保边去噪）
            denoised = cv2.bilateralFilter(img, 9, 75, 75)
        
        elif method == 'nlmeans':
            # 非局部均值去噪（效果较好但较慢）
            denoised = cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)
        
        else:
            print("未知方法，使用高斯模糊")
            denoised = cv2.GaussianBlur(img, (5, 5), 0)
        
        # 保存图片
        if output_path:
            cv2.imwrite(output_path, denoised)
            print(f"去噪后图片已保存到: {output_path}")
        
        return denoised, output_filename
    
    def gray_converter(self, img, filename):

        # filename = os.path.basename(input_path)
        filename_without_ext = os.path.splitext(filename)[0]

        output_filename = f"gray_{filename_without_ext}.jpg"
        output_path = os.path.join(self.output_path, output_filename)

        # 读取图片
        # img = cv2.imread(input_path)
        # if img is None:
        #     print("错误：无法读取图片")
        #     return None

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 保存图片
        if output_path:
            cv2.imwrite(output_path, gray)
            print(f"灰度图片已保存到: {output_path}")
        
        return gray,output_filename
    

    def binarize_image(self, img, filename):
        '''
        内置灰度化
        '''

        # filename = os.path.basename(input_path)
        filename_without_ext = os.path.splitext(filename)[0]

        output_filename = f"binarize_{filename_without_ext}.jpg"
        output_path = os.path.join(self.output_path, output_filename)

        # 读取图片
        # img = cv2.imread(input_path)
        # if img is None:
        #     print("错误：无法读取图片")
        #     return None
        #确保是灰度图
        # 检查图片是否已经是灰度图
        if len(img.shape) == 3:  # 彩色图 (B, G, R) 3个通道
            # 转为灰度图
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        elif len(img.shape) == 2:  # 已经是灰度图
            gray = img.copy()
            print("图片已经是灰度图，跳过颜色转换")
        threshold_value = np.percentile(gray, 80)
        #想要黑底cv2.THRESH_BINARY_INV
        _, thresh = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)

        # 保存图片
        if output_path:
            cv2.imwrite(output_path, thresh)
            print(f"二值化图片已保存到: {output_path}")
        
        return thresh,output_filename
    
    def morph_image(self, img, filename, size):
        '''
        形态学操作
        '''
        output_path = None
        output_filename = None
        if filename is not None:
            # filename = os.path.basename(input_path)
            filename_without_ext = os.path.splitext(filename)[0]

            output_filename = f"morph_{filename_without_ext}.jpg"
            output_path = os.path.join(self.output_path, output_filename)

        # 读取图片
        # img = cv2.imread(input_path)
        # if img is None:
        #     print("错误：无法读取图片")
        #     return None
        # 4. 形态学操作（消除小噪点，连接字符间隙）
        kernel = np.ones((size, size), np.uint8)
        # 先膨胀（连接断裂字符），再腐蚀（还原字符大小）
        img = cv2.morphologyEx(img, cv2.MORPH_OPEN, kernel)
        morph = cv2.morphologyEx(img, cv2.MORPH_CLOSE, kernel)

        # 保存图片
        if output_path is not None:
            cv2.imwrite(output_path, morph)
            print(f"形态化操作图片已保存到: {output_path}")
        
        return morph, output_filename
    


    def locate_license_plate(self, morph_img, morph_img_filename, original_img, original_img_filename):
        """
        定位车牌：查找轮廓→筛选符合车牌比例的矩形区域
        电动车车牌特征：矩形、宽高比≈2.5~3.5（不同地区略有差异）、面积适中
        """
        morph_filename_without_ext = os.path.splitext(morph_img_filename)[0]
        morph_output_filename = f"cut_{morph_filename_without_ext}.jpg"
        morph_output_path = os.path.join(self.output_path, morph_output_filename)

        original_filename_without_ext = os.path.splitext(original_img_filename)[0]
        original_output_filename = f"cut_{original_filename_without_ext}.jpg"
        original_output_path = os.path.join(self.output_path, original_output_filename)

        edge_output_filename = f"edge_{morph_filename_without_ext}.jpg"
        edge_output_path = os.path.join(self.output_path, edge_output_filename)

        # 初始化变量
        license_plate = None
        morph_license_plate = None
        
        img_edge = cv2.Canny(morph_img, 100, 200)
        cv2.imwrite(edge_output_path, img_edge)
        # cv2.imshow('img_edge', img_edge)
        # morph_img_edge = self.morph_image(img_edge, morph_img_filename)
        
        # 使用开运算和闭运算让图像边缘成为一个整体
        # kernel = np.ones((2, 2), np.uint8)
        # img_edge1 = cv2.morphologyEx(img_edge, cv2.MORPH_CLOSE, kernel)  # 闭运算
        # img_edge2 = cv2.morphologyEx(img_edge1, cv2.MORPH_OPEN, kernel)  # 开运算
        # cv2.imwrite(morph_output_path, img_edge2)
        
        # 查找图像边缘整体形成的矩形区域
        contours, hierarchy = cv2.findContours(img_edge, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = [cnt for cnt in contours if cv2.contourArea(cnt) > 30000]

        print(contours)
        
        # 逐个排除不是车牌的矩形区域
        car_contours = []
        for cnt in contours:
            # 框选 生成最小外接矩形 返回值（中心(x,y), (宽,高), 旋转角度）
            rect = cv2.minAreaRect(cnt)
            center, (width, height), angle = rect
            
            # 选择宽大于高的区域
            if width < height:
                width, height = height, width
            
            wh_ratio = width / height
            # print(width, height)
            
            # peri = cv2.arcLength(cnt, True)
            # approx = cv2.approxPolyDP(cnt, 0.018 * peri, True)

            
            
            # 要求矩形区域长宽比在2到5.5之间
            if 1.5 < wh_ratio < 3 :
                car_contours.append(rect)
                box = cv2.boxPoints(rect)
                box = np.int64(box)
                print(box)
                # xiaomianji = self.quadrilateral_area_auto_order(box)
                
                # 获取旋转矩形的四个角点
                # 计算外接矩形的边界
                x_coords = box[:, 0]
                y_coords = box[:, 1]
                print(x_coords, y_coords)
                
                x_min, x_max = np.min(x_coords), np.max(x_coords)
                y_min, y_max = np.min(y_coords), np.max(y_coords)
                
                # 确保坐标在图像范围内
                x_min = max(0, x_min)
                y_min = max(0, y_min)
                x_max = min(original_img.shape[1], x_max)
                y_max = min(original_img.shape[0], y_max)
                
                # damianji = (x_max - x_min) * (y_max - y_min)
                # mianjibili =   0.2 * (xiaomianji / damianji)

                
                # 提取车牌区域
                license_plate = original_img[y_min:y_max, x_min:x_max]
                morph_license_plate = morph_img[y_min:y_max, x_min:x_max]
                [[x1, y1], [x2, y2], [x3, y3], [x4,y4]] = box
                new_box = [[x1 - x_min, y1 - y_min], [x2 - x_min, y2 - y_min], [x3 - x_min, y3 - y_min], [x4 - x_min,y4 - y_min]]

                # white_pixels = np.sum(morph_license_plate == 255)

                # print(white_pixels, damianji, mianjibili)

                # if (white_pixels / damianji) < mianjibili:
                #     return




                print(cv2.contourArea(cnt))
                # if self.is_real_license_plate(morph_license_plate):
                # 找到第一个符合条件的车牌就退出
                break
        
        # 检查是否找到车牌
        if license_plate is None or license_plate.size == 0:
            raise ValueError("未检测到车牌区域，请检查图像是否清晰、车牌是否完整")
        
        # 保存图片
        if morph_license_plate is not None and morph_output_path:
            cv2.imwrite(morph_output_path, morph_license_plate)
            print(f"二值化车牌图片已保存到: {morph_output_path}")
        
        if license_plate is not None and original_output_path:
            license_plate,  _filename= self.morph_image(license_plate, None, 3)
            cv2.imwrite(original_output_path, license_plate)
            print(f"车牌图片已保存到: {original_output_path}")
        
        return morph_license_plate, morph_output_filename, license_plate, original_output_filename, new_box
    
    def perspective_transformation(self,img_original, filename, box):
        
        filename_without_ext = os.path.splitext(filename)[0]

        output_filename = f"change_{filename_without_ext}.jpg"
        output_path = os.path.join(self.output_path, output_filename)
        
        # 假设已知原始四边形顶点（按左上、右上、右下、左下顺序）
        [[x1, y1], [x2, y2], [x3, y3], [x4, y4]] = box
        src_pts = np.array([[x1, y1], [x2, y2], [x3, y3], [x4, y4]], dtype="float32")

        # (tl, tr, br, bl) = pts
    
        # 计算两条对边的长度
        top_length = np.linalg.norm(np.array([x2, y2]) - np.array([x3, y3]))     # 上边
        bottom_length = np.linalg.norm(np.array([x1, y1]) - np.array([x4, y4]))  # 下边
        left_length = np.linalg.norm(np.array([x1, y1]) - np.array([x2, y2]))    # 左边
        right_length = np.linalg.norm(np.array([x3, y3]) - np.array([x4, y4]))   # 右边
        
        # 计算平均长度
        avg_horizontal = (top_length + bottom_length) / 2.0
        avg_vertical = (left_length + right_length) / 2.0
        
        # 计算实际长宽比
        if avg_horizontal > avg_vertical:
            aspect_ratio = avg_horizontal / avg_vertical
            long_side = "horizontal"  # 水平边是长边
            # src_pts = np.array([[x1, y1], [x2, y2], [x3, y3], [x4, y4]], dtype="float32")
            src_pts = np.array([[x2, y2], [x1, y1], [x4, y4], [x3, y3]], dtype="float32")
            print("1")
        else:
            aspect_ratio = avg_vertical / avg_horizontal
            long_side = "vertical"    # 垂直边是长边
            src_pts = np.array([[x1, y1], [x4, y4],[x3, y3], [x2, y2]], dtype="float32")
            print("0")

        # 目标矩形的宽度和高度（可自定义，例如标准车牌尺寸）
        width, height = 1400, 900
        dst_pts = np.array([[0, 0], [0, height], [width, height], [width, 0]], dtype="float32")

        # 计算透视变换矩阵
        M = cv2.getPerspectiveTransform(src_pts, dst_pts)

        # 应用透视变换
        # img_original = cv2.imread("license_plate.jpg")
        img_warped = cv2.warpPerspective(img_original, M, (width, height))

        # 保存图片
        if output_path:
            cv2.imwrite(output_path, img_warped)
            print(f"矫正后图片已保存到: {output_path}")

        # img_warped 就是校正后的矩形车牌图像
        return img_warped, output_filename
    

    def recognize_with_paddleocr(self,image_filename):
        ocr = PaddleOCR(
            use_textline_orientation=True,  # 替代 use_angle_cls[3,4](@ref)
            lang='en'  # 使用英文模型
        )

        # 使用 .predict() 方法进行识别[1,6](@ref)
        img_path = f"./output/{image_filename}"
        result = ocr.predict(img_path)

        # 处理识别结果
        if result and result[0]:
            # 提取所有识别文本
            all_texts = result[0].get('rec_texts', [])
            all_scores = result[0].get('rec_scores', [])
            
            # 打印结果
            for i, text in enumerate(all_texts):
                confidence = all_scores[i]
                length = len(text)
                if length == 6:
                    print(f"文本: {text}, 置信度: {confidence:.2f}")

def get_image_path():
    """
    选择图片并返回路径和文件名
    
    返回:
        tuple: (完整路径, 所在目录, 文件名) 或 None
    """
    # 创建并隐藏窗口
    root = tk.Tk()
    root.withdraw()
    
    # 选择图片文件
    file_path = filedialog.askopenfilename(
        title="选择图片",
        filetypes=[
            ("所有图片", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
            ("JPEG 图片", "*.jpg *.jpeg"),
            ("PNG 图片", "*.png"),
            ("所有文件", "*.*")
        ]
    )
    
    if file_path:
        full_path = os.path.abspath(file_path)
        dir_path = os.path.dirname(full_path)
        file_name = os.path.basename(full_path)
        
        return full_path
    
    return None

# 使用示例
if __name__ == "__main__":
    # image_path = get_image_path()
    # if image_path:
    #     full_path = image_path
    
    # morph_image_path = get_image_path()
    # if morph_image_path:
    #     full_path_1 = morph_image_path
    # original_image_path = get_image_path()
    # if original_image_path:
    #     full_path_2 = original_image_path


    ImagePreprocessor = ImagePreprocessor()


    # # 方法1: 高斯去噪
    # result = ImagePreprocessor.denoise_image(ImagePreprocessor.input_image(full_path), 'gaussian')
    
    # # 方法2: 中值滤波
    # result = ImagePreprocessor.denoise_image(ImagePreprocessor.input_image(full_path), 'median')
    
    # # 方法3: 双边滤波
    # result = ImagePreprocessor.denoise_image(ImagePreprocessor.input_image(full_path), 'bilateral')
    
    # # 方法4: 非局部均值
    # result = ImagePreprocessor.denoise_image(ImagePreprocessor.input_image(full_path), 'nlmeans')

    #灰度化
    # result = ImagePreprocessor.gray_converter(ImagePreprocessor.input_image(full_path))

    #二值化
    # result = ImagePreprocessor.binarize_image(ImagePreprocessor.input_image(full_path))

    #形态学操作
    # result = ImagePreprocessor.morph_image(ImagePreprocessor.input_image(full_path))

    full_path = get_image_path()

    img, filename = ImagePreprocessor.input_image(full_path)

    nlmeans, nlmeans_filename = ImagePreprocessor.denoise_image(img, filename, 'bilateral')
    gray, gray_filename = ImagePreprocessor.gray_converter(nlmeans, nlmeans_filename)
    binarize, binarize_filename = ImagePreprocessor.binarize_image(gray, gray_filename)
    morph, morph_filename = ImagePreprocessor.morph_image(binarize, binarize_filename, 10)

    #截取车牌
    # morph_img, morph_img_filename = ImagePreprocessor.input_image(full_path_1)
    # original_img, original_img_filename = ImagePreprocessor.input_image(full_path_2)
    morph_license_plate, morph_output_filename, license_plate, original_output_filename, new_box = ImagePreprocessor.locate_license_plate(morph, morph_filename, binarize, binarize_filename)
    #矫正
    img_warped, warped_output_filename = ImagePreprocessor.perspective_transformation(license_plate, original_output_filename, new_box)
    # #再次截取
    # morph_2, morph_filename_2 = ImagePreprocessor.morph_image(img_warped, warped_output_filename, 10)
    # morph_license_plate_2, morph_output_filename_2, license_plate_2, original_output_filename_2, new_box_2 = ImagePreprocessor.locate_license_plate(morph_2, morph_filename_2, img_warped, warped_output_filename)
    # #再次矫正
    # img_warped, warped_output_filename = ImagePreprocessor.perspective_transformation(license_plate_2, original_output_filename_2, new_box_2)

    
    # horizontal_cut_img, horizontal_output_filename = ImagePreprocessor.horizontal_cut(img_warped, warped_output_filename)
    result1 = ImagePreprocessor.recognize_with_paddleocr(warped_output_filename)
    # print(result1)





