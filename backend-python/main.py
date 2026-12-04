# main.py — Python 后端入口文件
# 负责：创建 FastAPI 应用、挂 CORS、定义接口路由（GET /health 健康检查、POST /api/triage 工单分诊）。
# 分诊的 mock 规则暂时也写在这里，下一步拆到 tools.py（classify_ticket / assign_owner）。
# 对应 Node 版 backend/src/index.ts（入口与路由）+ triage.ts（mock 规则）。
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from models import Category, Priority, TriageRequest, TriageResult

app = FastAPI(title="ticket-triage-agent (Python)")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MAX_LEN = 5000

# 与 Node 版 triage.ts 相同的规则顺序：支付 → 账号 → 上传 → 前端 → 产品 → 客服
RULES: list[tuple[list[str], Category, Priority, str]] = [
    (["支付失败", "扣款", "退款", "付款", "pay"], "bug", "P0", "支付组"),
    (["登录", "验证码", "收不到", "无法登录", "密码", "账号"], "bug", "P1", "账号组"),
    (["上传失败", "大文件", "上传", "卡住", "超时"], "bug", "P1", "上传组"),
    (["崩溃", "白屏", "闪退", "报错", "打不开", "加载失败"], "bug", "P1", "前端组"),
    (["新增", "希望", "建议", "能否", "想要", "优化", "支持"], "feature", "P2", "产品组"),
    (["怎么", "如何", "为什么", "请问", "咨询", "在哪里"], "question", "P3", "客服组"),
]

CHECKLISTS: dict[Category, list[str]] = {
    "bug": ["复现步骤是否完整", "影响范围与用户数是否确认", "是否有报错截图 / 日志", "回归测试用例是否补充"],
    "feature": ["需求背景与目标用户是否明确", "验收标准是否可测试", "是否评估对现有功能的影响"],
    "other": ["是否需要人工再确认分类", "是否补充缺失的关键信息"],
    "question": ["是否已查知识库并引用对应文档", "回答后是否需要跟进确认"],
}

BUG_SIGNALS = ["失败", "崩溃", "白屏", "闪退", "无法", "收不到", "卡住", "打不开", "扣款"]
QUESTION_WORDS = ["怎么", "如何", "为什么", "请问", "咨询", "在哪里", "多久"]


def triage_mock(raw_text: str) -> TriageResult:
    truncated = len(raw_text) > MAX_LEN
    text = raw_text[:MAX_LEN] if truncated else raw_text
    is_question = any(k in text for k in QUESTION_WORDS)
    has_bug_signal = any(k in text for k in BUG_SIGNALS)

    category: Category = "other"
    priority: Priority = "P3"
    assignee = "通用组"
    if is_question and not has_bug_signal:
        category, priority, assignee = "question", "P3", "客服组"
    else:
        for keywords, cat, pri, owner in RULES:
            if any(k in text for k in keywords):
                category, priority, assignee = cat, pri, owner
                break

    return TriageResult(
        assignee=assignee,
        category=category,
        checklist=CHECKLISTS[category],
        priority=priority,
        relatedDocs=[],  # Day 3 的 kb.py 接上后这里才有真检索结果
        source="mock",
        steps=[
            "1. 分类与定级（mock 规则命中）",
            "2. 检索知识库，找相似工单",
            f"3. 指派给{assignee}",
            "4. 按验收清单逐项确认后关闭",
        ],
        summary=text[:60] + "…" if len(text) > 60 else text,
        truncated=truncated,
    )


@app.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}


@app.post("/api/triage")
def triage(req: TriageRequest):
    text = req.text.strip()
    if not text:
        return JSONResponse(status_code=400, content={"error": "请先输入工单内容"})
    return triage_mock(text)
