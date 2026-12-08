"""
客户留言智能分流脚本 router.py（大模型版）

使用 DeepSeek 的 deepseek-chat 模型（OpenAI 兼容接口）分析客户留言，返回：
    1. 业务类型：售前咨询 / 技术售后 / 商务合作
    2. 紧急程度：高 / 中 / 低
    3. 核心诉求：一句话总结

API Key 配置：在同目录的 .env 文件中填写 DEEPSEEK_API_KEY=你的密钥
"""

import json
import os

from dotenv import load_dotenv
from openai import OpenAI

# 启动时读取 .env 文件，把里面的配置加载为环境变量
load_dotenv()

DEEPSEEK_BASE_URL = "https://api.deepseek.com"
MODEL_NAME = "deepseek-chat"

SYSTEM_PROMPT = """你是一个客服留言智能分流助手。请阅读用户给出的客户留言，完成三件事：

1. 判断业务类型，只能从以下三者中选一个：
   - 售前咨询：询问价格、功能、参数、试用、购买方式、产品对比等
   - 技术售后：产品使用中的报错、故障、无法登录、退款、安装升级等
   - 商务合作：代理、渠道、采购、招标、战略合作、签约等

2. 判断紧急程度，只能从以下三者中选一个：
   - 高：系统故障、服务不可用、影响正常经营、明确要求立即处理等
   - 中：有问题需要解决但不至于停摆，或一般性的催促
   - 低：普通咨询、了解信息、合作意向、不着急的事项

3. 用一句通顺的中文概括核心诉求，不超过 40 字，不要带"客户想"这类前缀。

输出要求：只输出一个 JSON 对象，不要输出任何解释，不要使用 markdown 代码块。
格式严格如下：
{"业务类型": "售前咨询", "紧急程度": "低", "核心诉求": "一句话总结"}
"""


def route_message(message):
    """
    主函数：输入一段客户留言，返回分类结果字典。

    参数:
        message (str): 客户留言原文

    返回:
        dict: {
            "业务类型": "售前咨询" / "技术售后" / "商务合作",
            "紧急程度": "高" / "中" / "低",
            "核心诉求": "一句话总结",
        }
    """
    if not message or not message.strip():
        return {"业务类型": "售前咨询", "紧急程度": "低", "核心诉求": "（内容为空）"}

    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        raise RuntimeError("未检测到 DEEPSEEK_API_KEY，请在 .env 文件中填写后重启服务")

    # DeepSeek 兼容 OpenAI SDK，只需替换 base_url 和 api_key
    client = OpenAI(api_key=api_key, base_url=DEEPSEEK_BASE_URL, timeout=60)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
        # 开启 JSON 模式，保证返回的是合法 JSON
        response_format={"type": "json_object"},
        temperature=0,  # 降低随机性，让分类结果稳定
        stream=False,
    )

    content = response.choices[0].message.content
    result = json.loads(content)

    # 只取约定的三个字段，避免模型多返回内容影响前端
    return {
        "业务类型": result.get("业务类型", "售前咨询"),
        "紧急程度": result.get("紧急程度", "低"),
        "核心诉求": result.get("核心诉求", ""),
    }


if __name__ == "__main__":
    test_messages = [
        # 测试留言 1：售前咨询
        "你好，我们公司最近在选型，想了解一下你们企业版的价格大概多少？"
        "另外支持私有化部署吗？麻烦尽快回复一下。",

        # 测试留言 2：技术售后，高紧急
        "你们的系统今天早上突然全部登录不上了，页面一直白屏，"
        "生产环境已经瘫痪，客户都在投诉，请立刻处理！",
    ]

    for i, msg in enumerate(test_messages, 1):
        print("=" * 60)
        print(f"测试留言 {i}：{msg}")
        result = route_message(msg)
        print("-" * 60)
        print(f"业务类型：{result['业务类型']}")
        print(f"紧急程度：{result['紧急程度']}")
        print(f"核心诉求：{result['核心诉求']}")
        print()
