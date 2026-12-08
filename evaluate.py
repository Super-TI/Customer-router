"""
evaluate.py — 大模型分类准确率评估脚本

逐条调用 router.py 中的 route_message（真实请求 DeepSeek），
对比模型返回的业务类型与预期类型，统计并打印准确率。

运行方式（在 router-demo 目录下，确保 .env 已配置有效密钥）：
    python evaluate.py
"""

import json
import time

from router import route_message

# ============ 测试用例：留言内容 + 预期业务类型 ============

TEST_CASES = [
    # --- 售前咨询 ---
    {
        "留言": "你们企业版怎么收费？按坐席还是按年？想先试用两周再决定。",
        "预期": "售前咨询",
    },
    {
        # 隐晦表达：不直接说购买，而是“对比别家”
        "留言": "我们目前在用别家的产品，老板让我看看市面上有没有更划算的，你们方便出个方案吗？",
        "预期": "售前咨询",
    },
    {
        # 中英混杂
        "留言": "请问你们的 SaaS 版本支持 SSO 单点登录吗？另外 price 这块有没有 startup 优惠？",
        "预期": "售前咨询",
    },
    # --- 技术售后 ---
    {
        # 情绪宣泄 + 故障
        "留言": "搞什么啊！升级完系统直接崩了，数据全看不到，今天下午就要给客户演示，马上给我解决！",
        "预期": "技术售后",
    },
    {
        # 中英混杂 + 技术细节
        "留言": "Hi，我们这边调用你们的 API 一直返回 500，error message 是 timeout，能帮忙看下吗？",
        "预期": "技术售后",
    },
    {
        # 隐晦表达：不直接报障，描述异常现象
        "留言": "奇怪，昨天还能正常导出报表，今天点了没反应，是我操作不对还是你们改了什么？",
        "预期": "技术售后",
    },
    {
        # 情绪宣泄：没有明确故障词，但属于使用体验投诉
        "留言": "用了半年越来越卡，客服电话永远打不通，再这样我们只能换供应商了！",
        "预期": "技术售后",
    },
    # --- 商务合作 ---
    {
        "留言": "我们是做系统集成的，想成为你们的区域代理，聊聊渠道政策和返点。",
        "预期": "商务合作",
    },
    {
        # 隐晦表达：只说“一起做点事情”
        "留言": "我们手上有不少制造业客户资源，感觉你们的产品挺互补的，有没有兴趣一起做点事情？",
        "预期": "商务合作",
    },
    {
        # 中英混杂
        "留言": "Our team is evaluating long-term partnership，想探讨 OEM 贴牌合作，NDA 可以先签。",
        "预期": "商务合作",
    },
]


def main():
    total = len(TEST_CASES)
    correct = 0
    wrong_cases = []   # 分类不一致的用例
    error_cases = []   # 调用失败 / JSON 解析失败的用例

    print("开始评估，共 %d 条用例，逐条调用 DeepSeek，请耐心等待……\n" % total)
    start_time = time.time()

    for index, case in enumerate(TEST_CASES, 1):
        message = case["留言"]
        expected = case["预期"]
        preview = message if len(message) <= 30 else message[:30] + "…"

        try:
            result = route_message(message)
            actual = result.get("业务类型", "")
        except json.JSONDecodeError as exc:
            # 模型返回内容不是合法 JSON
            error_cases.append((index, preview, "JSON 解析失败: %s" % exc))
            print("[%2d/%d] 异常 | 留言：%s" % (index, total, preview))
            print("         JSON 解析失败：%s\n" % exc)
            continue
        except Exception as exc:
            # 网络、鉴权、余额等其他异常
            error_cases.append((index, preview, "%s: %s" % (type(exc).__name__, exc)))
            print("[%2d/%d] 异常 | 留言：%s" % (index, total, preview))
            print("         %s: %s\n" % (type(exc).__name__, exc))
            continue

        if actual == expected:
            correct += 1
            verdict = "正确"
        else:
            wrong_cases.append((index, preview, expected, actual))
            verdict = "错误"

        print("[%2d/%d] %s | 预期：%s | 实际：%s" % (index, total, verdict, expected, actual))
        print("         留言：%s" % preview)
        print("         核心诉求：%s\n" % result.get("核心诉求", ""))

    elapsed = time.time() - start_time
    accuracy = correct / total * 100 if total else 0

    # ============ 汇总报告 ============
    print("=" * 60)
    print("评估报告")
    print("=" * 60)
    print("总用例数：%d" % total)
    print("分类正确：%d" % correct)
    print("分类错误：%d" % len(wrong_cases))
    print("调用异常：%d" % len(error_cases))
    print("准确率：%.1f%%（正确数 / 总用例数，异常计入不准确）" % accuracy)
    print("总耗时：%.1f 秒" % elapsed)

    if wrong_cases:
        print("\n分类错误的用例明细：")
        for index, preview, expected, actual in wrong_cases:
            print("  第 %d 条 | 预期 %s，实际 %s | %s" % (index, expected, actual, preview))

    if error_cases:
        print("\n异常用例明细：")
        for index, preview, reason in error_cases:
            print("  第 %d 条 | %s | %s" % (index, reason, preview))


if __name__ == "__main__":
    main()
