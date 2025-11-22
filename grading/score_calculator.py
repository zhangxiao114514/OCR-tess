from typing import Dict, List, Tuple
from collections import defaultdict

class ScoreCalculator:
    """试卷分数计算器"""
    
    def __init__(self, question_weights: Dict[str, Dict[str, float]]):
        """
        初始化计算器
        :param question_weights: 题目权重配置 {
            "question_type": {
                "question_id": 分值,
                ...
            }
        }
        """
        self.question_weights = question_weights
        self.type_weights = {
            'choice': 2.0,  # 选择题默认分值
            'fill': 3.0,    # 填空题默认分值
            'short': 5.0    # 简答题默认分值
        }
    
    def calculate_scores(self, results: List[Dict]) -> Dict:
        """
        计算考试分数
        :param results: 解析结果列表 [{
            "question_id": 题目ID,
            "question_type": 题型,
            "correct": 是否正确,
            "error_type": 错误类型
        }]
        :return: 分数统计 {
            "total_score": 总分,
            "type_scores": 各题型得分,
            "wrong_questions": 错题统计
        }
        """
        scores = {
            'total_score': 0.0,
            'type_scores': defaultdict(float),
            'wrong_questions': defaultdict(list)
        }
        
        for result in results:
            q_id = result['question_id']
            q_type = result['question_type']
            
            # 获取题目分值
            weight = self.question_weights.get(q_type, {}).get(q_id, self.type_weights[q_type])
            
            if result['correct']:
                scores['total_score'] += weight
                scores['type_scores'][q_type] += weight
            else:
                scores['wrong_questions'][q_type].append({
                    'question_id': q_id,
                    'error_type': result['error_type'],
                    'weight': weight
                })
        
        return scores
