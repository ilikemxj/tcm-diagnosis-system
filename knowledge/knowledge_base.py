import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import db_session
from models.diagnosis import SyndromeType, Symptom, SyndromeSymptomRule
from sqlalchemy import text


class KnowledgeBase:
    def __init__(self):
        self._cache = {}

    def get_all_syndromes(self):
        cache_key = 'all_syndromes'
        if cache_key not in self._cache:
            syndromes = SyndromeType.query.all()
            self._cache[cache_key] = [{
                'syndrome_code': s.syndrome_code,
                'syndrome_name': s.syndrome_name,
                'syndrome_category': s.syndrome_category,
                'description': s.description,
                'tongue_manifestation': s.tongue_manifestation,
                'pulse_manifestation': s.pulse_manifestation,
                'treatment_principle': s.treatment_principle,
                'reference_source': s.reference_source
            } for s in syndromes]
        return self._cache[cache_key]

    def get_syndrome_by_code(self, code):
        syndrome = SyndromeType.query.filter_by(syndrome_code=code).first()
        if syndrome:
            return {
                'id': syndrome.id,
                'syndrome_code': syndrome.syndrome_code,
                'syndrome_name': syndrome.syndrome_name,
                'syndrome_category': syndrome.syndrome_category,
                'description': syndrome.description,
                'tongue_manifestation': syndrome.tongue_manifestation,
                'pulse_manifestation': syndrome.pulse_manifestation,
                'treatment_principle': syndrome.treatment_principle,
                'reference_source': syndrome.reference_source
            }
        return None

    def get_syndrome_by_name(self, name):
        syndrome = SyndromeType.query.filter_by(syndrome_name=name).first()
        if syndrome:
            return {
                'id': syndrome.id,
                'syndrome_code': syndrome.syndrome_code,
                'syndrome_name': syndrome.syndrome_name,
                'syndrome_category': syndrome.syndrome_category,
                'description': syndrome.description,
                'tongue_manifestation': syndrome.tongue_manifestation,
                'pulse_manifestation': syndrome.pulse_manifestation,
                'treatment_principle': syndrome.treatment_principle,
                'reference_source': syndrome.reference_source
            }
        return None

    def get_syndromes_by_category(self, category):
        syndromes = SyndromeType.query.filter_by(syndrome_category=category).all()
        return [{
            'id': s.id,
            'syndrome_code': s.syndrome_code,
            'syndrome_name': s.syndrome_name,
            'description': s.description,
            'tongue_manifestation': s.tongue_manifestation,
            'pulse_manifestation': s.pulse_manifestation,
            'treatment_principle': s.treatment_principle
        } for s in syndromes]

    def get_symptoms_by_category(self, category=None):
        query = Symptom.query
        if category:
            query = query.filter_by(symptom_category=category)
        symptoms = query.all()
        return [{
            'id': s.id,
            'symptom_code': s.symptom_code,
            'symptom_name': s.symptom_name,
            'symptom_category': s.symptom_category
        } for s in symptoms]

    def get_all_symptoms(self):
        return self.get_symptoms_by_category()

    def get_rules_for_syndrome(self, syndrome_code):
        syndrome = SyndromeType.query.filter_by(syndrome_code=syndrome_code).first()
        if not syndrome:
            return []
        rules = SyndromeSymptomRule.query.filter_by(syndrome_id=syndrome.syndrome_id).all()
        result = []
        for r in rules:
            result.append({
                'id': r.rule_id,
                'syndrome_code': r.syndrome.syndrome_code,
                'symptom_code': r.symptom.symptom_code,
                'symptom_name': r.symptom.symptom_name,
                'weight': r.weight,
                'necessity': r.necessity_level
            })
        return result

    def get_all_rules(self):
        cache_key = 'all_rules'
        if cache_key not in self._cache:
            rules = SyndromeSymptomRule.query.all()
            self._cache[cache_key] = [{
                'id': r.rule_id,
                'syndrome_code': r.syndrome.syndrome_code,
                'symptom_code': r.symptom.symptom_code,
                'symptom_name': r.symptom.symptom_name,
                'weight': r.weight,
                'necessity': r.necessity_level
            } for r in rules]
        return self._cache[cache_key]

    def rule_based_diagnosis(self, present_symptoms, tongue_desc=None, pulse_desc=None):
        """
        基于加权投票算法的规则辨证
        present_symptoms: list of symptom codes or symptom names that are present
        tongue_desc: str, tongue description from tongue analysis
        pulse_desc: str, pulse description
        
        Returns: list of dicts sorted by score descending
        """
        all_syndromes = self.get_all_syndromes()
        all_rules = self.get_all_rules()

        symptom_code_set = set()
        for s in present_symptoms:
            symptom = Symptom.query.filter(
                (Symptom.symptom_code == s) | (Symptom.symptom_name == s)
            ).first()
            if symptom:
                symptom_code_set.add(symptom.symptom_code)

        if tongue_desc:
            tongue_keywords = {
                '舌红少苔': 'TX01', '舌淡苔白': 'TX02', '舌红苔黄': 'TX03',
                '舌紫暗': 'TX04', '瘀斑': 'TX04', '舌淡胖': 'TX05',
                '齿痕': 'TX05', '黄腻': 'TX06', '舌尖红': 'TX07',
                '苔白腻': 'TX08', '白滑': 'TX08'
            }
            for keyword, code in tongue_keywords.items():
                if keyword in tongue_desc:
                    symptom_code_set.add(code)

        if pulse_desc:
            pulse_keywords = {
                '浮紧': 'MX01', '浮数': 'MX02', '沉迟': 'MX03',
                '细数': 'MX04', '脉弦': 'MX05', '脉涩': 'MX06',
                '滑数': 'MX07', '虚弱': 'MX08', '濡缓': 'MX09'
            }
            for keyword, code in pulse_keywords.items():
                if keyword in pulse_desc:
                    symptom_code_set.add(code)

        rules_by_syndrome = {}
        for rule in all_rules:
            rules_by_syndrome.setdefault(rule['syndrome_code'], []).append(rule)

        scores = []
        for syndrome in all_syndromes:
            code = syndrome['syndrome_code']
            rules = rules_by_syndrome.get(code, [])

            if not rules:
                continue

            total_weight = 0.0
            matched_weight = 0.0
            necessity_required = 0
            necessity_matched = 0

            for rule in rules:
                total_weight += rule['weight']
                if rule['symptom_code'] in symptom_code_set:
                    matched_weight += rule['weight']
                    if rule['necessity'] in ('必要', '重要'):
                        necessity_required += 1
                        necessity_matched += 1
                else:
                    if rule['necessity'] == '必要':
                        necessity_required += 1

            if total_weight == 0:
                continue

            match_ratio = matched_weight / total_weight

            necessity_ratio = 1.0
            if necessity_required > 0:
                necessity_ratio = necessity_matched / necessity_required

            final_score = match_ratio * 0.6 + necessity_ratio * 0.4

            if final_score > 0.05:
                scores.append({
                    'syndrome_code': code,
                    'syndrome_name': syndrome['syndrome_name'],
                    'syndrome_category': syndrome['syndrome_category'],
                    'description': syndrome.get('description', ''),
                    'treatment_principle': syndrome.get('treatment_principle', ''),
                    'tongue_manifestation': syndrome.get('tongue_manifestation', ''),
                    'pulse_manifestation': syndrome.get('pulse_manifestation', ''),
                    'score': round(final_score, 4),
                    'match_ratio': round(match_ratio, 4),
                    'necessity_ratio': round(necessity_ratio, 4),
                    'matched_symptoms': [r['symptom_name'] for r in rules
                                          if r['symptom_code'] in symptom_code_set]
                })

        scores.sort(key=lambda x: x['score'], reverse=True)
        return scores

    def clear_cache(self):
        self._cache = {}
