#!/usr/bin/env python3
"""
智能阅卷系统主程序
"""

import os
import sys
import json
from typing import Optional
from pathlib import Path
from grading.answer_parser import AnswerParser
from grading.score_calculator import ScoreCalculator
from grading.report_generator import ReportGenerator

def main():
    print("欢迎使用智能阅卷系统")
    print("功能菜单:")
    print("1. 批改试卷")
    print("2. 查看历史记录")
    print("3. 退出系统")
    
    choice = input("请选择功能: ")
    if choice == "1":
        grade_papers()
    elif choice == "2":
        view_history()
    elif choice == "3":
        sys.exit(0)
    else:
        print("无效选择")

def grade_papers():
    """处理试卷批改流程"""
    try:
        # 加载示例数据
        data_dir = Path(__file__).parent / "sample_data"
        with open(data_dir / "standard_answers.json", encoding='utf-8') as f:
            standard_answers = json.load(f)
        with open(data_dir / "student_answers.json", encoding='utf-8') as f:
            student_answers = json.load(f)
        with open(data_dir / "question_weights.json", encoding='utf-8') as f:
            question_weights = json.load(f)
        
        # 初始化组件
        parser = AnswerParser(standard_answers)
        calculator = ScoreCalculator(question_weights)
        reporter = ReportGenerator('text')
        
        # 处理每份答卷
        for student_id, answers in student_answers.items():
            results = []
            for q_id, answer in answers.items():
                # 从题号中提取题型(如"choice_1"中的"choice")
                q_type = q_id.split('_')[0] if '_' in q_id else 'unknown'
                if q_type not in ['choice', 'fill', 'short']:
                    print(f"警告: 未知题型 '{q_type}', 题号: {q_id}")
                    continue
                result = parser.parse_answer(q_type, q_id, answer)
                result.update({"question_id": q_id, "question_type": q_type})
                results.append(result)
            
            # 计算分数并生成报告
            scores = calculator.calculate_scores(results)
            report = reporter.generate_report(
                {"name": f"学生{student_id}", "id": student_id, "class": "测试班级"},
                scores
            )
            print("\n" + "="*40)
            print(report)
            print("="*40 + "\n")
            
    except Exception as e:
        print(f"批改过程中发生错误: {str(e)}")
        print("请确保sample_data目录和示例文件已正确配置")

def view_history():
    """查看历史批改记录"""
    print("历史记录功能开发中...")

if __name__ == "__main__":
    main()
