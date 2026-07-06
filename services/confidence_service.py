import numpy as np
import re
from backend.services.diagnosis_service import DiagnosisService


class ConfidenceService:
    def __init__(self):
        self.diagnosis_service = DiagnosisService()

    def evaluate_model_confidence(self, tongue_result):
        """
        评估舌象模型置信度（基于softmax概率熵）
        tongue_result: dict from TongueAnalysisService.analyze()
        Returns: dict with model confidence score (0-1)
        """
        if not tongue_result or 'confidence' not in tongue_result:
            return {'score': 0.0, 'details': {}, 'average_probability': 0.0}

        conf_data = tongue_result['confidence']
        model_scores = {}
        total_normalized = 0.0
        num_models = 0

        entropy_norm = np.log(2)
        for model_name in ['fissure', 'tooth_mark', 'tongue_color', 'coating']:
            if model_name not in conf_data:
                continue
            info = conf_data[model_name]
            prob = info.get('probability', 0.0)
            entropy = info.get('entropy', 0.0)

            prob_score = prob
            entropy_score = 1.0 - min(entropy / entropy_norm, 1.0)
            combined = 0.6 * prob_score + 0.4 * entropy_score

            model_scores[model_name] = {
                'probability': prob,
                'entropy': entropy,
                'normalized_entropy': round(entropy / entropy_norm, 4),
                'score': round(combined, 4)
            }
            total_normalized += combined
            num_models += 1

        for model_name in ['multilabel']:
            if 'multilabel_probs' not in tongue_result:
                continue
            multilabel_probs = tongue_result['multilabel_probs']
            if not multilabel_probs:
                continue
            probs = list(multilabel_probs.values())
            probs = np.clip(probs, 1e-10, 1.0)
            entropy = float(-np.sum(probs * np.log(probs)))
            max_prob = max(probs)
            entropy_norm_ml = np.log(len(probs))
            prob_score = max_prob
            entropy_score = 1.0 - min(entropy / entropy_norm_ml, 1.0)
            combined = 0.6 * prob_score + 0.4 * entropy_score
            model_scores['multilabel'] = {
                'max_probability': round(max_prob, 4),
                'entropy': round(entropy, 4),
                'normalized_entropy': round(entropy / entropy_norm_ml, 4),
                'score': round(combined, 4)
            }
            total_normalized += combined
            num_models += 1

        avg_score = total_normalized / num_models if num_models > 0 else 0.0
        return {
            'score': round(avg_score, 4),
            'details': model_scores,
            'average_probability': round(
                np.mean([v.get('probability', v.get('max_probability', 0))
                        for v in model_scores.values()]), 4
            ) if model_scores else 0.0
        }

    def evaluate_data_completeness(self, patient_data):
        """
        评估数据完整性
        patient_data: dict with fields like symptoms, tongue, pulse, age,
                      face_diagnosis, lab_results, etc.
        Returns: dict with completeness score (0-1)
        """
        fields = [
            ('symptoms', '症状描述', 0.25),
            ('tongue', '舌象信息', 0.20),
            ('pulse_type', '脉象信息', 0.15),
            ('face_diagnosis', '面诊信息', 0.15),
            ('age', '年龄', 0.05),
            ('lab_results', '化验指标', 0.10),
        ]

        details = {}
        total_score = 0.0

        total_weight = sum(w for _, _, w in fields)

        for key, label, weight in fields:
            value = patient_data.get(key)
            if value is None or value == '' or value == {} or value == []:
                details[label] = {'present': False, 'weight': weight, 'score': 0.0}
                continue

            if isinstance(value, (dict, list)):
                if len(value) > 0:
                    details[label] = {'present': True, 'weight': weight, 'score': weight}
                    total_score += weight
                else:
                    details[label] = {'present': False, 'weight': weight, 'score': 0.0}
            elif isinstance(value, str) and len(value.strip()) > 0:
                details[label] = {'present': True, 'weight': weight, 'score': weight}
                total_score += weight
            else:
                details[label] = {'present': False, 'weight': weight, 'score': 0.0}

        normalized = total_score / total_weight if total_weight > 0 else 0.0

        return {
            'score': round(normalized, 4),
            'details': details,
            'missing_fields': [k for k, v in details.items() if not v['present']]
        }

    def evaluate_cross_modal_consistency(self, tongue_result, symptoms, llm_diagnosis):
        """
        跨模态一致性评估：舌象 vs 症状 vs LLM诊断
        Returns: consistency score (0-1)
        """
        if not tongue_result or not llm_diagnosis:
            return {'score': 0.5, 'reason': '缺乏足够数据进行跨模态一致性评估'}

        tongue_text = f"{tongue_result.get('tongue_color', '')} {tongue_result.get('coating', '')}"
        tongue_text += f" {tongue_result.get('fissure', '')} {tongue_result.get('tooth_mark', '')}"
        advanced = tongue_result.get('advanced', [])
        if advanced:
            tongue_text += ' ' + ' '.join(advanced)

        diagnosis_text = llm_diagnosis.get('result', '') if isinstance(llm_diagnosis, dict) else str(llm_diagnosis)

        tongue_signs = {
            '红舌': ['热', '火', '阴虚', '红'],
            '淡红舌': ['正常', '平和', '气血调和'],
            '淡白舌': ['寒', '虚', '气血不足', '阳虚', '血虚'],
            '薄黄苔': ['热', '表热', '风热'],
            '薄白苔': ['正常', '寒', '表寒', '风寒'],
            '黄厚苔': ['湿热', '实热', '痰热'],
            '裂纹': ['阴虚', '热盛', '津亏'],
            '齿痕': ['脾虚', '气虚', '湿'],
            '紫暗': ['血瘀', '瘀血'],
            '瘀斑': ['血瘀', '瘀血'],
            '胖大': ['脾虚', '湿', '气虚', '阳虚'],
            '黄腻': ['湿热', '痰热'],
            '舌尖红': ['心火', '上焦热'],
            '白腻': ['寒湿', '湿浊'],
            '少苔': ['阴虚', '津亏'],
            '无苔': ['阴虚', '胃气阴两虚'],
            '红点': ['热', '血热'],
        }

        consistency_signals = []
        for sign, keywords in tongue_signs.items():
            if sign in tongue_text:
                match = any(kw in diagnosis_text for kw in keywords)
                consistency_signals.append(match)

        if not consistency_signals:
            return {'score': 0.6, 'reason': '舌象特征不显著，无法有效评估跨模态一致性'}

        consistency_ratio = sum(consistency_signals) / len(consistency_signals)
        score = 0.5 + 0.5 * consistency_ratio

        return {
            'score': round(score, 4),
            'tongue_signs_found': len(consistency_signals),
            'consistent_signs': sum(consistency_signals),
            'inconsistent_signs': len(consistency_signals) - sum(consistency_signals),
            'reason': f'舌象与辨证结果一致性：{sum(consistency_signals)}/{len(consistency_signals)}个舌象指征与诊断相符'
        }

    def evaluate_llm_self_assessment(self, diagnosis_prompt, llm_result):
        """
        LLM自评：让DeepSeek评估自身辨证的可信度
        Returns: self-assessment score (0-1)
        """
        if not llm_result or not llm_result.get('success'):
            return {'score': 0.5, 'reason': 'LLM诊断失败，无法自评'}

        diagnosis_text = llm_result.get('result', '')
        if not diagnosis_text:
            return {'score': 0.5, 'reason': 'LLM输出为空'}

        assessment_prompt = f"""你是一位中医专家，请对以下AI辨证结果进行可信度评估。

辨证过程使用的信息：
{diagnosis_prompt}

AI辨证结果：
{diagnosis_text}

请从以下四个方面评分（每项0-10分）：
1. 信息充分度：提供给AI的信息是否足以做出辨证？
2. 逻辑一致性：辨证依据是否合理、各症状与结论之间是否有明确的中医逻辑关系？
3. 结论明确度：辨证结论是否清晰、具体，是否有明确的证型判断？
4. 治疗方案合理性：给出的调理建议是否与证型相符？

请按以下JSON格式输出，只输出JSON，不要其他文字：
{{
    "information_score": <0-10>,
    "logic_score": <0-10>,
    "conclusion_score": <0-10>,
    "treatment_score": <0-10>,
    "overall_assessment": "<总体评价>",
    "confidence_level": "<高/中/低>"
}}"""

        try:
            assessment_result = self.diagnosis_service.diagnose(assessment_prompt)
            if not assessment_result.get('success'):
                return {'score': 0.5, 'reason': 'LLM自评失败'}

            content = assessment_result['result']
            content = re.sub(r'```json\n?', '', content)
            content = re.sub(r'```\n?', '', content)

            import json
            assessment = json.loads(content)

            scores = [
                assessment.get('information_score', 5),
                assessment.get('logic_score', 5),
                assessment.get('conclusion_score', 5),
                assessment.get('treatment_score', 5)
            ]
            avg_score = sum(scores) / len(scores) / 10.0

            return {
                'score': round(avg_score, 4),
                'details': {
                    'information_score': assessment.get('information_score'),
                    'logic_score': assessment.get('logic_score'),
                    'conclusion_score': assessment.get('conclusion_score'),
                    'treatment_score': assessment.get('treatment_score'),
                },
                'overall_assessment': assessment.get('overall_assessment', ''),
                'confidence_level': assessment.get('confidence_level', '中')
            }
        except Exception as e:
            return {'score': 0.5, 'reason': f'LLM自评解析失败: {str(e)}'}

    def comprehensive_evaluation(self, tongue_result, patient_data, llm_result):
        """
        综合置信度评估（四维加权）
        Weights: 模型置信度30%, 数据完整性25%, 跨模态一致性20%, LLM自评25%
        """
        model_conf = self.evaluate_model_confidence(tongue_result)
        data_comp = self.evaluate_data_completeness(patient_data)

        diagnosis_prompt = ""
        if 'symptoms' in patient_data:
            diagnosis_prompt += f"患者症状：{patient_data['symptoms']}\n"
        if tongue_result:
            tongue_text = f"{tongue_result.get('tongue_color', '')}，{tongue_result.get('coating', '')}"
            if tongue_result.get('fissure'):
                tongue_text += f"，{tongue_result['fissure']}"
            if tongue_result.get('tooth_mark'):
                tongue_text += f"，{tongue_result['tooth_mark']}"
            if tongue_result.get('advanced') and len(tongue_result['advanced']) > 0:
                tongue_text += f"（更多特征：{'、'.join(tongue_result['advanced'][:6])}）"
            diagnosis_prompt += f"舌象分析：{tongue_text}\n"
        if patient_data.get('age'):
            diagnosis_prompt += f"年龄：{patient_data['age']}岁\n"
        if patient_data.get('pulse_type'):
            pulse_text = patient_data['pulse_type']
            if patient_data.get('pulse_description'):
                pulse_text += f"（{patient_data['pulse_description']}）"
            diagnosis_prompt += f"脉象：{pulse_text}\n"
        if patient_data.get('lab_results'):
            diagnosis_prompt += f"体检指标：{patient_data['lab_results']}\n"
        if patient_data.get('face_diagnosis'):
            face = patient_data['face_diagnosis']
            diagnosis_prompt += "面诊望诊信息：\n"
            if face.get('spirit_eyes'):
                diagnosis_prompt += f"- 眼神：{face['spirit_eyes']}\n"
            if face.get('spirit_complexion'):
                diagnosis_prompt += f"- 面色光泽：{face['spirit_complexion']}\n"
            if face.get('face_color'):
                diagnosis_prompt += f"- 主色调：{face['face_color']}\n"
            if face.get('face_color_detail'):
                diagnosis_prompt += f"- 面色详情：{face['face_color_detail']}\n"
            if face.get('face_shape'):
                diagnosis_prompt += f"- 脸型：{face['face_shape']}\n"
            if face.get('eyelid_status'):
                diagnosis_prompt += f"- 眼睑：{face['eyelid_status']}\n"
            if face.get('lip_color'):
                diagnosis_prompt += f"- 口唇颜色：{face['lip_color']}\n"
            if face.get('skin_texture'):
                diagnosis_prompt += f"- 皮肤质地：{face['skin_texture']}\n"

        modal_conf = self.evaluate_cross_modal_consistency(
            tongue_result,
            patient_data.get('symptoms', ''),
            llm_result
        )
        llm_assessment = self.evaluate_llm_self_assessment(diagnosis_prompt, llm_result)

        weights = {
            'model_confidence': 0.30,
            'data_completeness': 0.25,
            'cross_modal_consistency': 0.20,
            'llm_self_assessment': 0.25
        }

        overall = (
            weights['model_confidence'] * model_conf['score'] +
            weights['data_completeness'] * data_comp['score'] +
            weights['cross_modal_consistency'] * modal_conf['score'] +
            weights['llm_self_assessment'] * llm_assessment['score']
        )

        if overall >= 0.8:
            level = '高'
        elif overall >= 0.6:
            level = '中'
        else:
            level = '低'

        return {
            'overall_score': round(overall, 4),
            'confidence_level': level,
            'weights': weights,
            'dimensions': {
                'model_confidence': {
                    'score': model_conf['score'],
                    'details': model_conf['details'],
                    'description': '舌象模型softmax概率熵评估'
                },
                'data_completeness': {
                    'score': data_comp['score'],
                    'details': data_comp['details'],
                    'missing_fields': data_comp['missing_fields'],
                    'description': '患者信息完整性评估'
                },
                'cross_modal_consistency': {
                    'score': modal_conf['score'],
                    'reason': modal_conf.get('reason', ''),
                    'description': '舌象-症状-诊断跨模态一致性'
                },
                'llm_self_assessment': {
                    'score': llm_assessment['score'],
                    'details': llm_assessment.get('details', {}),
                    'overall_assessment': llm_assessment.get('overall_assessment', ''),
                    'confidence_level': llm_assessment.get('confidence_level', '中'),
                    'description': 'DeepSeek辨证自评'
                }
            }
        }
