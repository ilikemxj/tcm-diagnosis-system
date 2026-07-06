"""
图像处理服务
"""
import os
import cv2
import numpy as np
from PIL import Image
import json
from config import Config

class ImageService:
    """图像处理服务类"""
    
    def __init__(self):
        self.max_size = (800, 800)  # 最大尺寸
        self.thumbnail_size = (200, 200)  # 缩略图尺寸
    
    def process_image(self, image_path):
        """处理图像（调整大小、格式转换）"""
        try:
            # 使用PIL打开图像
            img = Image.open(image_path)
            
            # 获取原始信息
            original_size = img.size
            original_mode = img.mode
            
            # 调整大小（如果太大）
            if img.size[0] > self.max_size[0] or img.size[1] > self.max_size[1]:
                img.thumbnail(self.max_size, Image.Resampling.LANCZOS)
            
            # 转换为RGB（如果是RGBA）
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # 保存处理后的图像（覆盖原图）
            img.save(image_path, 'JPEG', quality=90)
            
            return {
                'original_size': original_size,
                'processed_size': img.size,
                'original_mode': original_mode,
                'processed_mode': 'RGB',
                'file_size': os.path.getsize(image_path)
            }
            
        except Exception as e:
            print(f"图像处理失败: {e}")
            return None
    
    def create_thumbnail(self, image_path):
        """创建缩略图"""
        try:
            img = Image.open(image_path)
            img.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
            
            # 生成缩略图路径
            base, ext = os.path.splitext(image_path)
            thumbnail_path = f"{base}_thumb{ext}"
            
            # 保存缩略图
            img.save(thumbnail_path, 'JPEG', quality=85)
            
            return thumbnail_path
            
        except Exception as e:
            print(f"创建缩略图失败: {e}")
            return None
    
    def extract_basic_features(self, image_path):
        """提取基础图像特征"""
        try:
            # 使用OpenCV读取图像
            img = cv2.imread(image_path)
            if img is None:
                return {}
            
            # 转换为RGB
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # 基本特征
            features = {
                'size': img.shape[:2],  # (height, width)
                'channels': img.shape[2] if len(img.shape) > 2 else 1,
                'dtype': str(img.dtype)
            }
            
            # 颜色特征（简化的颜色直方图）
            color_features = self.extract_color_features(img_rgb)
            features.update(color_features)
            
            return features
            
        except Exception as e:
            print(f"特征提取失败: {e}")
            return {}
    
    def extract_color_features(self, img):
        """提取颜色特征"""
        # 转换为HSV颜色空间
        img_hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        
        # 计算直方图
        h_hist = cv2.calcHist([img_hsv], [0], None, [12], [0, 180])
        s_hist = cv2.calcHist([img_hsv], [1], None, [12], [0, 256])
        v_hist = cv2.calcHist([img_hsv], [2], None, [12], [0, 256])
        
        # 归一化
        h_hist = cv2.normalize(h_hist, h_hist).flatten()
        s_hist = cv2.normalize(s_hist, s_hist).flatten()
        v_hist = cv2.normalize(v_hist, v_hist).flatten()
        
        # 主要颜色
        h_mean = np.mean(img_hsv[:,:,0])
        s_mean = np.mean(img_hsv[:,:,1])
        v_mean = np.mean(img_hsv[:,:,2])
        
        return {
            'hue_histogram': h_hist.tolist(),
            'saturation_histogram': s_hist.tolist(),
            'value_histogram': v_hist.tolist(),
            'mean_hue': float(h_mean),
            'mean_saturation': float(s_mean),
            'mean_value': float(v_mean),
            'dominant_color': self.get_dominant_color(img)
        }
    
    def get_dominant_color(self, img):
        """获取主要颜色"""
        try:
            # 简化版本：计算平均颜色
            avg_color = np.mean(img, axis=(0, 1))
            return {
                'r': int(avg_color[0]),
                'g': int(avg_color[1]),
                'b': int(avg_color[2])
            }
        except:
            return {'r': 0, 'g': 0, 'b': 0}
    
    def analyze_tongue_image(self, image_path):
        """分析舌诊图像（简化版）"""
        try:
            img = cv2.imread(image_path)
            if img is None:
                return {'error': '无法读取图像'}
            
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            # 简化的舌象分析
            analysis = {
                'color_analysis': self.analyze_tongue_color(img_rgb),
                'coating_analysis': self.analyze_tongue_coating(img_rgb),
                'shape_analysis': self.analyze_tongue_shape(img_rgb),
                'overall_assessment': '需要进行更专业的舌诊分析'
            }
            
            return analysis
            
        except Exception as e:
            return {'error': str(e)}
    
    def analyze_tongue_color(self, img):
        """分析舌色"""
        # 简化版本：根据HSV值判断
        img_hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        h_mean = np.mean(img_hsv[:,:,0])
        
        if h_mean < 10 or h_mean > 170:
            return {'color': '舌质红', 'confidence': 0.7}
        elif h_mean < 30:
            return {'color': '舌质淡红', 'confidence': 0.6}
        else:
            return {'color': '舌质淡白', 'confidence': 0.5}
    
    def analyze_tongue_coating(self, img):
        """分析舌苔"""
        # 简化版本：根据饱和度判断
        img_hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
        s_mean = np.mean(img_hsv[:,:,1])
        
        if s_mean < 50:
            return {'coating': '苔少', 'confidence': 0.6}
        elif s_mean < 100:
            return {'coating': '苔薄白', 'confidence': 0.5}
        else:
            return {'coating': '苔厚腻', 'confidence': 0.4}
    
    def analyze_tongue_shape(self, img):
        """分析舌形"""
        # 简化版本：返回固定结果
        return {'shape': '舌体适中', 'confidence': 0.5}
    
    def extract_features(self, image_path):
        """提取图像特征（用于后续融合）"""
        basic_features = self.extract_basic_features(image_path)
        
        # 可以在这里添加深度学习特征提取
        # 例如使用预训练的ResNet提取特征
        
        return {
            'basic_features': basic_features,
            'deep_features': None,  # 预留深度学习特征
            'metadata': {
                'image_path': image_path,
                'extraction_time': str(datetime.now())
            }
        }