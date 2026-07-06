"""
中医多模态辨证辅助诊疗系统 - 主程序
"""
from flask import Flask, render_template, send_from_directory, session, redirect, jsonify, request
from flask_cors import CORS
import os
from datetime import timedelta
from services.tongue_service import TongueAnalysisService
from services.confidence_service import ConfidenceService
from knowledge.knowledge_base import KnowledgeBase
# 导入配置
from config import Config

# 导入数据库
from database.db_connection import init_db, db_session
from werkzeug.utils import secure_filename
from datetime import datetime
# 导入路由蓝图
from routes.auth_routes import auth_bp
from routes.patient_routes import patient_bp
from routes.diagnosis_routes import diagnosis_bp
from routes.image_routes import image_bp
# === 新增：导入创建的诊断服务 ===
from backend.services.diagnosis_service import DiagnosisService
from aip import AipOcr
from aip import AipSpeech
import json
import re
import uuid
from sqlalchemy import func
from models.diagnosis import SystemDiagnosis, SyndromeType, SyndromeDiagnosisResult
from models.medical_record import MedicalRecord
from models.patient import Patient
def create_app():
    """创建Flask应用"""
    app = Flask(__name__)
    
    
    # 加载配置
    app.config.from_object(Config)
    
    # 启用CORS
    CORS(app, supports_credentials=True)
    
    # 设置session过期时间
    app.permanent_session_lifetime = timedelta(hours=2)
    
    # 确保上传目录存在
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(Config.TEMP_FOLDER, exist_ok=True)
    
    # 初始化数据库
    with app.app_context():
        init_db()
    
    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(patient_bp, url_prefix='/api/patient')
    app.register_blueprint(diagnosis_bp, url_prefix='/api/diagnosis')
    app.register_blueprint(image_bp, url_prefix='/api/image')
    
    # 百度OCR配置（从环境变量读取，参考 .env.example）
    APP_ID = os.getenv('BAIDU_APP_ID', 'your-app-id')
    API_KEY = os.getenv('BAIDU_API_KEY', 'your-api-key')
    SECRET_KEY = os.getenv('BAIDU_SECRET_KEY', 'your-secret-key')
    ocr_client = AipOcr(APP_ID, API_KEY, SECRET_KEY)
   

   

    @app.route('/api/ocr/upload', methods=['POST'])
    def ocr_upload():
        """上传体检报告图片，识别并提取结构化指标"""
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "没有文件"})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "error": "文件名为空"})
        
        # 读取图片二进制数据
        img_data = file.read()
        
        # 调用百度通用文字识别
        try:
            result = ocr_client.basicGeneral(img_data)
            if 'error_code' in result:
                return jsonify({"success": False, "error": f"OCR识别失败: {result['error_msg']}"})
            
            # 提取识别的文字
            words = [item['words'] for item in result.get('words_result', [])]
            full_text = '\n'.join(words)
            
            # 调用DeepSeek提取结构化指标
            structured_data = extract_indicators_with_deepseek(full_text)
            
            return jsonify({
                "success": True,
                "full_text": full_text,
                "indicators": structured_data
            })
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})

    def extract_indicators_with_deepseek(text):
        """调用DeepSeek从OCR文本中提取检验指标"""
        from backend.services.diagnosis_service import DiagnosisService
        
        prompt = f"""
    请从以下体检报告文字中提取所有检验指标，以JSON格式输出。
    每个指标包含：name（指标名称）、value（数值）、unit（单位）、reference（参考范围，如果有）。

    报告文字：
    {text}

    输出格式示例：
    [
    {{"name": "血糖", "value": "5.6", "unit": "mmol/L", "reference": "3.9-6.1"}},
    {{"name": "血压", "value": "120/80", "unit": "mmHg", "reference": "90-120/60-80"}}
    ]

    只输出JSON数组，不要有其他文字。
    """
        
        service = DiagnosisService()
        result = service.diagnose(prompt)
        
        if result.get('success'):
            try:
                # 提取JSON部分（可能被markdown包裹）
                content = result['result']
                # 去除可能的markdown代码块标记
                content = re.sub(r'```json\n?', '', content)
                content = re.sub(r'```\n?', '', content)
                indicators = json.loads(content)
                return indicators
            except:
                return []
        return []

    @app.route('/api/face_diagnosis/upload', methods=['POST'])
    def upload_face_diagnosis():
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "没有文件"})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "error": "文件名为空"})
        
        # 保存图片
        original_filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"face_{timestamp}_{original_filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        data = request.form
        from sqlalchemy import text
        conn = db_session.connection()
        conn.execute(
            text("""
                INSERT INTO face_diagnosis_labels (
                    image_path, spirit_eyes, spirit_complexion, spirit_overall,
                    face_color, face_color_detail, face_color_region,
                    face_shape, face_muscle, face_edema, face_edema_location,
                    eyelid_status, nasal_tip_color, nasal_tip_acne,
                    lip_color, lip_moisture,
                    tongue_visible, tongue_color, tongue_coating,
                    skin_texture, skin_acne, skin_acne_location,
                    skin_spots, skin_spots_location, skin_other,
                    annotator, notes
                ) VALUES (
                    :image_path, :spirit_eyes, :spirit_complexion, :spirit_overall,
                    :face_color, :face_color_detail, :face_color_region,
                    :face_shape, :face_muscle, :face_edema, :face_edema_location,
                    :eyelid_status, :nasal_tip_color, :nasal_tip_acne,
                    :lip_color, :lip_moisture,
                    :tongue_visible, :tongue_color, :tongue_coating,
                    :skin_texture, :skin_acne, :skin_acne_location,
                    :skin_spots, :skin_spots_location, :skin_other,
                    :annotator, :notes
                )
            """),
            {
                'image_path': filepath,
                'spirit_eyes': data.get('spirit_eyes'),
                'spirit_complexion': data.get('spirit_complexion'),
                'spirit_overall': data.get('spirit_overall'),
                'face_color': data.get('face_color'),
                'face_color_detail': data.get('face_color_detail'),
                'face_color_region': data.get('face_color_region'),
                'face_shape': data.get('face_shape'),
                'face_muscle': data.get('face_muscle'),
                'face_edema': 1 if data.get('face_edema') == 'true' else 0,
                'face_edema_location': data.get('face_edema_location'),
                'eyelid_status': data.get('eyelid_status'),
                'nasal_tip_color': data.get('nasal_tip_color'),
                'nasal_tip_acne': 1 if data.get('nasal_tip_acne') == 'true' else 0,
                'lip_color': data.get('lip_color'),
                'lip_moisture': data.get('lip_moisture'),
                'tongue_visible': 1 if data.get('tongue_visible') == 'true' else 0,
                'tongue_color': data.get('tongue_color'),
                'tongue_coating': data.get('tongue_coating'),
                'skin_texture': data.get('skin_texture'),
                'skin_acne': 1 if data.get('skin_acne') == 'true' else 0,
                'skin_acne_location': data.get('skin_acne_location'),
                'skin_spots': 1 if data.get('skin_spots') == 'true' else 0,
                'skin_spots_location': data.get('skin_spots_location'),
                'skin_other': data.get('skin_other'),
                'annotator': data.get('annotator', session.get('username', 'unknown')),
                'notes': data.get('notes')
            }
        )
        db_session.commit()
        return jsonify({"success": True, "message": "面诊标注已保存", "filepath": filepath})
    # 初始化舌象分析服务
    tongue_service = TongueAnalysisService(model_dir="/www/wwwroot/project1/models/tongue")
    # 初始化置信度评估服务
    confidence_service = ConfidenceService()
    # 初始化知识库服务
    knowledge_base = KnowledgeBase()

    # 创建诊断服务实例
    diagnosis_service = DiagnosisService()
    
    @app.route('/api/diagnose', methods=['POST'])
    def diagnose():
        data = request.json
        symptoms = data.get('symptoms', '')
        tongue_desc = data.get('tongue', '')
        age = data.get('age')
        face_diagnosis = data.get('face_diagnosis', {})
        pulse_type = data.get('pulse_type', '')
        pulse_description = data.get('pulse_description', '')
        lab_results = data.get('lab_results', '')
        print("收到的舌象描述:", tongue_desc)

        patient_data = {
            'symptoms': symptoms,
            'tongue': tongue_desc,
            'age': age,
            'face_diagnosis': face_diagnosis,
            'pulse_type': pulse_type,
            'pulse_description': pulse_description,
            'lab_results': lab_results,
        }

        prompt = f"患者症状：{symptoms}\n"
        if tongue_desc:
            prompt += f"舌象分析：{tongue_desc}\n"
        if age:
            prompt += f"年龄：{age}岁\n"
        if pulse_type:
            prompt += f"脉象：{pulse_type}"
            if pulse_description:
                prompt += f"（{pulse_description}）"
            prompt += "\n"
        if lab_results:
            prompt += f"体检指标：{lab_results}\n请特别关注这些异常指标，分析其对辨证的影响。\n"
        if face_diagnosis:
            prompt += "面诊望诊信息：\n"
            if face_diagnosis.get('spirit_eyes'):
                prompt += f"- 眼神：{face_diagnosis['spirit_eyes']}\n"
            if face_diagnosis.get('spirit_complexion'):
                prompt += f"- 面色光泽：{face_diagnosis['spirit_complexion']}\n"
            if face_diagnosis.get('face_color'):
                prompt += f"- 主色调：{face_diagnosis['face_color']}\n"
            if face_diagnosis.get('face_color_detail'):
                prompt += f"- 面色详情：{face_diagnosis['face_color_detail']}\n"
            if face_diagnosis.get('face_shape'):
                prompt += f"- 脸型：{face_diagnosis['face_shape']}\n"
            if face_diagnosis.get('eyelid_status'):
                prompt += f"- 眼睑：{face_diagnosis['eyelid_status']}\n"
            if face_diagnosis.get('lip_color'):
                prompt += f"- 口唇颜色：{face_diagnosis['lip_color']}\n"
            if face_diagnosis.get('skin_texture'):
                prompt += f"- 皮肤质地：{face_diagnosis['skin_texture']}\n"

        prompt += "请根据中医理论进行辨证，给出证型、辨证依据和调理建议。"

        service = DiagnosisService()
        result = service.diagnose(prompt)

        tongue_result = None
        tongue_details = data.get('tongue_details')
        if tongue_details and isinstance(tongue_details, dict) and 'confidence' in tongue_details:
            tongue_result = tongue_details
        elif tongue_desc:
            try:
                tongue_result = {
                    "tongue_color": tongue_desc,
                    "coating": "",
                    "fissure": "",
                    "tooth_mark": "",
                    "advanced": [],
                    "multilabel_probs": {}
                }
            except:
                pass

        knowledge_result = None
        try:
            symptom_list = [s.strip() for s in symptoms.replace('，', ',').split(',') if s.strip()]
            kb_results = knowledge_base.rule_based_diagnosis(
                symptom_list,
                tongue_desc=tongue_desc,
                pulse_desc=f"{pulse_type} {pulse_description}".strip()
            )
            if kb_results:
                knowledge_result = {
                    'top_matches': kb_results[:5],
                    'total_candidates': len(kb_results)
                }
        except Exception as e:
            print(f"知识库辨证失败: {e}")
            knowledge_result = {'top_matches': [], 'total_candidates': 0, 'error': str(e)}

        confidence_result = None
        try:
            confidence_result = confidence_service.comprehensive_evaluation(
                tongue_result, patient_data, result
            )
        except Exception as e:
            print(f"置信度评估失败: {e}")
            confidence_result = {'overall_score': 0.0, 'error': str(e)}

        response = {
            'success': result.get('success', False),
            'result': result.get('result', ''),
            'knowledge_base_baseline': knowledge_result,
            'confidence': confidence_result
        }

        return jsonify(response)

    @app.route('/api/knowledge_base/syndromes', methods=['GET'])
    def get_syndromes():
        category = request.args.get('category', '')
        try:
            if category:
                syndromes = knowledge_base.get_syndromes_by_category(category)
            else:
                syndromes = knowledge_base.get_all_syndromes()
            return jsonify({"success": True, "data": syndromes, "total": len(syndromes)})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})

    @app.route('/api/knowledge_base/syndrome/<code>', methods=['GET'])
    def get_syndrome_detail(code):
        try:
            syndrome = knowledge_base.get_syndrome_by_code(code)
            if not syndrome:
                return jsonify({"success": False, "error": "证型未找到"})
            rules = knowledge_base.get_rules_for_syndrome(code)
            syndrome['rules'] = rules
            return jsonify({"success": True, "data": syndrome})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})

    @app.route('/api/knowledge_base/diagnose', methods=['POST'])
    def kb_diagnose():
        data = request.json
        symptoms = data.get('symptoms', [])
        tongue_desc = data.get('tongue_desc', '')
        pulse_desc = data.get('pulse_desc', '')
        try:
            results = knowledge_base.rule_based_diagnosis(symptoms, tongue_desc, pulse_desc)
            return jsonify({
                "success": True,
                "data": results[:10],
                "total": len(results)
            })
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})

    @app.route('/api/diagnosis/save', methods=['POST'])
    def save_diagnosis():
        data = request.json
        patient_id = data.get('patient_id')
        diagnosis_text = data.get('diagnosis_result', '')
        confidence = data.get('confidence')
        confidence_score = None
        if confidence and isinstance(confidence, dict):
            confidence_score = confidence.get('overall_score')

        if not patient_id:
            return jsonify({'success': False, 'message': '缺少患者ID'}), 400

        try:
            record_code = f"MR{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:4].upper()}"
            medical_record = MedicalRecord(
                record_code=record_code,
                patient_id=patient_id,
                doctor_id=session.get('user_id', 1),
                chief_complaint=data.get('symptoms', '') or '',
                tongue_description=data.get('tongue_description', '') or '',
                pulse_description=data.get('pulse_description', '') or '',
                other_symptoms=data.get('other_symptoms', '') or '',
                doctor_diagnosis=diagnosis_text,
                notes=data.get('notes', '') or ''
            )
            db_session.add(medical_record)
            db_session.flush()

            system_diagnosis = SystemDiagnosis(
                record_id=medical_record.record_id,
                fusion_method="提示词融合+决策级加权",
                model_version="1.0",
                confidence_score=confidence_score,
                diagnosis_status="已完成"
            )
            db_session.add(system_diagnosis)
            db_session.flush()

            # 从诊断文本中提取证型并写入 syndrome_diagnosis_results
            if diagnosis_text:
                all_syndromes = SyndromeType.query.all()
                lines = diagnosis_text.split('\n')
                chunk = ''
                for i, line in enumerate(lines):
                    if '证型' in line:
                        chunk = line
                        if i + 1 < len(lines):
                            next_line = lines[i + 1].strip()
                            if next_line and not next_line.startswith('#') and not next_line.startswith('---'):
                                chunk += next_line
                        break
                chunk = chunk.replace('**', '').replace('*', '').replace('#', '').strip()
                if not chunk:
                    chunk = diagnosis_text[:100]
                matched = []
                for sx in all_syndromes:
                    name = sx.syndrome_name
                    core = name[:-1] if name.endswith('证') else name
                    if name in chunk or core in chunk:
                        matched.append(sx)
                        continue
                    overlap = sum(1 for ch in core if ch in chunk) / len(core)
                    if overlap >= (1.0 if len(core) == 2 else 0.75):
                        matched.append(sx)
                for i, sx in enumerate(matched):
                    result = SyndromeDiagnosisResult(
                        diagnosis_id=system_diagnosis.diagnosis_id,
                        syndrome_id=sx.syndrome_id,
                        confidence=max(0.9 - i * 0.1, 0.5),
                        ranking=i + 1
                    )
                    db_session.add(result)

            db_session.commit()

            return jsonify({
                'success': True,
                'message': '辨证结果已保存到病历',
                'record_id': medical_record.record_id
            })
        except Exception as e:
            db_session.rollback()
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/diagnosis/history/<int:patient_id>', methods=['GET'])
    def get_diagnosis_history(patient_id):
        try:
            records = db_session.query(MedicalRecord, SystemDiagnosis)\
                .outerjoin(SystemDiagnosis, MedicalRecord.record_id == SystemDiagnosis.record_id)\
                .filter(MedicalRecord.patient_id == patient_id)\
                .order_by(MedicalRecord.visit_time.desc())\
                .all()

            history = []
            for record, diagnosis in records:
                item = record.to_dict()
                if diagnosis:
                    item['confidence_score'] = diagnosis.confidence_score
                    item['diagnosis_status'] = diagnosis.diagnosis_status
                history.append(item)

            return jsonify({'success': True, 'history': history})
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/statistics/overview', methods=['GET'])
    def statistics_overview():
        try:
            total_patients = Patient.query.count()
            total_diagnosis = SystemDiagnosis.query.count()
            successful = SystemDiagnosis.query.filter_by(diagnosis_status='已完成').count()
            success_rate = round(successful / max(total_diagnosis, 1) * 100, 2)

            today = datetime.now().date()
            today_patients = Patient.query.filter(
                func.date(Patient.created_at) == today
            ).count()

            seven_days_ago = datetime.now() - timedelta(days=7)
            recent_diagnoses = SystemDiagnosis.query.filter(
                SystemDiagnosis.diagnosis_time >= seven_days_ago
            ).count()

            avg_time = 2.3

            return jsonify({
                'success': True,
                'statistics': {
                    'total_patients': total_patients,
                    'total_diagnosis': total_diagnosis,
                    'success_rate': success_rate,
                    'avg_time': avg_time,
                    'today_patients': today_patients,
                    'recent_diagnoses': recent_diagnoses
                }
            })
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 500

    @app.route('/api/multi_turn_diagnose', methods=['POST'])
    def multi_turn_diagnose():
        data = request.json
        info = data.get('info', '')
        if not info:
            return jsonify({"success": False, "error": "信息为空"})
        # 构造提示词，要求 DeepSeek 基于问诊记录辨证
        prompt = f"以下是与患者的问诊记录：\n{info}\n请根据中医理论进行辨证，给出证型、辨证依据和调理建议。"
        service = DiagnosisService()
        result = service.diagnose(prompt)
        return jsonify(result)
    
    @app.route('/api/analyze_tongue', methods=['POST'])
    def analyze_tongue():
        if 'file' not in request.files:
            return jsonify({"success": False, "error": "没有文件"})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "error": "文件名为空"})
        
        # 保存上传的图片到临时文件
        import tempfile
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name
        
        try:
            result = tongue_service.analyze(tmp_path)
            # 生成自然语言描述
            description = f"舌{result['tongue_color']}，{result['coating']}，{result['fissure']}，{result['tooth_mark']}"
            return jsonify({"success": True, "result": description, "details": result})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})
        finally:
            os.unlink(tmp_path)  # 删除临时文件
    
    
    # 主页面路由
    # 登录页面
    @app.route('/login')
    def login_page():
        # 如果已登录，重定向到主页
        if 'user_id' in session:
            return redirect('/')
        return render_template('login.html')
    
    # 主页（需要登录）
    @app.route('/')
    def index():
        # 检查是否登录
        if 'user_id' not in session:
            return redirect('/login')
        return render_template('index.html')
     # 添加静态文件路由（重要！）
    @app.route('/static/<path:filename>')
    def serve_static(filename):
        return send_from_directory('static', filename)
    
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        return send_from_directory('static/uploads', filename)

    # 注销路由
    @app.route('/logout')
    def logout_page():
        session.clear()
        return redirect('/login')
    

    
    # 关闭数据库连接
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        db_session.remove()
    
    return app
    

if __name__ == '__main__':
    app = create_app()
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )