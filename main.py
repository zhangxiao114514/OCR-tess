#!/usr/bin/env python3
"""
智能阅卷系统主程序
"""

import os
import sys
import json
from typing import Optional
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash
from grading.answer_parser import AnswerParser
from grading.score_calculator import ScoreCalculator
from grading.report_generator import ReportGenerator
from utils.data_loader import load_sample_data

app = Flask(__name__, template_folder='templates')
app.secret_key = 'dev'  # 设置secret_key用于flash消息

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
        # 加载示例数据（自动识别 sample_data，缺失时生成默认示例）
        standard_answers, question_answers, student_answers = load_sample_data(str(Path(__file__).parent / 'sample_data'), generate_if_missing=True)
        question_weights = question_answers
        
        # 初始化组件
        parser = AnswerParser(standard_answers, similarity_threshold=0.7)  # 设置相似度阈值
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

@app.route('/')
def upload_page():
    return render_template('upload.html')

@app.route('/grade', methods=['POST'])
def grade_papers_web():
    """处理网页端提交的批改请求"""
    try:
        # 检查文件是否上传
        if 'student_answers' not in request.files or 'standard_answers' not in request.files or 'question_weights' not in request.files:
            flash('请上传所有必需的文件')
            return redirect(url_for('upload_page'))
            
        # 获取上传的文件
        student_file = request.files['student_answers']
        standard_file = request.files['standard_answers']
        weights_file = request.files['question_weights']
        
        # 检查文件是否为空
        if student_file.filename == '' or standard_file.filename == '' or weights_file.filename == '':
            flash('请选择有效的文件')
            return redirect(url_for('upload_page'))
        
        # 读取文件内容
        student_answers = json.load(student_file)
        standard_answers = json.load(standard_file)
        question_weights = json.load(weights_file)
        
        # 初始化组件
        parser = AnswerParser(standard_answers, similarity_threshold=0.7)
        calculator = ScoreCalculator(question_weights)
        reporter = ReportGenerator('html')  # 网页端使用HTML报告
        
        # 处理每份答卷
        results = {}
        for student_id, answers in student_answers.items():
            answer_results = []
            for q_id, answer in answers.items():
                q_type = q_id.split('_')[0] if '_' in q_id else 'unknown'
                if q_type not in ['choice', 'fill', 'short']:
                    continue
                result = parser.parse_answer(q_type, q_id, answer)
                result.update({"question_id": q_id, "question_type": q_type})
                answer_results.append(result)
            
            # 计算分数
            scores = calculator.calculate_scores(answer_results)
            results[student_id] = scores
        
        # 存储结果
        app.temp_results = results
        
        # 重定向到第一个学生的报告
        first_id = next(iter(student_answers.keys()))
        return redirect(url_for('view_report', student_id=first_id))
        
    except json.JSONDecodeError:
        flash('文件格式错误，请上传有效的JSON文件')
        return redirect(url_for('upload_page'))
    except Exception as e:
        flash(f'批改过程中发生错误: {str(e)}')
        return redirect(url_for('upload_page'))

@app.route('/report/<student_id>')
def view_report(student_id):
    """显示学生报告"""
    if not hasattr(app, 'temp_results') or student_id not in app.temp_results:
        flash("找不到批改结果")
        return redirect(url_for('upload_page'))
    
    # 生成报告
    reporter = ReportGenerator('html')
    report = reporter.generate_report(
        {"name": f"学生{student_id}", "id": student_id, "class": "网页班级"},
        app.temp_results[student_id]
    )
    return report

if __name__ == "__main__":
    app.run(debug=True)
