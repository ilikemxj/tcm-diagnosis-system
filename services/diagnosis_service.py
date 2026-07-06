"""
辨证分析服务
"""
import json
import numpy as np
from datetime import datetime
from models.diagnosis import SystemDiagnosis, SyndromeDiagnosisResult, SyndromeType
from database.db_connection import db_session

class DiagnosisService:
    """辨证分析服务类"""
    
    def __init__(self):
        self.syndrome_rules = self.load_syndrome_rules()
    
    def load_syndrome_rules(self):
        """加载证型规则"""
        # 这里应该从数据库加载规则
        # 简化版本，返回预定义规则
        return {
            '阴虚证': {
                'symptoms': ['五心烦热', '潮热盗汗', '舌红少苔'],
                'weights': [1.5, 1.5, 2.0],
                'description': '阴液不足，虚热内生'
            },
            '阳虚证': {
                'symptoms': ['畏寒肢冷', '神疲乏力', '舌淡苔白'],
                'weights': [2.0, 1.2, 1.5],
                'description': '阳气不足，机能减退'
            },
            '气虚证': {
                'symptoms': ['神疲乏力', '食欲不振', '舌淡苔白'],
                'weights': [2.0, 1.3, 1.2],
                'description': '元气不足，机能减退'
            }
        }
    
    """
    def perform_diagnosis(self, medical_record):
        #执行辨证分析
        try:
            # 1. 提取文本特征
            text_features = self.extract_text_features(medical_record)
            
            # 2. 根据症状匹配证型
            syndrome_scores = self.match_syndromes(text_features)
            
            # 3. 创建系统诊断记录
            system_diagnosis = SystemDiagnosis(
                record_id=medical_record.record_id,
                fusion_method='规则匹配',
                model_version='1.0',
                diagnosis_status='已完成',
                confidence_score=max(syndrome_scores.values()) if syndrome_scores else 0,
                diagnosis_duration=0.5  # 模拟耗时
            )
            
            db_session.add(system_diagnosis)
            db_session.flush()  # 获取diagnosis_id
            
            # 4. 创建证型结果
            results = []
            for idx, (syndrome_name, score) in enumerate(
                sorted(syndrome_scores.items(), key=lambda x: x[1], reverse=True)[:3]
            ):
                # 查找证型ID
                syndrome = SyndromeType.query.filter_by(syndrome_name=syndrome_name).first()
                if syndrome:
                    result = SyndromeDiagnosisResult(
                        diagnosis_id=system_diagnosis.diagnosis_id,
                        syndrome_id=syndrome.syndrome_id,
                        confidence=score,
                        ranking=idx + 1,
                        supporting_evidence=json.dumps({
                            'matched_symptoms': self.syndrome_rules.get(syndrome_name, {}).get('symptoms', []),
                            'score_breakdown': {}
                        })
                    )
                    db_session.add(result)
                    results.append(result)
            
            db_session.commit()
            
            # 5. 返回格式化结果
            return self.format_diagnosis_result(system_diagnosis, results)
            
        except Exception as e:
            db_session.rollback()
            raise e
    """
    def extract_text_features(self, medical_record):
        """从病历中提取文本特征"""
        text_data = {
            'chief_complaint': medical_record.chief_complaint or '',
            'other_symptoms': medical_record.other_symptoms or '',
            'tongue_description': medical_record.tongue_description or '',
            'description': f"{medical_record.chief_complaint} {medical_record.other_symptoms}"
        }
        
        # 简单的关键词提取（实际应该用NLP技术）
        features = {}
        all_text = ' '.join(text_data.values()).lower()
        
        # 检查症状关键词
        symptom_keywords = {
            '五心烦热': ['五心烦热', '手心脚心热'],
            '潮热盗汗': ['潮热', '盗汗', '夜间出汗'],
            '畏寒肢冷': ['畏寒', '怕冷', '手脚凉'],
            '神疲乏力': ['神疲', '乏力', '没精神', '疲倦'],
            '舌红少苔': ['舌红', '少苔', '舌红少苔'],
            '舌淡苔白': ['舌淡', '苔白', '舌淡苔白']
        }
        
        for symptom, keywords in symptom_keywords.items():
            for keyword in keywords:
                if keyword in all_text:
                    features[symptom] = 1.0
                    break
        
        return features
    
    def perform_diagnosis(self, medical_record):
        """执行辨证分析"""
        try:
            # 1. 提取文本特征
            text_features = self.extract_text_features(medical_record)
            
            # 2. 根据症状匹配证型
            syndrome_scores = self.match_syndromes(text_features)
            
            # 3. 如果没有匹配到证型，使用简单规则
            if not syndrome_scores:
                syndrome_scores = self.simple_rule_based_diagnosis(medical_record)
            
            # 4. 创建系统诊断记录
            system_diagnosis = SystemDiagnosis(
                record_id=medical_record.record_id,
                fusion_method='规则匹配',
                model_version='1.0',
                diagnosis_status='已完成',
                confidence_score=max(syndrome_scores.values()) if syndrome_scores else 0.5,
                diagnosis_duration=0.5  # 模拟耗时
            )
            
            db_session.add(system_diagnosis)
            db_session.flush()  # 获取diagnosis_id
            
            # 5. 创建证型结果
            results = []
            if syndrome_scores:
                for idx, (syndrome_name, score) in enumerate(
                    sorted(syndrome_scores.items(), key=lambda x: x[1], reverse=True)[:3]
                ):
                    # 查找证型ID
                    syndrome = SyndromeType.query.filter_by(syndrome_name=syndrome_name).first()
                    if syndrome:
                        result = SyndromeDiagnosisResult(
                            diagnosis_id=system_diagnosis.diagnosis_id,
                            syndrome_id=syndrome.syndrome_id,
                            confidence=score,
                            ranking=idx + 1,
                            supporting_evidence=json.dumps({
                                'matched_symptoms': list(text_features.keys()) if text_features else [],
                                'score': score
                            })
                        )
                        db_session.add(result)
                        results.append(result)
            
            db_session.commit()
            
            # 6. 返回格式化结果
            return self.format_diagnosis_result(system_diagnosis, results)
            
        except Exception as e:
            db_session.rollback()
            print(f"辨证分析错误: {e}")
            raise e
    
    def simple_rule_based_diagnosis(self, symptoms_text):
        """简单的规则库辨证"""
        # 匹配关键词
        result = []
        
        if any(keyword in symptoms_text for keyword in ['五心烦热', '潮热盗汗', '舌红少苔']):
            result.append({
                'syndrome': '阴虚证',
                'confidence': 0.8,
                'evidence': '检测到阴虚典型症状'
            })
        
        if any(keyword in symptoms_text for keyword in ['畏寒肢冷', '神疲乏力', '舌淡苔白']):
            result.append({
                'syndrome': '阳虚证',
                'confidence': 0.7,
                'evidence': '检测到阳虚典型症状'
            })
        
        if any(keyword in symptoms_text for keyword in ['神疲乏力', '食欲不振', '舌淡苔白']):
            result.append({
                'syndrome': '气虚证',
                'confidence': 0.6,
                'evidence': '检测到气虚典型症状'
            })
        
        return result