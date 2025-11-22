from flask import Flask, render_template, request, jsonify, send_from_directory
import os
from werkzeug.utils import secure_filename
from pathlib import Path
from grading.answer_parser import AnswerParser
from grading.score_calculator import ScoreCalculator
from grading.report_generator import ReportGenerator
import json

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg'}

# 确保上传目录存在
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # TODO: 调用图片处理模块
        # processed_data = process_image(filepath)
        
        return jsonify({
            'message': 'File uploaded successfully',
            'filename': filename
        })
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/grade', methods=['POST'])
def grade_paper():
    data = request.json
    try:
        # 加载标准答案和权重
        with open('sample_data/standard_answers.json', encoding='utf-8') as f:
            standard_answers = json.load(f)
        with open('sample_data/question_weights.json', encoding='utf-8') as f:
            question_weights = json.load(f)
        
        # 初始化评分组件
        parser = AnswerParser(standard_answers)
        calculator = ScoreCalculator(question_weights)
        reporter = ReportGenerator('html')
        
        # 处理答卷
        results = []
        for q_id, answer in data['answers'].items():
            q_type = q_id.split('_')[0] if '_' in q_id else 'unknown'
            if q_type not in ['choice', 'fill', 'short']:
                continue
            result = parser.parse_answer(q_type, q_id, answer)
            result.update({"question_id": q_id, "question_type": q_type})
            results.append(result)
        
        # 计算分数并生成报告
        scores = calculator.calculate_scores(results)
        report = reporter.generate_report(data['student_info'], scores)
        
        return jsonify({
            'status': 'success',
            'report': report,
            'scores': scores
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
