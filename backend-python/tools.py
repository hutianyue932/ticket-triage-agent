# tools.py — Agent 工具实现文件
# 负责：把分诊拆成一个个可被大模型调用的工具函数（对应 Node 版 backend/src/tools.ts）。
# 今天先实现前两个：classify_ticket（分类+定级+指派）、assign_owner（只返回负责组）。
# 后面再补 search_knowledge_base（接 kb.py 检索）和 generate_acceptance_checklist（验收清单）。
# 规则顺序照 Node 版 triage.ts：支付 → 账号 → 上传 → 前端 → 产品 → 客服；问题类与 bug 信号的先后判断也在 triage.ts 里。
# 验收：在本目录运行 python3 test_tools_first2.py（或先激活 .venv 后用 python），9 条全 PASS 算完成。
from __future__ import annotations


def classify_ticket(text: str) -> dict:
    """给一段工单文本分类、定级、指派。

    返回 dict，至少包含三个键：
    - category: "bug" / "feature" / "question" / "other"
    - priority: "P0" / "P1" / "P2" / "P3"
    - assignee: 负责组，如 "支付组" / "账号组" / "上传组" / "前端组" / "产品组" / "客服组" / "通用组"
    """
    # TODO(AO): 照 Node 版 triage.ts 的规则顺序自己写实现。
    # 提示：先判断「是问题且没有 bug 信号」→ question/P3/客服组；否则按 RULES 顺序逐组匹配关键词；都没命中 → other/P3/通用组。
    raise NotImplementedError("classify_ticket 还没写：照 triage.ts 的规则顺序实现")


def assign_owner(text: str) -> str:
    """只返回这段工单应该指派给哪个组（字符串）。"""
    # TODO(AO): 可以复用 classify_ticket 的结果，也可以单独按规则判断。
    raise NotImplementedError("assign_owner 还没写")
