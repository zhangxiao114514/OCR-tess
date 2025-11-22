import json
from pathlib import Path
from typing import Tuple, Dict
from jsonschema import validate, ValidationError

# JSON Schemas for basic validation
_STANDARD_SCHEMA = {
    "type": "object",
    "patternProperties": {
        "^.+$": {"type": "string"}
    },
    "additionalProperties": True
}

_WEIGHTS_SCHEMA = {
    "type": "object",
    "patternProperties": {
        "^.+$": {
            "type": "object",
            "patternProperties": {"^.+$": {"type": "number"}}
        }
    },
    "additionalProperties": True
}

_STUDENTS_SCHEMA = {
    "type": "object",
    "patternProperties": {
        "^.+$": {
            "type": "object",
            "patternProperties": {"^.+$": {"type": "string"}}
        }
    },
    "additionalProperties": True
}


def _read_json(path: Path) -> Dict:
    with path.open('r', encoding='utf-8') as f:
        return json.load(f)


def _write_json(path: Path, data: Dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def generate_default_sample_data(dir_path: str = 'sample_data') -> Tuple[Dict, Dict, Dict]:
    """Create default sample JSON files and return their content.

    Files created:
      - standard_answers.json
      - question_weights.json
      - student_answers.json

    Returns (standard_answers, question_weights, student_answers)
    """
    base = Path(dir_path)
    standard_answers = {
        "choice_1": "A",
        "choice_2": "B",
        "fill_1": "42",
        "short_1": "示例答案"
    }
    question_weights = {
        "choice": {"choice_1": 2.0, "choice_2": 2.0},
        "fill": {"fill_1": 3.0},
        "short": {"short_1": 5.0}
    }
    student_answers = {
        "001": {"choice_1": "A", "choice_2": "C", "fill_1": "42", "short_1": "示例答案"},
        "002": {"choice_1": "B", "choice_2": "B", "fill_1": "41", "short_1": "不同答案"}
    }

    _write_json(base / 'standard_answers.json', standard_answers)
    _write_json(base / 'question_weights.json', question_weights)
    _write_json(base / 'student_answers.json', student_answers)

    return standard_answers, question_weights, student_answers


def load_sample_data(dir_path: str = 'sample_data', generate_if_missing: bool = True) -> Tuple[Dict, Dict, Dict]:
    """Load standard answers, question weights and student answers from a directory.

    The loader will try to find the three files by name. If any are missing and
    `generate_if_missing` is True, a default set will be generated and written.
    """
    base = Path(dir_path)
    standard_path = base / 'standard_answers.json'
    weights_path = base / 'question_weights.json'
    student_path = base / 'student_answers.json'

    missing = [p for p in (standard_path, weights_path, student_path) if not p.exists()]
    if missing and generate_if_missing:
        return generate_default_sample_data(dir_path)
    if missing and not generate_if_missing:
        missing_names = ', '.join([str(p.name) for p in missing])
        raise FileNotFoundError(f"Missing sample data files: {missing_names}")

    standard = _read_json(standard_path)
    weights = _read_json(weights_path)
    students = _read_json(student_path)

    # 验证 JSON 结构
    try:
        validate(instance=standard, schema=_STANDARD_SCHEMA)
        validate(instance=weights, schema=_WEIGHTS_SCHEMA)
        validate(instance=students, schema=_STUDENTS_SCHEMA)
    except ValidationError as e:
        raise ValueError(f"Sample data validation error: {e.message}")

    return standard, weights, students
