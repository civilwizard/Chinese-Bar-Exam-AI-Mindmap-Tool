import json
from typing import Any, Optional

_questions: dict[str, dict] = {}
_loaded = False


def load_questions(json_path: str) -> None:
    global _questions, _loaded
    with open(json_path, "r", encoding="utf-8") as f:
        _questions = json.load(f)
    _loaded = True


def is_loaded() -> bool:
    return _loaded


def _strip_answer(q: dict) -> dict:
    """返回不含答案和解析的题目数据。"""
    return {
        "id": q.get("id", ""),
        "题型": q.get("题型", ""),
        "考点": q.get("考点", {}),
        "题干": q.get("题干", ""),
        "选项": q.get("选项", []),
    }


def get_all_questions() -> list[dict]:
    """返回所有题目的摘要列表（不含答案和解析）。"""
    result = []
    for qid, q in _questions.items():
        result.append({
            "id": qid,
            "题型": q.get("题型", ""),
            "考点": q.get("考点", {}),
            "题干": q.get("题干", ""),
        })
    return result


def get_question(qid: str) -> Optional[dict]:
    """返回单题完整数据（不含答案）。"""
    q = _questions.get(qid)
    if q is None:
        return None
    result = dict(q)
    result["id"] = qid
    result.pop("答案", None)
    result.pop("解析", None)
    return result


def check_answer(qid: str, user_answers: list[str]) -> Optional[dict]:
    """校验答案，返回正确/错误 + 正确答案 + 解析。"""
    q = _questions.get(qid)
    if q is None:
        return None
    correct_answers = q.get("答案", [])
    user_set = set(a.strip().upper() for a in user_answers)
    correct_set = set(a.strip().upper() for a in correct_answers)
    return {
        "correct": user_set == correct_set,
        "correct_answers": correct_answers,
        "explanation": q.get("解析", ""),
    }


def get_category_tree() -> list[dict]:
    """返回考点两级树结构。"""
    tree: dict[str, dict[str, int]] = {}
    for q in _questions.values():
        l1 = q.get("考点", {}).get("第一级", "未分类")
        l2 = q.get("考点", {}).get("第二级", "未分类")
        if l1 not in tree:
            tree[l1] = {}
        tree[l1][l2] = tree[l1].get(l2, 0) + 1

    result = []
    for l1, children in tree.items():
        children_list = [
            {"name": name, "count": count}
            for name, count in sorted(children.items(), key=lambda x: -x[1])
        ]
        result.append({
            "name": l1,
            "total": sum(c["count"] for c in children_list),
            "children": children_list,
        })
    result.sort(key=lambda x: -x["total"])
    return result


def filter_questions(level1: str = "", level2: str = "", qtype: str = "", year: str = "") -> list[dict]:
    """按条件筛选题目，返回摘要列表。"""
    result = []
    for qid, q in _questions.items():
        if level1 and q.get("考点", {}).get("第一级", "") != level1:
            continue
        if level2 and q.get("考点", {}).get("第二级", "") != level2:
            continue
        if qtype and q.get("题型", "") != qtype:
            continue
        if year and not qid.startswith(year):
            continue
        result.append({
            "id": qid,
            "题型": q.get("题型", ""),
            "考点": q.get("考点", {}),
            "题干": q.get("题干", ""),
        })
    return result


def get_years() -> list[str]:
    """返回题目中所有年份。"""
    years = sorted({qid[:4] for qid in _questions.keys()}, reverse=True)
    return years
