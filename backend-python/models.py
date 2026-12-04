# models.py — 对应 Node 版 backend/src/types.ts
# 文件名不能叫 types.py：types 是 Python 标准库模块名，会循环导入。
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Category = Literal["bug", "feature", "question", "other"]
Priority = Literal["P0", "P1", "P2", "P3"]


class RelatedDoc(BaseModel):
    id: str
    title: str
    category: Category
    score: float


class TriageRequest(BaseModel):
    text: str = ""


class TriageResult(BaseModel):
    assignee: str
    category: Category
    checklist: list[str]
    priority: Priority
    relatedDocs: list[RelatedDoc] = Field(default_factory=list)
    source: Literal["mock", "llm"] = "mock"
    steps: list[str]
    summary: str
    truncated: bool
    toolCalls: Optional[list[str]] = None
