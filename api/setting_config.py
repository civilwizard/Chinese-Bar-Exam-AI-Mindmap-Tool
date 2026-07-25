from flask import Blueprint, request, jsonify

from common.apikey import apikey

setting_bp = Blueprint("setting", __name__)

# DeepSeek 预设配置
PRESETS = {
    "deepseek": {
        "provider": "deepseek",
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-v4-flash",
    },
}


@setting_bp.route("/api/settings", methods=["GET"])
def get_settings():
    cfg = apikey.get_cfg()
    masked_key = ""
    raw = cfg.get("api_key", "")
    if raw and len(raw) > 8:
        masked_key = raw[:4] + "****" + raw[-4:]
    elif raw:
        masked_key = "****"
    return jsonify({
        "ok": True,
        "data": {
            "provider": cfg.get("provider", ""),
            "api_key": masked_key,
            "has_key": bool(raw),
            "base_url": cfg.get("base_url", ""),
            "model": cfg.get("model", ""),
        },
    })


@setting_bp.route("/api/settings", methods=["POST"])
def save_settings():
    data = request.get_json()
    if not data:
        return jsonify({"ok": False, "error": "请求数据为空"}), 400

    provider = data.get("provider", "").strip()
    api_key = data.get("api_key", "").strip()
    base_url = data.get("base_url", "").strip()
    model = data.get("model", "").strip()

    if not api_key:
        # 留空则沿用已有 key
        api_key = apikey.get_cfg().get("api_key", "")
        if not api_key:
            return jsonify({"ok": False, "error": "API Key 不能为空"}), 400

    apikey.set_cfg(
        provider=provider or "deepseek",
        api_key=api_key,
        base_url=base_url,
        model=model,
    )
    return jsonify({"ok": True, "message": "设置已保存"})


@setting_bp.route("/api/settings/presets", methods=["GET"])
def get_presets():
    return jsonify({"ok": True, "data": PRESETS})
