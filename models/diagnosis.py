"""
辨证相关模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, Enum, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from database.db_connection import Base

class SyndromeType(Base):
    __tablename__ = 'syndrome_types'
    
    syndrome_id = Column(Integer, primary_key=True, autoincrement=True)
    syndrome_code = Column(String(20), unique=True, nullable=False)
    syndrome_name = Column(String(100), unique=True, nullable=False)
    syndrome_category = Column(String(50))
    description = Column(Text)
    common_symptoms = Column(Text)
    tongue_manifestation = Column(Text)
    pulse_manifestation = Column(Text)
    treatment_principle = Column(Text)
    reference_source = Column(String(200))
    created_at = Column(DateTime, default=datetime.now)
    is_active = Column(Integer, default=1)
    
    def to_dict(self):
        return {
            'syndrome_id': self.syndrome_id,
            'syndrome_code': self.syndrome_code,
            'syndrome_name': self.syndrome_name,
            'syndrome_category': self.syndrome_category,
            'description': self.description,
            'treatment_principle': self.treatment_principle
        }

class Symptom(Base):
    __tablename__ = 'symptoms'
    
    symptom_id = Column(Integer, primary_key=True, autoincrement=True)
    symptom_code = Column(String(20), unique=True, nullable=False)
    symptom_name = Column(String(100), unique=True, nullable=False)
    symptom_category = Column(String(50))
    description = Column(Text)
    is_common = Column(Integer, default=1)
    reference_source = Column(String(200))
    created_at = Column(DateTime, default=datetime.now)
    
    def to_dict(self):
        return {
            'symptom_id': self.symptom_id,
            'symptom_code': self.symptom_code,
            'symptom_name': self.symptom_name,
            'symptom_category': self.symptom_category
        }

class SyndromeSymptomRule(Base):
    __tablename__ = 'syndrome_symptom_rules'
    
    rule_id = Column(Integer, primary_key=True, autoincrement=True)
    syndrome_id = Column(Integer, ForeignKey('syndrome_types.syndrome_id'), nullable=False)
    symptom_id = Column(Integer, ForeignKey('symptoms.symptom_id'), nullable=False)
    weight = Column(Float, default=1.0)
    necessity_level = Column(Enum('必要', '重要', '辅助', '参考'), default='参考')
    source = Column(String(100))
    page_number = Column(String(20))
    created_by = Column(Integer, ForeignKey('users.user_id'))
    created_at = Column(DateTime, default=datetime.now)
    is_active = Column(Integer, default=1)
    
    # 关系
    syndrome = relationship("SyndromeType", backref="symptom_rules")
    symptom = relationship("Symptom", backref="syndrome_rules")
    
    def to_dict(self):
        return {
            'rule_id': self.rule_id,
            'syndrome_id': self.syndrome_id,
            'symptom_id': self.symptom_id,
            'weight': self.weight,
            'necessity_level': self.necessity_level,
            'source': self.source
        }

class SystemDiagnosis(Base):
    __tablename__ = 'system_diagnosis'
    
    diagnosis_id = Column(Integer, primary_key=True, autoincrement=True)
    record_id = Column(Integer, ForeignKey('medical_records.record_id'), nullable=False, unique=True)
    fusion_method = Column(String(50), nullable=False)
    model_version = Column(String(20), nullable=False, default='1.0')
    diagnosis_time = Column(DateTime, default=datetime.now)
    diagnosis_duration = Column(Float)
    confidence_score = Column(Float)
    diagnosis_status = Column(Enum('待处理', '处理中', '已完成', '失败'), default='待处理')
    error_message = Column(Text)
    
    # 关系
    syndrome_results = relationship("SyndromeDiagnosisResult", backref="system_diagnosis", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'diagnosis_id': self.diagnosis_id,
            'record_id': self.record_id,
            'fusion_method': self.fusion_method,
            'model_version': self.model_version,
            'diagnosis_time': self.diagnosis_time.strftime('%Y-%m-%d %H:%M:%S'),
            'confidence_score': self.confidence_score,
            'diagnosis_status': self.diagnosis_status
        }

class SyndromeDiagnosisResult(Base):
    __tablename__ = 'syndrome_diagnosis_results'
    
    result_id = Column(Integer, primary_key=True, autoincrement=True)
    diagnosis_id = Column(Integer, ForeignKey('system_diagnosis.diagnosis_id'), nullable=False)
    syndrome_id = Column(Integer, ForeignKey('syndrome_types.syndrome_id'), nullable=False)
    confidence = Column(Float, nullable=False)
    ranking = Column(Integer, nullable=False)
    supporting_evidence = Column(JSON)
    rule_based_score = Column(Float)
    model_based_score = Column(Float)
    final_score = Column(Float)
    
    # 关系
    syndrome = relationship("SyndromeType")
    
    def to_dict(self):
        return {
            'result_id': self.result_id,
            'diagnosis_id': self.diagnosis_id,
            'syndrome_id': self.syndrome_id,
            'syndrome_name': self.syndrome.syndrome_name if self.syndrome else None,
            'confidence': self.confidence,
            'ranking': self.ranking,
            'supporting_evidence': self.supporting_evidence
        }