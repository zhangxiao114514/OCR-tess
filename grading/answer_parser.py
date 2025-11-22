from typing import Dict, List, Union
import re
import difflib
from string import punctuation

class AnswerParser:
    """试卷答案解析器"""
    
    def __init__(self, standard_answers: Dict[str, str], similarity_threshold: float = 0.7):
        """
        初始化解析器
        :param standard_answers: 标准答案字典 {题号: 答案}
        :param similarity_threshold: 简答题相似度阈值（保留以兼容未来扩展）
        """
        self.standard_answers = standard_answers
        self.similarity_threshold = similarity_threshold
        self.patterns = {
            'choice': re.compile(r'^[A-D]$'),  # 选择题模式
            'fill': re.compile(r'.+'),         # 填空题模式
            'short': re.compile(r'.+')         # 简答题模式
        }
    
    def parse_answer(self, question_type: str, question_id: str, student_answer: str) -> Dict[str, Union[bool, str]]:
        """
        解析学生答案
        :param question_type: 题型(choice/fill/short)
        :param question_id: 题目编号
        :param student_answer: 学生答案
        :return: 解析结果 {correct: 是否正确, error_type: 错误类型}
        """
        if question_id not in self.standard_answers:
            raise ValueError(f"无效题目ID: {question_id}")
            
        standard = self.standard_answers[question_id]
        result = {'correct': False, 'error_type': None}
        
        if question_type == 'choice':
            if self.patterns['choice'].match(student_answer):
                result['correct'] = student_answer.upper() == standard.upper()
                if not result['correct']:
                    result['error_type'] = 'wrong_choice'
            else:
                result['error_type'] = 'invalid_format'
                
        elif question_type in ['fill', 'short']:
            if self.patterns[question_type].match(student_answer):
                # 预处理文本
                preprocessed_std = self._preprocess_text(standard)
                preprocessed_stu = self._preprocess_text(student_answer)
                
                if question_type == 'fill':
                    # 填空题仍使用精确匹配
                    result['correct'] = preprocessed_stu == preprocessed_std
                else:
                    # 简答题使用相似度匹配
                    similarity = difflib.SequenceMatcher(
                        None, preprocessed_std, preprocessed_stu).ratio()
                    result['correct'] = similarity >= self.similarity_threshold
                    result['similarity'] = similarity  # 添加相似度信息
                
                if not result['correct']:
                    result['error_type'] = f'wrong_{question_type}'
            else:
                result['error_type'] = 'invalid_format'
                
        return result

    def _preprocess_text(self, text: str) -> str:
        """文本预处理: 小写化、去除标点、去除多余空格"""
        text = text.lower().strip()
        # 去除标点符号
        text = ''.join(c for c in text if c not in punctuation)
        # 去除连续空格
        return ' '.join(text.split())
