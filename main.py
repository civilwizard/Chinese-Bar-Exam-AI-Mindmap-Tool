import os
import shutil
import sys
import time
import threading
import webbrowser
from flask import Flask, jsonify, send_from_directory
from flask_sock import Sock

app = Flask(__name__, static_folder=".", static_url_path="")
sock = Sock(app)

if getattr(sys, "frozen", False):
    PROJECT_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_DIR, "data")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "output")
USERDATA_DIR = os.path.join(PROJECT_DIR, "user-data")
PICTURE_DIR = os.path.join(USERDATA_DIR, "picture")

from api.mindmap_api import mindmap_bp
from api.setting_config import setting_bp
from api.exam_api import exam_bp
from service.asr.websocket_handler import ASRWebSocketHandler
from service.asr.recognizer import preload
from service.exam.service import load_questions, init_record

app.register_blueprint(mindmap_bp)
app.register_blueprint(setting_bp)
app.register_blueprint(exam_bp)

EXAM_JSON = os.path.join(USERDATA_DIR, "exam", "法考分科真题.json")
load_questions(EXAM_JSON)
init_record(os.path.join(DATA_DIR, "错题记录.xlsx"))


@sock.route("/ws/asr")
def asr_websocket(ws):
    handler = ASRWebSocketHandler()
    while True:
        data = ws.receive()
        if data is None:
            break
        text = handler.process_chunk(data)
        ws.send(text)

_shutdown_requested = False


@app.route("/")
def index():
    return send_from_directory(DATA_DIR, "index.html")


@app.route("/exam")
def exam_page():
    return send_from_directory(DATA_DIR, "刷题.html")


@app.route("/api/pictures")
def list_pictures():
    if not os.path.isdir(PICTURE_DIR):
        return jsonify({"ok": True, "pictures": []})
    files = sorted([
        f for f in os.listdir(PICTURE_DIR)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp"))
    ])
    return jsonify({"ok": True, "pictures": files})


@app.route("/user-data/picture/<path:filename>")
def serve_picture(filename):
    return send_from_directory(PICTURE_DIR, filename)


@app.route("/shutdown", methods=["GET", "POST"])
def shutdown():
    global _shutdown_requested
    _shutdown_requested = True
    threading.Thread(target=_do_shutdown, daemon=True).start()
    return jsonify({"ok": True})


def _do_shutdown():
    time.sleep(0.3)
    # 退出前复制错题记录到 output
    src = os.path.join(DATA_DIR, "错题记录.xlsx")
    if os.path.exists(src):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        shutil.copy2(src, os.path.join(OUTPUT_DIR, "错题记录.xlsx"))
    time.sleep(0.2)
    os._exit(0)


if __name__ == "__main__":
    # 启动选择器
    try:
        from module.tkinter.launcher import show_launcher
        mode = show_launcher()
    except Exception:
        mode = "mindmap"

    port = 5000

    def open_browser():
        time.sleep(0.8)
        if mode == "exam":
            webbrowser.open(f"http://127.0.0.1:{port}/exam")
        else:
            webbrowser.open(f"http://127.0.0.1:{port}")

    threading.Thread(target=open_browser, daemon=True).start()
    threading.Thread(target=preload, daemon=True).start()
    app.run(host="127.0.0.1", port=port, debug=False)
