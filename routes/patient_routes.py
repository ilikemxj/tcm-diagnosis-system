"""
患者管理相关路由
"""
from flask import Blueprint, request, jsonify, session
from sqlalchemy import desc
from datetime import datetime
import uuid
from models.patient import Patient
from models.user import User
from models.medical_record import MedicalRecord
from database.db_connection import db_session
from utils.validators import validate_patient_data

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/create', methods=['POST'])
def create_patient():
    """创建新患者"""
    try:
        data = request.get_json()
        
        # 验证数据
        errors = validate_patient_data(data)
        if errors:
            return jsonify({'success': False, 'errors': errors}), 400
        
        # 生成患者编号
        patient_code = f"P{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"
        
        # 创建患者
        patient = Patient(
            patient_code=patient_code,
            name=data.get('name'),
            gender=data.get('gender'),
            age=data.get('age'),
            phone=data.get('phone', ''),
            address=data.get('address', ''),
            created_by=session.get('user_id', 1),
            medical_history_summary=data.get('medical_history_summary', ''),
            chief_complaint=data.get('chiefComplaint', ''),
            present_illness=data.get('presentIllness', ''),
            past_history=data.get('pastHistory', '')
        )
        
        db_session.add(patient)
        db_session.commit()
        
        return jsonify({
            'success': True,
            'message': '患者创建成功',
            'patient': patient.to_dict()
        })
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@patient_bp.route('/list', methods=['GET'])
def get_patient_list():
    """获取患者列表"""
    try:
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        search = request.args.get('search', '').strip()
        
        # 构建查询
        query = Patient.query
        
        if search:
            query = query.filter(
                Patient.name.like(f'%{search}%') | 
                Patient.patient_code.like(f'%{search}%') |
                Patient.phone.like(f'%{search}%')
            )
        
        # 计算总数
        total = query.count()
        
        # 分页查询
        patients = query.order_by(desc(Patient.created_at)) \
                       .offset((page - 1) * page_size) \
                       .limit(page_size) \
                       .all()
        
        # 构建响应数据
        patient_list = []
        for patient in patients:
            patient_data = patient.to_dict()
            patient_data['lastVisit'] = patient.created_at.strftime('%Y-%m-%d')
            patient_data['status'] = '已登记'
            patient_data['chiefComplaint'] = patient.chief_complaint or ''
            patient_data['presentIllness'] = patient.present_illness or ''
            patient_data['pastHistory'] = patient.past_history or ''
            patient_list.append(patient_data)
        
        return jsonify({
            'success': True,
            'total': total,
            'page': page,
            'page_size': page_size,
            'patients': patient_list
        })
        
    except Exception as e:
        print(f"获取患者列表错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@patient_bp.route('/<int:patient_id>', methods=['GET'])
def get_patient_detail(patient_id):
    """获取患者详情"""
    try:
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'success': False, 'message': '患者不存在'}), 404
        
        return jsonify({
            'success': True,
            'patient': patient.to_dict()
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@patient_bp.route('/<int:patient_id>/medical_records', methods=['GET'])
def get_patient_medical_records(patient_id):
    """获取患者的病历记录"""
    try:
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'success': False, 'message': '患者不存在'}), 404
        
        records = MedicalRecord.query \
            .filter_by(patient_id=patient_id) \
            .order_by(desc(MedicalRecord.visit_time)) \
            .all()
        
        return jsonify({
            'success': True,
            'records': [r.to_dict() for r in records]
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@patient_bp.route('/<int:patient_id>/update', methods=['PUT'])
def update_patient(patient_id):
    """更新患者信息"""
    try:
        data = request.get_json()
        patient = Patient.query.get(patient_id)
        
        if not patient:
            return jsonify({'success': False, 'message': '患者不存在'}), 404
        
        # 更新字段
        if 'name' in data:
            patient.name = data['name']
        if 'gender' in data:
            patient.gender = data['gender']
        if 'age' in data:
            patient.age = data['age']
        if 'phone' in data:
            patient.phone = data['phone']
        if 'address' in data:
            patient.address = data['address']
        if 'medical_history_summary' in data:
            patient.medical_history_summary = data['medical_history_summary']
        if 'chiefComplaint' in data or 'chief_complaint' in data:
            patient.chief_complaint = data.get('chiefComplaint') or data.get('chief_complaint', '')
        if 'presentIllness' in data:
            patient.present_illness = data['presentIllness']
        if 'pastHistory' in data:
            patient.past_history = data['pastHistory']
        
        db_session.commit()
        
        return jsonify({
            'success': True,
            'message': '患者信息更新成功',
            'patient': patient.to_dict()
        })
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

@patient_bp.route('/<int:patient_id>/delete', methods=['DELETE'])
def delete_patient(patient_id):
    """删除患者（仅系统管理员）"""
    try:
        user_type = session.get('user_type', '')
        if user_type != '系统管理员':
            return jsonify({'success': False, 'message': '权限不足，仅系统管理员可删除患者'}), 403

        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'success': False, 'message': '患者不存在'}), 404

        db_session.delete(patient)
        db_session.commit()

        return jsonify({
            'success': True,
            'message': f'患者 {patient.name} 已删除'
        })

    except Exception as e:
        db_session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500