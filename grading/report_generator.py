from typing import Dict, List
from datetime import datetime
import json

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
        return generator(student_info, score_data)
    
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
        # 学生信息部分
        report = f"""
        <div class="student-info">
            <h3>{student_info['name']}</h3>
            <p>学号: {student_info['id']} | 班级: {student_info['class']}</p>
            <p>批改日期: {datetime.now().strftime('%Y-%m-%d')}</p>
        </div>
        
        <div class="score-summary">
            <h4>成绩统计</h4>
            <p class="total-score">总分: <strong>{score_data['total_score']:.1f}</strong></p>
            <div class="type-scores">
        """
        
        # 各题型得分
        for q_type, score in score_data['type_scores'].items():
            report += f"<p>{q_type}得分: {score:.1f}</p>"
        
        report += """
            </div>
        </div>
        
        <div class="wrong-questions">
            <h4>错题分析</h4>
        """
        
        # 错题分析
        for q_type, wrongs in score_data['wrong_questions'].items():
            report += f"<h5>{q_type}错题: {len(wrongs)}道</h5>"
            for wrong in wrongs:
                report += f"""
                <div class="wrong-question">
                    <p>题号{wrong['question_id']}: {wrong['error_type']} (分值: {wrong['weight']})</p>
                </div>
                """
        
        report += """
        </div>
        
        <div class="chart-container">
            <canvas id="scoreChart"></canvas>
        </div>
        
        <script>
            // 图表数据
            const chartData = {
                labels: """ + json.dumps(list(score_data['type_scores'].keys())) + """,
                datasets: [{
                    label: '各题型得分',
                    data: """ + json.dumps(list(score_data['type_scores'].values())) + """,
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.2)',
                        'rgba(54, 162, 235, 0.2)',
                        'rgba(255, 206, 86, 0.2)'
                    ],
                    borderColor: [
                        'rgba(255, 99, 132, 1)',
                        'rgba(54, 162, 235, 1)',
                        'rgba(255, 206, 86, 1)'
                    ],
                    borderWidth: 1
                }]
            };
            
            // 初始化图表
            const ctx = document.getElementById('scoreChart').getContext('2d');
            new Chart(ctx, {
                type: 'bar',
                data: chartData,
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        </script>
        """
        
        return report
