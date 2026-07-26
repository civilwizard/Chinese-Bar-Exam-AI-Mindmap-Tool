from __future__ import annotations

import json
import sys
from pathlib import Path


def _get_data_dir() -> Path:
    """获取 data/ 目录（兼容 PyInstaller 打包模式）。"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "data"
    return Path(__file__).resolve().parent.parent / "data"


class Template:
    """加载后的模板，包含 system 和 human 两个字段。"""

    def __init__(self, system: str, human: str) -> None:
        self.system = system
        self.human = human

    def format(self, **kwargs) -> Template:
        """用传入的参数填充模板中的占位符。"""
        return Template(
            system=self.system.format(**kwargs),
            human=self.human.format(**kwargs),
        )


class TemplateLoader:
    """从 data/ 目录加载提示词模板。

    用法:
        loader = TemplateLoader()
        tpl = loader.load("mindmap_structure")
        filled = tpl.format(topic="刑法基本原则")
    """

    def __init__(self, data_dir: str | Path | None = None) -> None:
        if data_dir is None:
            data_dir = _get_data_dir()
        self._data_dir = Path(data_dir)

    def load(self, name: str) -> Template:
        path = self._data_dir / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"模板文件不存在: {path}")
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return Template(system=data["system"], human=data["human"])
