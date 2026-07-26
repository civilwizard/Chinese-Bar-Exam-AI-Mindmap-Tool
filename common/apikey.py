import json
import os
import sys
from pathlib import Path
from typing import Any, Optional, Union

from langchain_openai import ChatOpenAI


class APIKeyStore:
    """加载 config/apikey.json，支持环境变量覆盖 api_key。

    用法:
        from common.apikey import apikey

        cfg = apikey.get_cfg()
        llm = apikey.get_llm(cfg, temperature=0.1)
    """

    def __init__(self, config_path: Optional[Union[str, Path]] = None):
        if config_path is None:
            if getattr(sys, "frozen", False):
                # PyInstaller 打包后，去 exe 所在目录找 config/apikey.json
                config_path = (
                    Path(sys.executable).resolve().parent / "config" / "apikey.json"
                )
            else:
                # 开发模式：相对于 common/../config/apikey.json
                config_path = (
                    Path(__file__).resolve().parent.parent / "config" / "apikey.json"
                )
        self._path = Path(config_path)
        self._data: dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        if not self._path.exists():
            raise FileNotFoundError(f"配置文件不存在: {self._path}")
        with open(self._path, "r", encoding="utf-8") as f:
            self._data = json.load(f)

    def get_cfg(self) -> dict[str, Any]:
        cfg = dict(self._data)
        env_key = f"{cfg.get('provider', '').upper()}_API_KEY"
        if env_key in os.environ:
            cfg["api_key"] = os.environ[env_key]
        return cfg

    def set_cfg(self, **kwargs) -> None:
        for k in ("provider", "api_key", "base_url", "model"):
            if k in kwargs:
                self._data[k] = kwargs[k]
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    def get_llm(self, cfg: dict, **kwargs) -> ChatOpenAI:
        model = kwargs.pop("model", cfg.get("model", "gpt-3.5-turbo"))
        return ChatOpenAI(
            api_key=cfg["api_key"],
            base_url=cfg["base_url"],
            model=model,
            **kwargs,
        )

    def __getitem__(self, key: str) -> Any:
        return self._data[key]


apikey = APIKeyStore()
