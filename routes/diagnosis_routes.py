"""
辨证诊断相关路由
"""
from flask import Blueprint, request, jsonify, session
import json
from datetime import datetime
import uuid
from models.medical_record import MedicalRecord
from models.diagnosis import SystemDiagnosis, SyndromeDiagnosisResult, SyndromeType
from services.diagnosis_service import DiagnosisService
from database.db_connection import db_session

diagnosis_bp = Blueprint('diagnosis', __name__)
diagnosis_service = DiagnosisService()

@diagnosis_bp.route('/create_medical_record', methods=['POST'])
def create_medical_record():
    """创建病历"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['patient_id', 'chief_complaint']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'message': f'缺少必需字段: {field}'}), 400
        
        # 生成病历号
        import uuid
        record_code = f"MR{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"
        
        # 创建病历
        medical_record = MedicalRecord(
            record_code=record_code,
            patient_id=data['patient_id'],
            doctor_id=session.get('user_id', 1),  # 从session获取当前医生
            chief_complaint=data['chief_complaint'],
            history_of_present_illness=data.get('history_of_present_illness', ''),
            past_history=data.get('past_history', ''),
            tongue_description=data.get('tongue_description', ''),
            pulse_description=data.get('pulse_description', ''),
            other_symptoms=data.get('other_symptoms', ''),
            doctor_diagnosis=data.get('doctor_diagnosis', ''),
            prescription=data.get('prescription', ''),
            notes=data.get('notes', '')
        )
        
        db_session.add(medical_record)
        db_session.commit()
        
        return jsonify({
            'success': True,
            'message': '病历创建成功',
            'medical_record': medical_record.to_dict()
        })
        
    except Exception as e:
        db_session.rollback()
        print(f"创建病历错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@diagnosis_bp.route('/perform_diagnosis', methods=['POST'])
def perform_diagnosis():
    """执行辨证分析"""
    try:
        data = request.get_json()
        
        # 获取病历ID
        record_id = data.get('record_id')
        if not record_id:
            return jsonify({'success': False, 'message': '需要病历ID'}), 400
        
        # 检查病历是否存在
        medical_record = MedicalRecord.query.get(record_id)
        if not medical_record:
            return jsonify({'success': False, 'message': '病历不存在'}), 404
        
        # 使用辨证服务进行分析
        from services.diagnosis_service import DiagnosisService
        diagnosis_service = DiagnosisService()
        diagnosis_result = diagnosis_service.perform_diagnosis(medical_record)
        
        return jsonify({
            'success': True,
            'message': '辨证分析完成',
            'result': diagnosis_result
        })
        
    except Exception as e:
        print(f"辨证分析错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@diagnosis_bp.route('/get_diagnosis_result/<int:record_id>', methods=['GET'])
def get_diagnosis_result(record_id):
    """获取辨证结果"""
    try:
        # 查询系统诊断
        from models.diagnosis import SystemDiagnosis, SyndromeDiagnosisResult
        
        system_diagnosis = SystemDiagnosis.query.filter_by(record_id=record_id).first()
        
        if not system_diagnosis:
            return jsonify({'success': False, 'message': '暂无诊断结果'}), 404
        
        # 查询证型结果
        syndrome_results = SyndromeDiagnosisResult.query \
            .filter_by(diagnosis_id=system_diagnosis.diagnosis_id) \
            .order_by(SyndromeDiagnosisResult.ranking) \
            .all()
        
        result = {
            'system_diagnosis': system_diagnosis.to_dict(),
            'syndrome_results': [r.to_dict() for r in syndrome_results]
        }
        
        return jsonify({
            'success': True,
            'result': result
        })
        
    except Exception as e:
        print(f"获取诊断结果错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@diagnosis_bp.route('/syndrome_types', methods=['GET'])
def get_syndrome_types():
    """获取所有证型"""
    try:
        from models.diagnosis import SyndromeType
        syndromes = SyndromeType.query.filter_by(is_active=1).all()
        
        return jsonify({
            'success': True,
            'syndromes': [s.to_dict() for s in syndromes]
        })
        
    except Exception as e:
        print(f"获取证型错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@diagnosis_bp.route('/symptoms', methods=['GET'])
def get_symptoms():
    """获取所有症状"""
    try:
        from models.diagnosis import Symptom
        symptoms = Symptom.query.all()
        
        return jsonify({
            'success': True,
            'symptoms': [s.to_dict() for s in symptoms]
        })
        
    except Exception as e:
        print(f"获取症状错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@diagnosis_bp.route('/statistics', methods=['GET'])
def get_diagnosis_statistics():
    """获取诊断统计"""
    try:
        from models.diagnosis import SystemDiagnosis
        from models.patient import Patient
        from models.medical_record import MedicalRecord
        from sqlalchemy import func
        
        # 总患者数
        total_patients = Patient.query.count()
        
        # 总病历数
        total_records = MedicalRecord.query.count()
        
        # 总诊断数
        total_diagnosis = SystemDiagnosis.query.count()
        
        # 成功诊断数
        successful_diagnosis = SystemDiagnosis.query \
            .filter_by(diagnosis_status='已完成') \
            .count()
        
        # 证型分布（前5个）
        from models.diagnosis import SyndromeType, SyndromeDiagnosisResult
        
        syndrome_stats = db_session.query(
            SyndromeType.syndrome_name,
            func.count(SyndromeDiagnosisResult.syndrome_id).label('count')
        ).join(
            SyndromeDiagnosisResult,
            SyndromeType.syndrome_id == SyndromeDiagnosisResult.syndrome_id
        ).group_by(
            SyndromeType.syndrome_id
        ).order_by(
            func.count(SyndromeDiagnosisResult.syndrome_id).desc()
        ).limit(5).all()
        
        # 平均用时（从实际诊断记录取 diagnosis_duration 平均值）
        avg_duration = db_session.query(func.avg(SystemDiagnosis.diagnosis_duration)).filter(
            SystemDiagnosis.diagnosis_duration.isnot(None),
            SystemDiagnosis.diagnosis_status == '已完成'
        ).scalar()
        avg_time = round(float(avg_duration), 1) if avg_duration else 2.5

        return jsonify({
            'success': True,
            'statistics': {
                'total_patients': total_patients,
                'total_records': total_records,
                'total_diagnosis': total_diagnosis,
                'successful_diagnosis': successful_diagnosis,
                'success_rate': round(successful_diagnosis / max(total_diagnosis, 1) * 100, 2),
                'avg_time': avg_time,
                'syndrome_distribution': [
                    {'syndrome_name': stat[0], 'count': stat[1]}
                    for stat in syndrome_stats
                ]
            }
        })
        
    except Exception as e:
        print(f"获取统计错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500