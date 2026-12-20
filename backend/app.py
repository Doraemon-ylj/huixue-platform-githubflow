"""慧学课程与考试服务平台 - 后端服务入口。

提供题库管理、成绩分析报表及移动端适配接口。
本模块使用内存数据结构存储，便于在配置管理实验中快速启动与验证。
"""
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

# 内存数据：题库（v1.5 遗留数据，用于演示基线继承）
QUESTIONS = [
    {
        "id": 1,
        "type": "single",
        "stem": "软件配置管理的核心目标是什么？",
        "options": ["版本可控", "提高编译速度", "美化界面", "减少文档"],
        "answer": 0,
        "module": "题库",
    },
    {
        "id": 2,
        "type": "multiple",
        "stem": "以下哪些属于配置项？",
        "options": ["需求文档", "源代码", "测试用例", "员工考勤"],
        "answer": [0, 1, 2],
        "module": "题库",
    },
    {
        "id": 3,
        "type": "judge",
        "stem": "配置项一经基线化就不能直接修改。",
        "options": ["正确", "错误"],
        "answer": 0,
        "module": "题库",
    },
]

# 内存数据：成绩分析
SCORE_RECORDS = [
    {"student_id": "20240001", "name": "张三", "course": "软件工程", "score": 92},
    {"student_id": "20240002", "name": "李四", "course": "软件工程", "score": 78},
    {"student_id": "20240003", "name": "王五", "course": "软件工程", "score": 85},
]


def _now():
    return datetime.now(timezone.utc).isoformat()


@app.get("/")
def health():
    """服务健康检查，供部署运维验证构建来源与运行版本。"""
    return jsonify(
        {
            "status": "ok",
            "service": "huixue-backend",
            "version": "2.0.1",
            "time": _now(),
        }
    )


@app.get("/api/questions")
def list_questions():
    """获取题库列表，支持按题型过滤。"""
    q_type = request.args.get("type")
    data = QUESTIONS
    if q_type:
        data = [q for q in QUESTIONS if q["type"] == q_type]
    return jsonify({"count": len(data), "data": data})


@app.get("/api/questions/search")
def search_questions():
    """按题干关键词模糊搜索题目，关键词为空时返回空结果。"""
    keyword = request.args.get("keyword", "").strip()
    if not keyword:
        return jsonify({"keyword": "", "count": 0, "data": []})
    matched = [q for q in QUESTIONS if keyword in q["stem"]]
    return jsonify({"keyword": keyword, "count": len(matched), "data": matched})


@app.get("/api/questions/<int:question_id>")
def get_question(question_id):
    """按主键获取单道题目。"""
    question = next((q for q in QUESTIONS if q["id"] == question_id), None)
    if question is None:
        return jsonify({"error": "题目不存在", "id": question_id}), 404
    return jsonify(question)


@app.delete("/api/questions/<int:question_id>")
def delete_question(question_id):
    """删除指定题目，题目不存在时返回 404。"""
    index = next(
        (i for i, q in enumerate(QUESTIONS) if q["id"] == question_id), None
    )
    if index is None:
        return jsonify({"error": "题目不存在", "id": question_id}), 404
    removed = QUESTIONS.pop(index)
    return jsonify({"deleted": removed})


@app.post("/api/questions")
def create_question():
    """新增题目（v2.0 题库重构接口）。"""
    payload = request.get_json(silent=True)
    if not payload or "stem" not in payload:
        return jsonify({"error": "缺少必要字段 stem"}), 400
    new_id = max(q["id"] for q in QUESTIONS) + 1 if QUESTIONS else 1
    question = {
        "id": new_id,
        "type": payload.get("type", "single"),
        "stem": payload["stem"],
        "options": payload.get("options", []),
        "answer": payload.get("answer"),
        "module": payload.get("module", "题库"),
    }
    QUESTIONS.append(question)
    return jsonify(question), 201


@app.get("/api/reports/scores")
def score_report():
    """成绩分析报表：返回平均分、最高分、最低分及明细。

    成绩记录为空时返回结构化空报表，避免除零导致 500。
    """
    scores = [r["score"] for r in SCORE_RECORDS]
    if not scores:
        return jsonify(
            {
                "course": "软件工程",
                "student_count": 0,
                "average": None,
                "max": None,
                "min": None,
                "details": [],
            }
        )
    summary = {
        "course": "软件工程",
        "student_count": len(scores),
        "average": round(sum(scores) / len(scores), 2),
        "max": max(scores),
        "min": min(scores),
        "details": SCORE_RECORDS,
    }
    return jsonify(summary)


@app.get("/api/mobile/questions")
def mobile_questions():
    """移动端精简题目接口，去除冗余字段以适配小屏。"""
    slim = [
        {"id": q["id"], "type": q["type"], "stem": q["stem"]}
        for q in QUESTIONS
    ]
    return jsonify({"platform": "mobile", "count": len(slim), "data": slim})


if __name__ == "__main__":
    # 绑定 0.0.0.0 以便容器与局域网访问
    app.run(host="0.0.0.0", port=5000, debug=False)
