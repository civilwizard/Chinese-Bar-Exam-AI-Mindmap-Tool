from __future__ import annotations

from pydantic import BaseModel, Field


class MapNode(BaseModel):
    """思维导图节点。"""
    id: int = Field(description="唯一标识")
    x: int = Field(description="画布 X 坐标")
    y: int = Field(description="画布 Y 坐标")
    text: str = Field(description="节点文本")
    color: str = Field(description="边框颜色，六位十六进制如 #4ECDC4")


class MapEdge(BaseModel):
    """连线。"""
    id: int = Field(description="唯一标识")
    s: int = Field(description="来源节点 id")
    t: int = Field(description="目标节点 id")


class MindMap(BaseModel):
    """完整思维导图（graph 结构）。"""
    title: str = Field(description="思维导图标题")
    nodes: list[MapNode] = Field(description="所有节点")
    edges: list[MapEdge] = Field(description="所有连线")
    nextId: int = Field(description="下一个可用 ID")

    def save_json(self, path: str) -> str:
        """保存为 JSON 文件，返回写入的绝对路径。"""
        from pathlib import Path
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.model_dump_json(indent=2), encoding="utf-8")
        return str(p.resolve())
