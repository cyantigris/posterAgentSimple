from state import PosterState
from tools.llm_client import call_llm_json
from errors import StateContractError, LLMError

SYSTEM_PROMPT = """你是一个文案策划。基于海报主题生成三部分文案。
输出格式：
{"title": "主标题", "subtitle": "副标题", "body": "正文"}"""


def run(state: PosterState) -> dict:
    """N3：文案生成 - 基于主题生成标题、副标题、正文。"""
    topic = state.get("topic")
    if not topic:
        raise StateContractError("N3: topic 为空")

    print(f"[N3] 输入 topic: {topic}")

    for attempt in range(2):
        try:
            copywriting = call_llm_json(SYSTEM_PROMPT, topic)
            break
        except LLMError as e:
            if attempt == 0:
                print(f"[N3] 首次 JSON 解析失败，重试: {e}")
                continue
            raise

    # 校验三字段
    for field in ("title", "subtitle", "body"):
        if field not in copywriting or not copywriting[field]:
            raise LLMError(f"N3: 缺少字段 {field}")

    print(f"[N3] title={copywriting['title']}, subtitle={copywriting['subtitle']}")

    logs = state.get("logs", [])
    logs.append(f"N3: 文案 -> title={copywriting['title']}")
    return {
        "copywriting": copywriting,
        "logs": logs,
    }