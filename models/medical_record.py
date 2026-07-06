"""
病历模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database.db_connection import Base

class MedicalRecord(Base):
    __tablename__ = 'medical_records'
    
    record_id = Column(Integer, primary_key=True, autoincrement=True)
    record_code = Column(String(20), unique=True, nullable=False)
    patient_id = Column(Integer, ForeignKey('patients.patient_id'), nullable=False)
    doctor_id = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    visit_time = Column(DateTime, default=datetime.now, nullable=False)
    chief_complaint = Column(Text, nullable=False)
    history_of_present_illness = Column(Text)
    past_history = Column(Text)
    tongue_description = Column(Text)
    pulse_description = Column(Text)
    other_symptoms = Column(Text)
    doctor_diagnosis = Column(Text)
    prescription = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    
    # 关系
    doctor = relationship("User", backref="diagnosed_records")
    system_diagnosis = relationship("SystemDiagnosis", uselist=False, backref="medical_record", cascade="all, delete-orphan")
    
    def to_dict(self):
        """转换为字典"""
        return {
            'record_id': self.record_id,
            'record_code': self.record_code,
            'patient_id': self.patient_id,
            'doctor_id': self.doctor_id,
            'visit_time': self.visit_time.strftime('%Y-%m-%d %H:%M:%S'),
            'chief_complaint': self.chief_complaint,
            'history_of_present_illness': self.history_of_present_illness,
            'past_history': self.past_history,
            'tongue_description': self.tongue_description,
            'other_symptoms': self.other_symptoms,
            'doctor_diagnosis': self.doctor_diagnosis,
            'prescription': self.prescription,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }