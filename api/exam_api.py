from flask import Blueprint, request, jsonify

from service.exam import service as exam_service

exam_bp = Blueprint("exam", __name__)


@exam_bp.route("/api/exam/questions", methods=["GET"])
def list_questions():
    """返回所有题目的摘要列表。"""
    questions = exam_service.get_all_questions()
    return jsonify({"ok": True, "data": questions, "total": len(questions)})


@exam_bp.route("/api/exam/question/<qid>", methods=["GET"])
def get_question(qid):
    """返回单题完整数据（不含答案）。"""
    q = exam_service.get_question(qid)
    if q is None:
        return jsonify({"ok": False, "error": "题目不存在"}), 404
    return jsonify({"ok": True, "data": q})


@exam_bp.route("/api/exam/check/<qid>", methods=["POST"])
def check_answer(qid):
    """校验用户答案。"""
    body = request.get_json()
    if not body or "answers" not in body:
        return jsonify({"ok": False, "error": "请提供 answers 字段"}), 400
    user_answers = body["answers"]
    if not isinstance(user_answers, list):
        return jsonify({"ok": False, "error": "answers 必须是数组"}), 400

    result = exam_service.check_answer(qid, user_answers)
    if result is None:
        return jsonify({"ok": False, "error": "题目不存在"}), 404
    return jsonify({"ok": True, "data": result})


@exam_bp.route("/api/exam/categories", methods=["GET"])
def get_categories():
    """返回可用考点树。"""
    tree = exam_service.get_category_tree()
    years = exam_service.get_years()
    return jsonify({"ok": True, "data": {"categories": tree, "years": years}})


@exam_bp.route("/api/exam/filter", methods=["GET"])
def filter_questions():
    """按条件筛选题目。"""
    level1 = request.args.get("level1", "")
    level2 = request.args.get("level2", "")
    qtype = request.args.get("type", "")
    year = request.args.get("year", "")
    questions = exam_service.filter_questions(level1, level2, qtype, year)
    return jsonify({"ok": True, "data": questions, "total": len(questions)})
