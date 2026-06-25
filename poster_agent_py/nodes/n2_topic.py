from state import PosterState
from tools.llm_client import call_llm_json
from errors import StateContractError

SYSTEM_PROMPT = """你是一个海报主题策划。基于需求给出主题和风格。
输出格式：
{"topic": "主题（≤30字）", "style": "风格关键词"}"""


def run(state: PosterState) -> dict:
    """N2：主题风格 - 生成海报主题和风格方向。"""
    parsed = state.get("parsed_input")
    if not parsed:
        raise StateContractError("N2: parsed_input 不存在")

    print(f"[N2] 输入 parsed_input: {parsed}")
    result = call_llm_json(SYSTEM_PROMPT, str(parsed))
    topic = result.get("topic", "")[:30]
    style = result.get("style", "")
    print(f"[N2] topic={topic}, style={style}")

    logs = state.get("logs", [])
    logs.append(f"N2: 主题={topic}, 风格={style}")
    return {
        "topic": topic,
        "style": style,
        "logs": logs,
    }