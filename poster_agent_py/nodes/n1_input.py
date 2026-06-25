from state import PosterState
from tools.llm_client import call_llm_json
from errors import StateContractError

SYSTEM_PROMPT = """你是一个需求解析助手。将用户的海报需求解析为结构化JSON。
输出格式：
{"scene": "场景", "audience": "受众", "deadline": "截止时间", "key_points": "关键信息"}"""


def run(state: PosterState) -> dict:
    """N1：输入解析 - 将原始用户输入解析为结构化字段。"""
    user_input = state.get("user_input", "")
    if not user_input:
        raise StateContractError("N1: user_input 为空")

    print(f"[N1] 输入: {user_input}")
    parsed = call_llm_json(SYSTEM_PROMPT, user_input)
    print(f"[N1] 解析结果: {parsed}")

    logs = state.get("logs", [])
    logs.append(f"N1: 解析输入 -> scene={parsed.get('scene')}, audience={parsed.get('audience')}")
    return {
        "parsed_input": parsed,
        "logs": logs,
    }