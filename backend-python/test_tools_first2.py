# tools.py 前两个工具验收：放在 tools.py 同目录，运行 python3 test_tools_first2.py（或先激活 .venv 后用 python）
# 9 条全 PASS 算 2026-12-04 学习块交付完成。期望值已用 Node 规则等价复刻验证（9/9）。
from tools import classify_ticket, assign_owner

CASES = [
    ("支付失败，扣款了", "bug", "P0", "支付组"),
    ("请问退款多久到账", "question", "P3", "客服组"),
    ("请问为什么支付失败", "bug", "P0", "支付组"),
    ("验证码收不到", "bug", "P1", "账号组"),
    ("怎么重置密码", "question", "P3", "客服组"),
    ("大文件上传卡住", "bug", "P1", "上传组"),
    ("页面白屏报错", "bug", "P1", "前端组"),
    ("希望新增导出功能", "feature", "P2", "产品组"),
    ("今天天气不错", "other", "P3", "通用组"),
]

passed = 0
for text, cat, pri, owner in CASES:
    r = classify_ticket(text)
    ok = (r["category"], r["priority"], r["assignee"]) == (cat, pri, owner) and assign_owner(text) == owner
    print(("PASS" if ok else "FAIL"), text, r)
    passed += ok
print(f"{passed}/{len(CASES)} PASS")
