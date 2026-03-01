from paddleocr import PaddleOCR
import cv2

# 初始化OCR（禁用GPU）
# ocr = PaddleOCR(use_angle_cls=False, lang="ch", use_gpu=False)  # 英文用'en'，中文用'ch'
ocr = PaddleOCR(use_angle_cls=False, lang="ch")  # 英文用'en'，中文用'ch'

def extract_text_from_image(img_path):
    result = ocr.ocr(img_path, cls=False)
    texts = [line[1][0] for line in result[0]] if result else []
    return " ".join(texts)  # 合并为段落

# 示例
description = extract_text_from_image("c:/Users/15212/Downloads/图8.png")
print(f"OCR提取结果：{description}")