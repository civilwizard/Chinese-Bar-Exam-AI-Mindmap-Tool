import sys
from pathlib import Path

from common.apikey import apikey
from common.file_utils import save_string
from common.template import TemplateLoader


def get_project_root() -> Path:
    """获取项目根目录（兼容 PyInstaller 打包模式）。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent

