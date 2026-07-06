"""
数据验证器
"""
import re

def validate_login_data(data):
    """验证登录数据"""
    errors = []
    
    if not data.get('username'):
        errors.append('用户名不能为空')
    
    if not data.get('password'):
        errors.append('密码不能为空')
    
    return errors

def validate_patient_data(data):
    """验证患者数据"""
    errors = []
    
    if not data.get('name'):
        errors.append('患者姓名不能为空')
    
    if not data.get('gender'):
        errors.append('性别不能为空')
    
    age = data.get('age')
    if age is not None:
        try:
            age = int(age)
            if age < 0 or age > 150:
                errors.append('年龄必须在0-150之间')
        except ValueError:
            errors.append('年龄必须是数字')
    
    phone = data.get('phone')
    if phone and not re.match(r'^1[3-9]\d{9}$', phone):
        errors.append('手机号码格式不正确')
    
    return errors

def validate_medical_record_data(data):
    """验证病历数据"""
    errors = []
    
    if not data.get('patient_id'):
        errors.append('患者ID不能为空')
    
    if not data.get('chief_complaint'):
        errors.append('主诉不能为空')
    
    return errors

def validate_email(email):
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_id_card(id_card):
    """验证身份证号格式（简化版）"""
    if not id_card:
        return True
    
    pattern = r'^[1-9]\d{5}(18|19|20)\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{3}[\dXx]$'
    return re.match(pattern, id_card) is not None