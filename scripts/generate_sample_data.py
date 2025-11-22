"""生成 sample_data 下的示例 JSON 文件。

用法:
  python scripts/generate_sample_data.py
"""
from utils.data_loader import generate_default_sample_data


def main():
    print("正在生成默认 sample_data/... 文件（如已存在将会覆盖）...")
    standard, weights, students = generate_default_sample_data('sample_data')
    print("生成完成: sample_data/standard_answers.json, question_weights.json, student_answers.json")


if __name__ == '__main__':
    main()
