# Python智能阅卷系统

## 项目概述
一个基于Python的智能阅卷系统，支持试卷图片上传、自动批改、成绩分析和报告生成。

## 功能特性
- **试卷批改**
  - 支持选择题、填空题、简答题自动评分
  - 自定义题目分值权重
  - 错题分析统计
- **Web界面**
  - 响应式设计
  - 试卷图片上传
  - 成绩可视化展示
- **报告生成**
  - 文本格式报告
  - HTML格式报告(含可视化图表)

## 技术栈
- 后端：Python + Flask
- 前端：HTML5 + CSS3 + JavaScript + Chart.js
- OCR处理：OpenCV + Tesseract
- 数据处理：Pandas + NumPy

## 项目结构
```
.
├── app.py                 # Flask主程序
├── grading/               # 核心评分模块
│   ├── __init__.py
│   ├── answer_parser.py   # 答案解析
│   ├── score_calculator.py # 分数计算
│   └── report_generator.py # 报告生成
├── templates/             # 网页模板
│   └── index.html         
├── static/                # 静态资源
│   └── styles.css         
├── utils/                 # 工具模块
│   └── image_processor.py # 图片处理
└── sample_data/           # 示例数据
    ├── standard_answers.json
    ├── student_answers.json
    └── question_weights.json
```

## 快速开始
1. 安装依赖：
```bash
pip install flask opencv-python pytesseract numpy pandas
```

2. 启动服务：
```bash
python app.py
```

3. 访问Web界面：
```
http://localhost:5000
```

## 使用说明
1. 上传试卷图片或手动输入答案
2. 系统自动批改并生成报告
3. 查看成绩分析和错题统计

## 配置说明
- 修改`sample_data/`中的JSON文件配置标准答案和分值
- 调整`grading/`中的模块参数优化评分逻辑
- 编辑`templates/index.html`自定义界面

## 注意事项
- 确保已安装Tesseract OCR并配置正确路径
- 图片处理功能需要OpenCV支持
- 开发模式下Flask会启用调试功能

## 相关资源
- [OCR-tess 项目仓库](https://github.com/zhangxiao114514/OCR-tess/)
