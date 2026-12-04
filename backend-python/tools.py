# tools.py — Agent 工具实现文件
# 负责：把分诊拆成一个个可被大模型调用的工具函数（对应 Node 版 backend/src/tools.ts）。
# 已实现前两个：classify_ticket（分类+定级+指派）、assign_owner（只返回负责组），规则照 Node 版 triage.ts 翻译。
# 后面再补 search_knowledge_base（接 kb.py 检索）和 generate_acceptance_checklist（验收清单）。
# 验收：在本目录运行 python3 test_tools_first2.py（或先激活 .venv 后用 python），9 条全 PASS 算完成。
from __future__ import annotations

MAX_LEN = 5000

# 规则顺序照 Node 版 triage.ts：支付 → 账号 → 上传 → 前端 → 产品 → 客服
# 每条规则：(关键词列表, 分类, 优先级, 负责组)
RULES: list[tuple[list[str], str, str, str]] = [
    (["支付失败", "扣款", "退款", "付款", "pay"], "bug", "P0", "支付组"),
    (["登录", "验证码", "收不到", "无法登录", "密码", "账号"], "bug", "P1", "账号组"),
    (["上传失败", "大文件", "上传", "卡住", "超时"], "bug", "P1", "上传组"),
    (["崩溃", "白屏", "闪退", "报错", "打不开", "加载失败"], "bug", "P1", "前端组"),
    (["新增", "希望", "建议", "能否", "想要", "优化", "支持"], "feature", "P2", "产品组"),
    (["怎么", "如何", "为什么", "请问", "咨询", "在哪里"], "question", "P3", "客服组"),
]

# 咨询句式词：命中且没有故障信号词时，优先判为 question（照 triage.ts 的 isQuestion）
QUESTION_WORDS = ["怎么", "如何", "为什么", "请问", "咨询", "在哪里", "多久"]

# 故障信号词：出现就说明真出故障了，不按咨询处理（照 triage.ts 的 BUG_SIGNALS）
BUG_SIGNALS = ["失败", "崩溃", "白屏", "闪退", "无法", "收不到", "卡住", "打不开", "扣款"]


def classify_ticket(text: str) -> dict:
    """给一段工单文本分类、定级、指派。

    返回 dict，包含三个键：
    - category: "bug" / "feature" / "question" / "other"
    - priority: "P0" / "P1" / "P2" / "P3"
    - assignee: 负责组，如 "支付组" / "账号组" / "上传组" / "前端组" / "产品组" / "客服组" / "通用组"
    """
    text = text[:MAX_LEN]
    is_question = any(k in text for k in QUESTION_WORDS)
    has_bug_signal = any(k in text for k in BUG_SIGNALS)

    if is_question and not has_bug_signal:
        # 咨询句式且没有故障信号 → question 规则（客服组）
        for _keywords, category, priority, assignee in RULES:
            if category == "question":
                return {"category": category, "priority": priority, "assignee": assignee}

    # 按规则顺序逐组匹配关键词，先命中的赢
    for keywords, category, priority, assignee in RULES:
        if any(k in text for k in keywords):
            return {"category": category, "priority": priority, "assignee": assignee}

    # 都没命中 → other / P3 / 通用组
    return {"category": "other", "priority": "P3", "assignee": "通用组"}


def assign_owner(text: str) -> str:
    """只返回这段工单应该指派给哪个组（字符串）。"""
    return classify_ticket(text)["assignee"]
