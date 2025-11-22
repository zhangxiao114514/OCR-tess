from typing import Dict, List
from datetime import datetime
from flask import render_template

class ReportGenerator:
    """评分报告生成器"""
    
    def __init__(self, template: str = 'text'):
        """
        初始化生成器
        :param template: 报告模板类型(text/html)
        """
        self.template = template
        self.templates = {
            'text': self._generate_text_report,
            'html': self._generate_html_report
        }
    
    def generate_report(self, student_info: Dict, score_data: Dict) -> str:
        """
        生成评分报告
        :param student_info: 学生信息 {
            "name": 姓名,
            "id": 学号,
            "class": 班级
        }
        :param score_data: 分数数据(来自ScoreCalculator)
        :return: 生成的报告内容
        """
        generator = self.templates.get(self.template, self._generate_text_report)
        # Normalize score_data to plain structures for templates/JSON
        normalized = {
            'total_score': float(score_data.get('total_score', 0.0)),
            'type_scores': dict(score_data.get('type_scores', {})),
            'wrong_questions': {k: list(v) for k, v in score_data.get('wrong_questions', {}).items()}
        }
        return generator(student_info, normalized)
    
    def _generate_text_report(self, student_info: Dict, score_data: Dict) -> str:
        """生成文本格式报告"""
        report = []
        report.append(f"学生姓名: {student_info['name']}")
        report.append(f"学号: {student_info['id']}")
        report.append(f"班级: {student_info['class']}")
        report.append(f"考试日期: {datetime.now().strftime('%Y-%m-%d')}")
        report.append("\n=== 成绩统计 ===")
        report.append(f"总分: {score_data['total_score']:.1f}")
        
        for q_type, score in score_data['type_scores'].items():
            report.append(f"{q_type}得分: {score:.1f}")
        
        if score_data['wrong_questions']:
            report.append("\n=== 错题分析 ===")
            for q_type, wrongs in score_data['wrong_questions'].items():
                report.append(f"{q_type}错题: {len(wrongs)}道")
                for wrong in wrongs:
                    report.append(f" - 题号{wrong['question_id']}: {wrong['error_type']} (分值: {wrong['weight']})")
        
        return "\n".join(report)
    
    def _generate_html_report(self, student_info: Dict, score_data: Dict) -> str:
        """生成HTML格式报告"""
        return render_template(
            'report.html',
            student_info=student_info,
            score_data=score_data,
            report_date=datetime.now().strftime('%Y-%m-%d')
        )
