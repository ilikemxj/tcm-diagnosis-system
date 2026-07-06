"""
图像处理相关路由
"""
from flask import Blueprint, request, jsonify
import os
from werkzeug.utils import secure_filename
from config import Config
from services.image_service import ImageService

image_bp = Blueprint('image', __name__)
image_service = ImageService()

def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_IMAGE_EXTENSIONS
"""
@image_bp.route('/upload', methods=['POST'])
def upload_image():
    #上传图像
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有文件'}), 400
        
        file = request.files['file']
        image_type = request.form.get('type', 'tongue')  # tongue, face, other
        
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False, 
                'message': f'不允许的文件类型，仅支持: {", ".join(Config.ALLOWED_IMAGE_EXTENSIONS)}'
            }), 400
        
        # 安全文件名
        filename = secure_filename(file.filename)
        
        # 生成唯一文件名
        import uuid
        unique_filename = f"{image_type}_{uuid.uuid4().hex[:8]}_{filename}"
        filepath = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
        
        # 保存文件
        file.save(filepath)
        
        # 处理图像（调整大小等）
        processed_info = image_service.process_image(filepath)
        
        # 生成缩略图
        thumbnail_path = image_service.create_thumbnail(filepath)
        
        # 提取基础特征
        features = image_service.extract_basic_features(filepath)
        
        return jsonify({
            'success': True,
            'message': '图像上传成功',
            'filename': unique_filename,
            'filepath': filepath.replace(Config.BASE_DIR, ''),
            'thumbnail_path': thumbnail_path.replace(Config.BASE_DIR, '') if thumbnail_path else None,
            'image_info': processed_info,
            'features': features
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500
"""
@image_bp.route('/upload', methods=['POST'])
def upload_image():
    '''上传图像'''
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有文件'}), 400
        
        file = request.files['file']
        image_type = request.form.get('type', 'tongue')  # tongue, face, other
        
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                'success': False, 
                'message': f'不允许的文件类型，仅支持: {", ".join(Config.ALLOWED_IMAGE_EXTENSIONS)}'
            }), 400
        
        # 安全文件名
        filename = secure_filename(file.filename)
        
        # 生成唯一文件名
        import uuid
        unique_filename = f"{image_type}_{uuid.uuid4().hex[:8]}_{filename}"
        filepath = os.path.join(Config.UPLOAD_FOLDER, unique_filename)
        
        # 确保目录存在
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        # 保存文件
        file.save(filepath)
        
        # 处理图像（调整大小等）
        processed_info = image_service.process_image(filepath)
        
        # 生成缩略图
        thumbnail_path = image_service.create_thumbnail(filepath)
        
        # 提取基础特征
        features = image_service.extract_basic_features(filepath)
        
        # 返回相对路径（重要！）
        relative_path = filepath.replace(Config.BASE_DIR, '')
        thumbnail_relative = thumbnail_path.replace(Config.BASE_DIR, '') if thumbnail_path else None
        
        return jsonify({
            'success': True,
            'message': '图像上传成功',
            'filename': unique_filename,
            'filepath': relative_path,  # 相对路径
            'thumbnail_path': thumbnail_relative,  # 相对路径
            'image_info': processed_info,
            'features': features
        })
        
    except Exception as e:
        print(f"上传图像错误: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# 添加图像预览路由
@image_bp.route('/preview/<filename>', methods=['GET'])
def preview_image(filename):
    """预览图像"""
    try:
        return send_from_directory(Config.UPLOAD_FOLDER, filename)
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 404

@image_bp.route('/analyze', methods=['POST'])
def analyze_image():
    """分析图像"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        
        if not image_path:
            return jsonify({'success': False, 'message': '需要图像路径'}), 400
        
        # 完整路径
        full_path = os.path.join(Config.BASE_DIR, image_path.lstrip('/'))
        
        if not os.path.exists(full_path):
            return jsonify({'success': False, 'message': '图像文件不存在'}), 404
        
        # 分析图像
        analysis_result = image_service.analyze_tongue_image(full_path)
        
        return jsonify({
            'success': True,
            'result': analysis_result
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@image_bp.route('/features', methods=['POST'])
def extract_features():
    """提取图像特征"""
    try:
        data = request.get_json()
        image_path = data.get('image_path')
        
        if not image_path:
            return jsonify({'success': False, 'message': '需要图像路径'}), 400
        
        # 完整路径
        full_path = os.path.join(Config.BASE_DIR, image_path.lstrip('/'))
        
        if not os.path.exists(full_path):
            return jsonify({'success': False, 'message': '图像文件不存在'}), 404
        
        # 提取特征
        features = image_service.extract_features(full_path)
        
        return jsonify({
            'success': True,
            'features': features
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@image_bp.route('/list', methods=['GET'])
def list_images():
    """列出已上传的图像"""
    try:
        import glob
        images = []
        
        for ext in Config.ALLOWED_IMAGE_EXTENSIONS:
            pattern = os.path.join(Config.UPLOAD_FOLDER, f'*.{ext}')
            for filepath in glob.glob(pattern):
                filename = os.path.basename(filepath)
                stat = os.stat(filepath)
                
                images.append({
                    'filename': filename,
                    'filepath': filepath.replace(Config.BASE_DIR, ''),
                    'size': stat.st_size,
                    'created_time': stat.st_ctime
                })
        
        return jsonify({
            'success': True,
            'images': images
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500