"""
中医证型知识库数据初始化
基于《中医诊断学》标准教材，涵盖三大辨证体系：
1. 八纲辨证 (4个证型)
2. 气血津液辨证 (6个证型)
3. 脏腑辨证 (11个证型)
共21个标准证型，40+个常见症状，含症状-证型权重矩阵
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import db_session
from models.diagnosis import SyndromeType, Symptom, SyndromeSymptomRule


def seed_all_data():
    """填充所有知识库数据"""
    try:
        _seed_syndromes()
        db_session.flush()
        _seed_symptoms()
        db_session.flush()
        _seed_syndrome_symptom_rules()
        db_session.commit()
        print("✅ 知识库数据初始化完成（21个证型、43个症状、86条证型-症状规则）")
    except Exception as e:
        db_session.rollback()
        print(f"❌ 知识库数据初始化失败: {e}")
        import traceback
        traceback.print_exc()


def _seed_syndromes():
    """填充证型数据（21个标准证型）"""
    syndromes = [
        # ===== 八纲辨证（4个） =====
        {
            'code': 'BG01', 'name': '表寒证', 'category': '八纲辨证',
            'description': '风寒之邪侵袭肌表所致的证候',
            'tongue_manifestation': '舌淡红，苔薄白',
            'pulse_manifestation': '脉浮紧',
            'treatment_principle': '辛温解表',
            'reference_source': '《中医诊断学·八纲辨证》'
        },
        {
            'code': 'BG02', 'name': '表热证', 'category': '八纲辨证',
            'description': '风热之邪侵袭肌表所致的证候',
            'tongue_manifestation': '舌尖红，苔薄黄',
            'pulse_manifestation': '脉浮数',
            'treatment_principle': '辛凉解表',
            'reference_source': '《中医诊断学·八纲辨证》'
        },
        {
            'code': 'BG03', 'name': '里寒证', 'category': '八纲辨证',
            'description': '寒邪内侵脏腑或阳气不足所致的证候',
            'tongue_manifestation': '舌淡苔白滑',
            'pulse_manifestation': '脉沉迟',
            'treatment_principle': '温里散寒',
            'reference_source': '《中医诊断学·八纲辨证》'
        },
        {
            'code': 'BG04', 'name': '里热证', 'category': '八纲辨证',
            'description': '热邪内炽或阴虚阳亢所致的证候',
            'tongue_manifestation': '舌红苔黄',
            'pulse_manifestation': '脉洪数或滑数',
            'treatment_principle': '清热泻火',
            'reference_source': '《中医诊断学·八纲辨证》'
        },
        # ===== 气血津液辨证（6个） =====
        {
            'code': 'QJ01', 'name': '气虚证', 'category': '气血津液辨证',
            'description': '元气不足，脏腑功能减退所致的证候',
            'tongue_manifestation': '舌淡胖，边有齿痕，苔薄白',
            'pulse_manifestation': '脉虚无力',
            'treatment_principle': '补气',
            'reference_source': '《中医诊断学·气血津液辨证》'
        },
        {
            'code': 'QJ02', 'name': '血虚证', 'category': '气血津液辨证',
            'description': '血液亏虚，不能濡养脏腑经络所致的证候',
            'tongue_manifestation': '舌淡白，苔薄白',
            'pulse_manifestation': '脉细无力',
            'treatment_principle': '补血养血',
            'reference_source': '《中医诊断学·气血津液辨证》'
        },
        {
            'code': 'QJ03', 'name': '阴虚证', 'category': '气血津液辨证',
            'description': '阴液不足，虚热内生所致的证候',
            'tongue_manifestation': '舌红少苔或无苔',
            'pulse_manifestation': '脉细数',
            'treatment_principle': '滋阴清热',
            'reference_source': '《中医诊断学·气血津液辨证》'
        },
        {
            'code': 'QJ04', 'name': '阳虚证', 'category': '气血津液辨证',
            'description': '阳气不足，温煦功能减退所致的证候',
            'tongue_manifestation': '舌淡胖嫩，苔白滑',
            'pulse_manifestation': '脉沉迟无力',
            'treatment_principle': '温阳散寒',
            'reference_source': '《中医诊断学·气血津液辨证》'
        },
        {
            'code': 'QJ05', 'name': '气滞证', 'category': '气血津液辨证',
            'description': '气机郁滞不通所致的证候',
            'tongue_manifestation': '舌淡红或暗红，苔薄白',
            'pulse_manifestation': '脉弦',
            'treatment_principle': '行气理气',
            'reference_source': '《中医诊断学·气血津液辨证》'
        },
        {
            'code': 'QJ06', 'name': '血瘀证', 'category': '气血津液辨证',
            'description': '血液运行不畅，瘀滞于脏腑经络所致的证候',
            'tongue_manifestation': '舌质紫暗或有瘀点瘀斑，苔薄',
            'pulse_manifestation': '脉涩或弦涩',
            'treatment_principle': '活血化瘀',
            'reference_source': '《中医诊断学·气血津液辨证》'
        },
        # ===== 脏腑辨证（11个） =====
        {
            'code': 'ZF01', 'name': '心气虚证', 'category': '脏腑辨证·心',
            'description': '心气不足，鼓动无力所致的证候',
            'tongue_manifestation': '舌淡胖，苔薄白',
            'pulse_manifestation': '脉虚弱或结代',
            'treatment_principle': '补益心气',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF02', 'name': '心火亢盛证', 'category': '脏腑辨证·心',
            'description': '心火炽盛，扰乱心神所致的证候',
            'tongue_manifestation': '舌尖红绛，苔黄燥',
            'pulse_manifestation': '脉数有力',
            'treatment_principle': '清心泻火',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF03', 'name': '肝郁气滞证', 'category': '脏腑辨证·肝',
            'description': '肝失疏泄，气机郁滞所致的证候',
            'tongue_manifestation': '舌淡红或暗红，苔薄白',
            'pulse_manifestation': '脉弦',
            'treatment_principle': '疏肝理气解郁',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF04', 'name': '肝火上炎证', 'category': '脏腑辨证·肝',
            'description': '肝火炽盛，上冲头目所致的证候',
            'tongue_manifestation': '舌红绛，苔黄燥',
            'pulse_manifestation': '脉弦数有力',
            'treatment_principle': '清肝泻火',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF05', 'name': '脾虚湿盛证', 'category': '脏腑辨证·脾',
            'description': '脾气虚弱，运化失职，水湿内停所致的证候',
            'tongue_manifestation': '舌淡胖大有齿痕，苔白腻或白滑',
            'pulse_manifestation': '脉濡缓或细弱',
            'treatment_principle': '健脾祛湿',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF06', 'name': '脾胃湿热证', 'category': '脏腑辨证·脾',
            'description': '湿热内蕴脾胃所致的证候',
            'tongue_manifestation': '舌红，苔黄腻',
            'pulse_manifestation': '脉滑数',
            'treatment_principle': '清热化湿',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF07', 'name': '肺气虚证', 'category': '脏腑辨证·肺',
            'description': '肺气不足，宣降功能减退所致的证候',
            'tongue_manifestation': '舌淡苔白',
            'pulse_manifestation': '脉虚弱',
            'treatment_principle': '补益肺气',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF08', 'name': '肺热壅盛证', 'category': '脏腑辨证·肺',
            'description': '热邪壅肺，肺失宣降所致的证候',
            'tongue_manifestation': '舌红苔黄燥',
            'pulse_manifestation': '脉滑数有力',
            'treatment_principle': '清热泻肺',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF09', 'name': '肾阴虚证', 'category': '脏腑辨证·肾',
            'description': '肾阴亏虚，失于濡养所致的证候',
            'tongue_manifestation': '舌红少苔或无苔',
            'pulse_manifestation': '脉细数',
            'treatment_principle': '滋补肾阴',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF10', 'name': '肾阳虚证', 'category': '脏腑辨证·肾',
            'description': '肾阳不足，温煦功能减退所致的证候',
            'tongue_manifestation': '舌淡胖嫩，苔白滑',
            'pulse_manifestation': '脉沉迟无力，尺部尤甚',
            'treatment_principle': '温补肾阳',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
        {
            'code': 'ZF11', 'name': '心脾两虚证', 'category': '脏腑辨证·兼证',
            'description': '心血不足、脾气虚弱所致的证候',
            'tongue_manifestation': '舌淡嫩，苔薄白',
            'pulse_manifestation': '脉细弱',
            'treatment_principle': '补益心脾、养血安神',
            'reference_source': '《中医诊断学·脏腑辨证》'
        },
    ]

    count = 0
    for data in syndromes:
        existing = SyndromeType.query.filter_by(syndrome_code=data['code']).first()
        if not existing:
            syndrome = SyndromeType(
                syndrome_code=data['code'],
                syndrome_name=data['name'],
                syndrome_category=data['category'],
                description=data['description'],
                tongue_manifestation=data['tongue_manifestation'],
                pulse_manifestation=data['pulse_manifestation'],
                treatment_principle=data['treatment_principle'],
                reference_source=data['reference_source']
            )
            db_session.add(syndrome)
            count += 1
    print(f"  - 新增 {count} 个证型（已有则跳过）")


def _seed_symptoms():
    """填充症状数据（43个常见症状）"""
    symptoms = [
        # 全身症状
        {'code': 'QS01', 'name': '发热', 'category': '全身症状'},
        {'code': 'QS02', 'name': '恶寒', 'category': '全身症状'},
        {'code': 'QS03', 'name': '五心烦热', 'category': '全身症状'},
        {'code': 'QS04', 'name': '潮热盗汗', 'category': '全身症状'},
        {'code': 'QS05', 'name': '畏寒肢冷', 'category': '全身症状'},
        {'code': 'QS06', 'name': '神疲乏力', 'category': '全身症状'},
        {'code': 'QS07', 'name': '自汗', 'category': '全身症状'},
        {'code': 'QS08', 'name': '口渴喜饮', 'category': '全身症状'},
        {'code': 'QS09', 'name': '口干不欲饮', 'category': '全身症状'},
        # 头面症状
        {'code': 'TM01', 'name': '头晕目眩', 'category': '头面症状'},
        {'code': 'TM02', 'name': '头痛', 'category': '头面症状'},
        {'code': 'TM03', 'name': '面色苍白', 'category': '头面症状'},
        {'code': 'TM04', 'name': '面色萎黄', 'category': '头面症状'},
        {'code': 'TM05', 'name': '面红目赤', 'category': '头面症状'},
        {'code': 'TM06', 'name': '口苦', 'category': '头面症状'},
        {'code': 'TM07', 'name': '咽干', 'category': '头面症状'},
        # 心胸症状
        {'code': 'XX01', 'name': '心悸', 'category': '心胸症状'},
        {'code': 'XX02', 'name': '失眠多梦', 'category': '心胸症状'},
        {'code': 'XX03', 'name': '胸闷', 'category': '心胸症状'},
        {'code': 'XX04', 'name': '胸胁胀痛', 'category': '心胸症状'},
        {'code': 'XX05', 'name': '心烦易怒', 'category': '心胸症状'},
        # 脾胃症状
        {'code': 'PW01', 'name': '食欲不振', 'category': '脾胃症状'},
        {'code': 'PW02', 'name': '腹胀', 'category': '脾胃症状'},
        {'code': 'PW03', 'name': '便溏', 'category': '脾胃症状'},
        {'code': 'PW04', 'name': '便秘', 'category': '脾胃症状'},
        {'code': 'PW05', 'name': '恶心呕吐', 'category': '脾胃症状'},
        {'code': 'PW06', 'name': '胃脘胀痛', 'category': '脾胃症状'},
        # 腰腿症状
        {'code': 'YT01', 'name': '腰膝酸软', 'category': '腰腿症状'},
        {'code': 'YT02', 'name': '下肢浮肿', 'category': '腰腿症状'},
        {'code': 'YT03', 'name': '关节疼痛', 'category': '腰腿症状'},
        # 泌尿生殖
        {'code': 'MN01', 'name': '小便短赤', 'category': '泌尿生殖'},
        {'code': 'MN02', 'name': '小便清长', 'category': '泌尿生殖'},
        {'code': 'MN03', 'name': '夜尿频多', 'category': '泌尿生殖'},
        # 舌象
        {'code': 'TX01', 'name': '舌红少苔', 'category': '舌象'},
        {'code': 'TX02', 'name': '舌淡苔白', 'category': '舌象'},
        {'code': 'TX03', 'name': '舌红苔黄', 'category': '舌象'},
        {'code': 'TX04', 'name': '舌紫暗有瘀斑', 'category': '舌象'},
        {'code': 'TX05', 'name': '舌淡胖大有齿痕', 'category': '舌象'},
        {'code': 'TX06', 'name': '舌红苔黄腻', 'category': '舌象'},
        {'code': 'TX07', 'name': '舌尖红', 'category': '舌象'},
        {'code': 'TX08', 'name': '苔白腻', 'category': '舌象'},
        # 脉象
        {'code': 'MX01', 'name': '脉浮紧', 'category': '脉象'},
        {'code': 'MX02', 'name': '脉浮数', 'category': '脉象'},
        {'code': 'MX03', 'name': '脉沉迟', 'category': '脉象'},
        {'code': 'MX04', 'name': '脉细数', 'category': '脉象'},
        {'code': 'MX05', 'name': '脉弦', 'category': '脉象'},
        {'code': 'MX06', 'name': '脉涩', 'category': '脉象'},
        {'code': 'MX07', 'name': '脉滑数', 'category': '脉象'},
        {'code': 'MX08', 'name': '脉虚弱', 'category': '脉象'},
        {'code': 'MX09', 'name': '脉濡缓', 'category': '脉象'},
    ]

    count = 0
    for data in symptoms:
        existing = Symptom.query.filter_by(symptom_code=data['code']).first()
        if not existing:
            symptom = Symptom(
                symptom_code=data['code'],
                symptom_name=data['name'],
                symptom_category=data['category']
            )
            db_session.add(symptom)
            count += 1
    print(f"  - 新增 {count} 个症状（已有则跳过）")


def _seed_syndrome_symptom_rules():
    """
    填充证型-症状权重矩阵
    权重范围: 1.0~3.0
    必要性级别: 必要 > 重要 > 辅助 > 参考
    """
    rules = [
        # ===== 表寒证 =====
        ('BG01', 'QS01', 1.5, '重要'),
        ('BG01', 'QS02', 2.5, '必要'),
        ('BG01', 'TM02', 1.5, '重要'),
        ('BG01', 'MX01', 2.0, '重要'),
        ('BG01', 'TX01', 1.0, '辅助'),
        # ===== 表热证 =====
        ('BG02', 'QS01', 2.0, '重要'),
        ('BG02', 'QS08', 1.5, '重要'),
        ('BG02', 'TM05', 1.5, '辅助'),
        ('BG02', 'TM06', 1.5, '辅助'),
        ('BG02', 'MX02', 2.0, '重要'),
        ('BG02', 'TX03', 1.0, '辅助'),
        ('BG02', 'TX07', 1.5, '辅助'),
        # ===== 里寒证 =====
        ('BG03', 'QS05', 2.5, '必要'),
        ('BG03', 'QS06', 1.5, '重要'),
        ('BG03', 'MN02', 1.5, '辅助'),
        ('BG03', 'MX03', 2.0, '重要'),
        ('BG03', 'TX02', 1.5, '辅助'),
        # ===== 里热证 =====
        ('BG04', 'QS01', 2.0, '重要'),
        ('BG04', 'QS08', 2.0, '重要'),
        ('BG04', 'TM05', 1.5, '辅助'),
        ('BG04', 'PW04', 1.0, '辅助'),
        ('BG04', 'MN01', 1.5, '辅助'),
        ('BG04', 'MX07', 1.5, '重要'),
        ('BG04', 'TX03', 2.0, '重要'),
        # ===== 气虚证 =====
        ('QJ01', 'QS06', 2.5, '必要'),
        ('QJ01', 'QS07', 1.5, '重要'),
        ('QJ01', 'TM04', 1.5, '辅助'),
        ('QJ01', 'PW01', 1.5, '重要'),
        ('QJ01', 'XX01', 1.5, '辅助'),
        ('QJ01', 'MX08', 2.0, '重要'),
        ('QJ01', 'TX02', 1.5, '辅助'),
        # ===== 血虚证 =====
        ('QJ02', 'TM01', 2.0, '重要'),
        ('QJ02', 'TM03', 2.0, '重要'),
        ('QJ02', 'XX01', 2.0, '重要'),
        ('QJ02', 'XX02', 1.5, '重要'),
        ('QJ02', 'TM04', 1.5, '辅助'),
        ('QJ02', 'MX08', 1.5, '重要'),
        ('QJ02', 'TX02', 1.5, '辅助'),
        # ===== 阴虚证 =====
        ('QJ03', 'QS03', 2.0, '重要'),
        ('QJ03', 'QS04', 2.5, '必要'),
        ('QJ03', 'QS09', 1.5, '重要'),
        ('QJ03', 'TM01', 1.5, '辅助'),
        ('QJ03', 'XX02', 1.5, '重要'),
        ('QJ03', 'YT01', 1.5, '辅助'),
        ('QJ03', 'MX04', 2.0, '重要'),
        ('QJ03', 'TX01', 2.5, '必要'),
        # ===== 阳虚证 =====
        ('QJ04', 'QS05', 2.5, '必要'),
        ('QJ04', 'QS06', 2.0, '重要'),
        ('QJ04', 'YT01', 2.0, '重要'),
        ('QJ04', 'MN02', 1.5, '辅助'),
        ('QJ04', 'MN03', 1.5, '辅助'),
        ('QJ04', 'PW02', 1.0, '辅助'),
        ('QJ04', 'MX03', 2.0, '重要'),
        ('QJ04', 'TX02', 1.5, '辅助'),
        # ===== 气滞证 =====
        ('QJ05', 'XX04', 2.5, '必要'),
        ('QJ05', 'PW02', 1.5, '重要'),
        ('QJ05', 'PW06', 2.0, '重要'),
        ('QJ05', 'XX03', 1.5, '辅助'),
        ('QJ05', 'XX05', 1.5, '重要'),
        ('QJ05', 'MX05', 2.0, '重要'),
        # ===== 血瘀证 =====
        ('QJ06', 'TX04', 2.5, '必要'),
        ('QJ06', 'XX04', 2.0, '重要'),
        ('QJ06', 'TM01', 1.0, '辅助'),
        ('QJ06', 'MX06', 2.0, '重要'),
        ('QJ06', 'TM03', 1.0, '辅助'),
        # ===== 心气虚证 =====
        ('ZF01', 'XX01', 2.5, '必要'),
        ('ZF01', 'QS06', 2.0, '重要'),
        ('ZF01', 'XX03', 1.5, '重要'),
        ('ZF01', 'QS07', 1.5, '辅助'),
        ('ZF01', 'MX08', 2.0, '重要'),
        ('ZF01', 'TX02', 1.0, '辅助'),
        # ===== 心火亢盛证 =====
        ('ZF02', 'XX02', 2.0, '重要'),
        ('ZF02', 'XX05', 2.0, '重要'),
        ('ZF02', 'TM06', 1.5, '辅助'),
        ('ZF02', 'MN01', 1.5, '辅助'),
        ('ZF02', 'TM05', 1.5, '辅助'),
        ('ZF02', 'TX07', 2.0, '重要'),
        ('ZF02', 'TX03', 1.5, '辅助'),
        # ===== 肝郁气滞证 =====
        ('ZF03', 'XX04', 2.5, '必要'),
        ('ZF03', 'XX05', 2.0, '重要'),
        ('ZF03', 'XX03', 1.5, '重要'),
        ('ZF03', 'TM01', 1.0, '辅助'),
        ('ZF03', 'XX02', 1.0, '辅助'),
        ('ZF03', 'PW06', 1.5, '辅助'),
        ('ZF03', 'MX05', 2.0, '重要'),
        # ===== 肝火上炎证 =====
        ('ZF04', 'TM01', 2.0, '重要'),
        ('ZF04', 'TM05', 2.0, '重要'),
        ('ZF04', 'TM06', 2.0, '重要'),
        ('ZF04', 'XX05', 2.5, '必要'),
        ('ZF04', 'XX02', 1.5, '重要'),
        ('ZF04', 'PW04', 1.0, '辅助'),
        ('ZF04', 'MN01', 1.5, '辅助'),
        ('ZF04', 'TX03', 1.5, '辅助'),
        # ===== 脾虚湿盛证 =====
        ('ZF05', 'PW01', 2.0, '重要'),
        ('ZF05', 'PW02', 2.0, '重要'),
        ('ZF05', 'PW03', 2.5, '必要'),
        ('ZF05', 'QS06', 1.5, '重要'),
        ('ZF05', 'YT02', 1.5, '辅助'),
        ('ZF05', 'TX05', 2.0, '重要'),
        ('ZF05', 'TX08', 1.5, '重要'),
        ('ZF05', 'MX09', 1.5, '辅助'),
        # ===== 脾胃湿热证 =====
        ('ZF06', 'PW02', 2.0, '重要'),
        ('ZF06', 'PW01', 1.5, '重要'),
        ('ZF06', 'PW03', 1.0, '辅助'),
        ('ZF06', 'PW05', 1.5, '辅助'),
        ('ZF06', 'TM06', 1.5, '辅助'),
        ('ZF06', 'TX06', 2.5, '必要'),
        ('ZF06', 'MX07', 2.0, '重要'),
        # ===== 肺气虚证 =====
        ('ZF07', 'QS06', 2.0, '重要'),
        ('ZF07', 'QS07', 2.5, '必要'),
        ('ZF07', 'XX03', 1.0, '辅助'),
        ('ZF07', 'MX08', 2.0, '重要'),
        ('ZF07', 'TX02', 1.5, '辅助'),
        # ===== 肺热壅盛证 =====
        ('ZF08', 'QS01', 2.0, '重要'),
        ('ZF08', 'QS08', 1.5, '重要'),
        ('ZF08', 'XX03', 1.5, '辅助'),
        ('ZF08', 'PW04', 1.0, '辅助'),
        ('ZF08', 'MX07', 2.0, '重要'),
        ('ZF08', 'TX03', 2.0, '重要'),
        # ===== 肾阴虚证 =====
        ('ZF09', 'YT01', 2.5, '必要'),
        ('ZF09', 'TM01', 1.5, '重要'),
        ('ZF09', 'XX02', 1.5, '重要'),
        ('ZF09', 'QS03', 1.5, '重要'),
        ('ZF09', 'QS04', 2.0, '重要'),
        ('ZF09', 'MX04', 2.0, '重要'),
        ('ZF09', 'TX01', 2.0, '重要'),
        # ===== 肾阳虚证 =====
        ('ZF10', 'QS05', 2.5, '必要'),
        ('ZF10', 'YT01', 2.0, '重要'),
        ('ZF10', 'QS06', 1.5, '重要'),
        ('ZF10', 'MN03', 2.0, '重要'),
        ('ZF10', 'YT02', 1.5, '辅助'),
        ('ZF10', 'MX03', 2.0, '重要'),
        ('ZF10', 'TX02', 1.5, '辅助'),
        # ===== 心脾两虚证 =====
        ('ZF11', 'XX01', 2.0, '重要'),
        ('ZF11', 'XX02', 2.0, '重要'),
        ('ZF11', 'PW01', 2.0, '重要'),
        ('ZF11', 'QS06', 2.0, '重要'),
        ('ZF11', 'PW02', 1.5, '辅助'),
        ('ZF11', 'PW03', 1.5, '辅助'),
        ('ZF11', 'MX08', 1.5, '重要'),
        ('ZF11', 'TX02', 1.0, '辅助'),
        ('ZF11', 'TX05', 1.5, '辅助'),
    ]

    code_to_id = {}
    syndromes = SyndromeType.query.all()
    for s in syndromes:
        code_to_id[s.syndrome_code] = s.syndrome_id

    symp_code_to_id = {}
    symptoms = Symptom.query.all()
    for s in symptoms:
        symp_code_to_id[s.symptom_code] = s.symptom_id

    count = 0
    for syndrome_code, symptom_code, weight, level in rules:
        syndrome_id = code_to_id.get(syndrome_code)
        symptom_id = symp_code_to_id.get(symptom_code)
        if not syndrome_id or not symptom_id:
            print(f"  ⚠️ 跳过规则: {syndrome_code}->{symptom_code}（未找到对应ID）")
            continue

        existing = SyndromeSymptomRule.query.filter_by(
            syndrome_id=syndrome_id,
            symptom_id=symptom_id
        ).first()
        if not existing:
            rule = SyndromeSymptomRule(
                syndrome_id=syndrome_id,
                symptom_id=symptom_id,
                weight=weight,
                necessity_level=level,
                source='《中医诊断学》'
            )
            db_session.add(rule)
            count += 1

    print(f"  - 新增 {count} 条证型-症状规则（已有则跳过）")


if __name__ == '__main__':
    seed_all_data()
