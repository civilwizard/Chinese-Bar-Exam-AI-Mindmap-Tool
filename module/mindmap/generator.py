from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import ValidationError

from common import get_project_root
from common.apikey import apikey
from common.template import TemplateLoader, Template
from module.mindmap.schema import MindMap


class MindMapGenerator:
    """三阶段思维链的 AI 思维导图生成器。

    Round 1: 输入话题 → 拆解节点排布（纯内容，无格式约束）
    Round 2: 原始话题 + Round 1 结果 → 审查修正
    Round 3: 修正后的排布 → 格式化为目标 JSON → Pydantic 校验重试

    用法:
        gen = MindMapGenerator()
        mm = gen.generate("刑法基本原则")
    """

    def __init__(self, temperature: float = 0.3, max_retries: int = 3) -> None:
        cfg = apikey.get_cfg()
        self.llm = apikey.get_llm(cfg, temperature=temperature)
        self.loader = TemplateLoader()
        self.max_retries = max_retries
        self._log_lines: list[str] = []

    def generate(self, topic: str) -> MindMap:
        self._log_lines = []
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._log(f"=== MindMap Generation Log ===\n时间: {datetime.now()}\n话题: {topic}\n")

        # Round 1: 拆解节点排布
        struct_tpl = self.loader.load("mindmap_structure").format(topic=topic)
        struct_raw = self._call_llm(struct_tpl, "Round 1: 节点排布")

        # Round 2: 审查修正
        review_tpl = self.loader.load("mindmap_review").format(
            topic=topic, structure=struct_raw,
        )
        reviewed_raw = self._call_llm(review_tpl, "Round 2: 审查修正")

        # Round 3: 格式化 JSON
        format_tpl = self.loader.load("mindmap_format").format(structure=reviewed_raw)
        json_raw = self._call_llm(format_tpl, "Round 3: 格式化 JSON")

        # 校验 + 重试
        for attempt in range(self.max_retries):
            mm, error = self._try_parse(json_raw)
            if mm is not None:
                self._auto_layout(mm)
                self._write_log(ts)
                return mm
            self._log(f"  校验失败 (attempt {attempt + 1}/{self.max_retries}): {error}")
            if attempt == self.max_retries - 1:
                self._write_log(ts)
                raise ValueError(
                    f"经过 {self.max_retries} 次重试仍无法生成有效 JSON，"
                    f"最后一次错误:\n{error}"
                )
            retry_tpl = self.loader.load("mindmap_retry").format(
                errors=error,
                previous_output=json_raw,
            )
            json_raw = self._call_llm(retry_tpl, f"Round 3 重试 {attempt + 1}")

        raise RuntimeError("unreachable")

    # ------------------------------------------------------------------
    #  internal helpers
    # ------------------------------------------------------------------

    def _call_llm(self, tpl: Template, label: str) -> str:
        self._log(f"\n--- {label} ---")
        self._log(f"System:\n{tpl.system}\n")
        self._log(f"Human:\n{tpl.human}\n")
        resp = self.llm.invoke([
            SystemMessage(content=tpl.system),
            HumanMessage(content=tpl.human),
        ])
        self._log(f"Output:\n{resp.content}\n")
        return resp.content

    def _log(self, msg: str) -> None:
        self._log_lines.append(msg)

    def _write_log(self, ts: str) -> None:
        log_dir = get_project_root() / "temp"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_path = log_dir / f"mindmap_log_{ts}.txt"
        log_path.write_text("\n".join(self._log_lines), encoding="utf-8")
        print(f"[日志已保存: {log_path}]")

    def _auto_layout(self, mm: MindMap) -> None:
        """根据树结构重新计算所有节点坐标，保证不重叠、连线不穿盒。"""
        if not mm.nodes:
            return

        # 1. 建树
        children_of: dict[int, list[int]] = {n.id: [] for n in mm.nodes}
        parent_of: dict[int, int] = {}
        for e in mm.edges:
            children_of[e.s].append(e.t)
            parent_of[e.t] = e.s
        root_id = next(n.id for n in mm.nodes if n.id not in parent_of)

        # 2. BFS 算深度
        depth_of: dict[int, int] = {root_id: 0}
        queue = [root_id]
        while queue:
            pid = queue.pop(0)
            for cid in children_of[pid]:
                depth_of[cid] = depth_of[pid] + 1
                queue.append(cid)

        # 3. DFS 算 y（叶子从上到下排列，内部节点居中）
        SPACING = 80  # 节点高度 50 + 间隙 30

        def layout_y(node_id: int, y_start: int) -> int:
            kids = children_of[node_id]
            if not kids:
                self._y_pos[node_id] = y_start
                return y_start + SPACING
            cy = y_start
            for cid in kids:
                cy = layout_y(cid, cy)
            first_y = self._y_pos[kids[0]]
            last_y = self._y_pos[kids[-1]]
            self._y_pos[node_id] = (first_y + last_y) // 2
            return cy

        self._y_pos: dict[int, int] = {}
        layout_y(root_id, 80)

        # 4. 按深度赋 x（x = 600 - depth * 250）
        for n in mm.nodes:
            n.x = 600 - depth_of[n.id] * 250
            n.y = self._y_pos[n.id]

        # 5. 整体平移确保不出画布
        min_x = min(n.x for n in mm.nodes)
        min_y = min(n.y for n in mm.nodes)
        dx = 10 - min_x if min_x < 10 else 0
        dy = 60 - min_y if min_y < 60 else 0
        if dx or dy:
            for n in mm.nodes:
                n.x += dx
                n.y += dy

        del self._y_pos

    def _try_parse(self, raw: str) -> tuple[MindMap | None, str | None]:
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            cleaned = "\n".join(lines[1:])
            if cleaned.endswith("```"):
                cleaned = cleaned.rsplit("\n", 1)[0]

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as e:
            return None, f"JSON 解析失败（格式不合法）: {e}"

        try:
            return MindMap.model_validate(data), None
        except ValidationError as e:
            return None, f"数据校验失败（结构不符合规范）:\n{e}"
