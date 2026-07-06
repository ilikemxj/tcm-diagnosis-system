"""
患者模型
"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Enum, Date, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database.db_connection import Base

class Patient(Base):
    __tablename__ = 'patients'
    
    patient_id = Column(Integer, primary_key=True, autoincrement=True)
    patient_code = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    gender = Column(Enum('男', '女', '未知'), nullable=False)
    birth_date = Column(Date)
    age = Column(Integer)
    id_card = Column(String(18), unique=True)
    phone = Column(String(20))
    address = Column(String(200))
    created_by = Column(Integer, ForeignKey('users.user_id'), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    medical_history_summary = Column(Text)
    chief_complaint = Column(Text)
    present_illness = Column(Text)
    past_history = Column(Text)
    
    # 关系
    creator = relationship("User", backref="created_patients")
    medical_records = relationship("MedicalRecord", backref="patient", cascade="all, delete-orphan")
    
    def to_dict(self):
        """转换为字典"""
        return {
            'patient_id': self.patient_id,
            'patient_code': self.patient_code,
            'name': self.name,
            'gender': self.gender,
            'birth_date': self.birth_date.strftime('%Y-%m-%d') if self.birth_date else None,
            'age': self.age,
            'phone': self.phone,
            'address': self.address,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'medical_history_summary': self.medical_history_summary,
            'chief_complaint': self.chief_complaint,
            'present_illness': self.present_illness,
            'past_history': self.past_history
        }