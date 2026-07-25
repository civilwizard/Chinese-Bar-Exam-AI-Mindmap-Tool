from __future__ import annotations

from pathlib import Path


def save_string(address: str, content: str, filename: str) -> bool:
    """将字符串保存到指定地址下的文件中。

    Args:
        address: 目标目录路径。
        content: 要写入的字符串内容。
        filename: 文件名。

    Returns:
        写入成功返回 True，失败返回 False。
    """
    try:
        file_path = Path(address) / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        return True
    except OSError:
        return False
