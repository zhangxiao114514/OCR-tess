import cv2
import numpy as np
from PIL import Image
import pytesseract

class ImageProcessor:
    """试卷图片处理类"""
    
    def __init__(self):
        # 配置Tesseract路径(根据实际环境修改)
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    
    def process_image(self, image_path):
        """
        处理试卷图片并提取答案
        :param image_path: 图片路径
        :return: 提取的答案字典 {题号: 答案}
        """
        # 读取图片
        img = cv2.imread(image_path)
        
        # 预处理: 灰度化、二值化、降噪
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
        
        # 使用OCR识别文本
        custom_config = r'--oem 3 --psm 6 -l chi_sim+eng'
        text = pytesseract.image_to_string(Image.fromarray(thresh), config=custom_config)
        
        # TODO: 更精细的答案提取逻辑
        # 这里简化为返回示例数据
        return {
            "choice_1": "A",
            "choice_2": "B",
            "choice_3": "C",
            "fill_1": "Python",
            "fill_2": "面向对象",
            "short_1": "Python是一种解释型语言",
            "short_2": "列表是可变的，元组是不可变的"
        }
