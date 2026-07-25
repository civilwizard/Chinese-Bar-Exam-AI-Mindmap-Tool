import os

from flask import Blueprint, request, jsonify

from service.mindmap.mindmap import save_text_input, generate_from_txt

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

mindmap_bp = Blueprint("mindmap", __name__)


@mindmap_bp.route("/process", methods=["POST"])
def process():
    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"ok": False, "error": "输入内容为空"}), 400

    txt_path = save_text_input(text)
    if not txt_path:
        return jsonify({"ok": False, "error": "保存失败"}), 500

    json_path = os.path.join(PROJECT_DIR, "output", "思维导图.json")

    ok = generate_from_txt(txt_path, json_path)
    if not ok:
        return jsonify({"ok": False, "error": "生成思维导图失败"}), 500

    return jsonify({"ok": True, "txt": txt_path, "json": json_path})


@mindmap_bp.route("/voice", methods=["POST"])
def voice():
    print("[语音] 语音功能待实现")
    return jsonify({"ok": True, "message": "语音功能待实现"})


@mindmap_bp.route("/click", methods=["POST"])
def click():
    data = request.get_json()
    btn = data.get("button", "未知")
    print(f"[按钮点击] {btn}")
    return jsonify({"ok": True})
