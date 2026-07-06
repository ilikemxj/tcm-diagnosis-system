"""
文本处理服务
"""
import re
import jieba
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

class TextService:
    """文本处理服务类"""
    
    def __init__(self):
        # 加载中医专用词典
        self.load_tcm_dictionary()
        
        # 初始化TF-IDF向量器
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words=self.get_stop_words()
        )
        self.is_fitted = False
    
    def load_tcm_dictionary(self):
        """加载中医词典"""
        # 中医症状关键词
        self.tcm_symptoms = [
            '五心烦热', '潮热盗汗', '畏寒肢冷', '神疲乏力',
            '头晕目眩', '心悸失眠', '食欲不振', '腰膝酸软',
            '舌红少苔', '舌淡苔白', '脉细数', '脉沉迟'
        ]
        
        # 中医证型关键词
        self.tcm_syndromes = [
            '阴虚证', '阳虚证', '气虚证', '血虚证',
            '风寒证', '风热证', '肝郁气滞证'
        ]
    
    def get_stop_words(self):
        """获取停用词"""
        return ['的', '了', '在', '是', '我', '有', '和', '就',
                '不', '人', '都', '一', '一个', '上', '也', '很',
                '到', '说', '要', '去', '你', '会', '着', '没有',
                '看', '好', '自己', '这']
    
    def preprocess_text(self, text):
        """文本预处理"""
        if not text:
            return ''
        
        # 移除特殊字符
        text = re.sub(r'[^\w\u4e00-\u9fff]', ' ', text)
        
        # 分词
        words = jieba.lcut(text)
        
        # 过滤停用词
        words = [w for w in words if w not in self.get_stop_words()]
        
        return ' '.join(words)
    
    def extract_symptoms(self, text):
        """从文本中提取症状"""
        symptoms_found = []
        
        for symptom in self.tcm_symptoms:
            if symptom in text:
                symptoms_found.append(symptom)
        
        return symptoms_found
    
    def extract_tfidf_features(self, texts):
        """提取TF-IDF特征"""
        # 预处理文本
        processed_texts = [self.preprocess_text(t) for t in texts]
        
        # 拟合和转换
        if not self.is_fitted:
            features = self.vectorizer.fit_transform(processed_texts)
            self.is_fitted = True
        else:
            features = self.vectorizer.transform(processed_texts)
        
        return features.toarray()
    
    def simple_text_analysis(self, medical_text):
        """简单的文本分析"""
        symptoms = self.extract_symptoms(medical_text)
        
        # 根据症状匹配证型（简化规则）
        syndrome_scores = {}
        
        if '五心烦热' in symptoms or '潮热盗汗' in symptoms:
            syndrome_scores['阴虚证'] = 0.8
        
        if '畏寒肢冷' in symptoms:
            syndrome_scores['阳虚证'] = 0.7
        
        if '神疲乏力' in symptoms:
            syndrome_scores['气虚证'] = 0.6
        
        # 排序
        sorted_syndromes = sorted(
            syndrome_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return {
            'extracted_symptoms': symptoms,
            'syndrome_scores': dict(sorted_syndromes),
            'text_length': len(medical_text),
            'word_count': len(jieba.lcut(medical_text))
        }
    
    def calculate_symptom_frequency(self, texts):
        """计算症状频率"""
        all_symptoms = []
        
        for text in texts:
            symptoms = self.extract_symptoms(text)
            all_symptoms.extend(symptoms)
        
        # 统计频率
        frequency = {}
        for symptom in set(all_symptoms):
            frequency[symptom] = all_symptoms.count(symptom)
        
        return dict(sorted(frequency.items(), key=lambda x: x[1], reverse=True))