"""
用户认证相关路由
"""
from flask import Blueprint, request, jsonify, session
from datetime import datetime
from models.user import User
from database.db_connection import db_session
from utils.validators import validate_login_data

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        print(f"收到登录请求: {request.get_json()}")
        
        data = request.get_json()
        
        # 验证数据
        errors = validate_login_data(data)
        if errors:
            return jsonify({'success': False, 'errors': errors}), 400
        
        username = data.get('username')
        password = data.get('password')
        
        print(f"查询用户: {username}")
        
        # 查询用户
        user = User.query.filter_by(username=username).first()
        
        if not user:
            print(f"用户 {username} 不存在")
            return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
        
        print(f"=== 用户信息 ===")
        print(f"用户名: {user.username}")
        print(f"用户ID: {user.user_id}")
        print(f"密码哈希: {user.password_hash}")
        print(f"哈希类型: {type(user.password_hash)}")
        print(f"哈希长度: {len(user.password_hash) if user.password_hash else 0}")
        
        # 验证密码 - 先手动验证
        print(f"\n=== 密码验证 ===")
        print(f"输入的密码: {password}")
        
        # 方法1：直接比较（如果密码是明文）
        print(f"直接比较: {user.password_hash == password}")
        
        # 方法2：检查是否是MD5哈希
        import hashlib
        md5_hash = hashlib.md5(password.encode()).hexdigest()
        print(f"MD5哈希: {md5_hash}")
        print(f"MD5比较: {user.password_hash == md5_hash}")
        
        # 方法3：检查是否是MD5加盐
        salt = 'tcm_salt'
        salted_hash = hashlib.md5((password + salt).encode()).hexdigest()
        print(f"加盐MD5: {salted_hash}")
        print(f"加盐比较: {user.password_hash == salted_hash}")
        
        # 方法4：检查是否是SHA256
        sha256_hash = hashlib.sha256(password.encode()).hexdigest()
        print(f"SHA256哈希: {sha256_hash}")
        print(f"SHA256比较: {user.password_hash == sha256_hash}")
        
        # 方法5：检查是否是SHA256加盐
        salted_sha256 = hashlib.sha256((password + salt).encode()).hexdigest()
        print(f"加盐SHA256: {salted_sha256}")
        print(f"加盐SHA256比较: {user.password_hash == salted_sha256}")
        
        # 现在尝试调用check_password方法
        print("\n=== 调用check_password方法 ===")
        try:
            password_correct = user.check_password(password)
            print(f"check_password结果: {password_correct}")
        except Exception as e:
            print(f"check_password出错: {str(e)}")
            import traceback
            traceback.print_exc()
            # 如果出错，使用手动验证
            password_correct = False
            # 尝试所有可能的验证方式
            if user.password_hash == password:
                password_correct = True
            elif user.password_hash == md5_hash:
                password_correct = True
            elif user.password_hash == salted_hash:
                password_correct = True
            elif user.password_hash == sha256_hash:
                password_correct = True
            elif user.password_hash == salted_sha256:
                password_correct = True
            
            print(f"手动验证结果: {password_correct}")
        
        if not password_correct:
            print("密码错误")
            return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
        
        if not user.is_active:
            return jsonify({'success': False, 'message': '用户已被禁用'}), 401
        
        # 更新最后登录时间
        user.last_login = datetime.now()
        db_session.commit()
        
        print(f"用户 {username} 登录成功")
        
        # 设置session
        session['user_id'] = user.user_id
        session['username'] = user.username
        session['user_type'] = user.user_type
        session.permanent = True
        
        return jsonify({
            'success': True,
            'message': '登录成功',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db_session.rollback()
        print(f"登录过程出错: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': '服务器内部错误'}), 500
@auth_bp.route('/logout', methods=['POST'])
def logout():
    """用户登出"""
    try:
        # 清除session
        session.clear()
        return jsonify({
            'success': True,
            'message': '已退出登录'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@auth_bp.route('/current_user', methods=['GET'])
def get_current_user():
    """获取当前用户信息"""
    try:
        # 检查是否登录
        if 'user_id' not in session:
            return jsonify({
                'success': False,
                'is_logged_in': False,
                'message': '未登录'
            }), 401
        
        user_id = session['user_id']
        user = User.query.get(user_id)
        
        if not user:
            session.clear()
            return jsonify({
                'success': False,
                'is_logged_in': False,
                'message': '用户不存在'
            }), 404
        
        return jsonify({
            'success': True,
            'is_logged_in': True,
            'user': user.to_dict()
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册（用于添加新医生）"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['username', 'password', 'real_name', 'user_type']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'message': f'缺少必需字段: {field}'}), 400
        
        # 检查用户名是否已存在
        existing_user = User.query.filter_by(username=data['username']).first()
        if existing_user:
            return jsonify({'success': False, 'message': '用户名已存在'}), 400
        
        # 创建新用户
        user = User(
            username=data['username'],
            real_name=data['real_name'],
            user_type=data['user_type'],
            title=data.get('title', ''),
            hospital=data.get('hospital', ''),
            email=data.get('email', ''),
            phone=data.get('phone', ''),
            is_active=True
        )
        
        # 设置密码
        user.set_password(data['password'])
        
        db_session.add(user)
        db_session.commit()
        
        return jsonify({
            'success': True,
            'message': '注册成功',
            'user': user.to_dict()
        })
        
    except Exception as e:
        db_session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500