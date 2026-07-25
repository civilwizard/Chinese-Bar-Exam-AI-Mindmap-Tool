from __future__ import annotations

from datetime import datetime
from pathlib import Path

from common import save_string
from module.mindmap.generator import MindMapGenerator


def save_text_input(text: str) -> str:
    """将外部文字输入保存到 temp 文件夹下，文件名含时间戳和"文字输入"标识。

    Args:
        text: 外部输入的文字内容。

    Returns:
        txt 文件的完整路径，失败返回空字符串。
    """
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"文字输入_{ts}.txt"

    temp_dir = Path(__file__).resolve().parent.parent.parent / "temp"
    file_path = temp_dir / filename
    ok = save_string(str(temp_dir), text, filename)
    return str(file_path.resolve()) if ok else ""


def generate_from_txt(txt_path: str, json_path: str) -> bool:
    """从 txt 文件读取 prompt，生成思维导图并保存为 JSON。

    Args:
        txt_path: 包含 prompt 的 txt 文件路径。
        json_path: 思维导图 JSON 的保存路径。

    Returns:
        成功返回 True，失败返回 False。
    """
    try:
        prompt = Path(txt_path).read_text(encoding="utf-8")
        generator = MindMapGenerator()
        mindmap = generator.generate(prompt)
        mindmap.save_json(json_path)
        return True
    except (OSError, ValueError):
        return False


if __name__ == "__main__":
    prompt = save_text_input("请你按照指示生成思维导图。刑法的原则分为罪行法定原则、罪行相适应原则，刑法面前人人平等原则，对于罪行法定原则，其思想基础是民主主义和尊重人权主义，其基本内容是成文的罪行法定，内容包括法律主义、禁止习惯法，还有事前的罪行法定，即禁止溯及既往，严格的罪行法定，即禁止类推解释，确定的罪行法定内容包括明确性要求、禁止、绝对不定刑及绝对不定期型，禁止处罚不当罚的行为，禁止不均衡残虐的刑法罪行相适应原则，具体内容则分为报应型和预防型。报应型的因素包括客观危害性和主观恶性，预防型因素及人身危险性")
    generate_from_txt(prompt,r"C:\Users\p1872\Desktop\法考agent\temp\思维导图.json")