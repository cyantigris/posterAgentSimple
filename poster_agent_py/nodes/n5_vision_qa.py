from state import PosterState
from tools.vision_client import vision_check
from errors import StateContractError


def run(state: PosterState) -> dict:
    """N5：视觉 LLM 质检 - 判断底图是否符合要求。"""
    image_path = state.get("image_path")
    topic = state.get("topic", "")
    style = state.get("style", "")

    if not image_path:
        raise StateContractError("N5: image_path 不存在")

    criteria = f"海报底图需符合主题「{topic}」和风格「{style}」，包含留白、主体明显、配色不超3色、无明显文字"
    print(f"[N5] 质检: {image_path}, criteria={criteria[:60]}...")

    retry_count = state.get("qa_retry_count", 0) + 1

    try:
        result = vision_check(image_path, criteria)
        qa_passed = result.get("passed", False)
        qa_reason = result.get("reason", "")
    except Exception as e:
        print(f"[N5] 视觉调用失败: {e}")
        qa_passed = False
        qa_reason = "vision_error"

    print(f"[N5] qa_passed={qa_passed}, reason={qa_reason}, retry={retry_count}")

    logs = state.get("logs", [])
    logs.append(f"N5: 质检结果 -> passed={qa_passed}, reason={qa_reason}, retry={retry_count}")
    return {
        "qa_passed": qa_passed,
        "qa_reason": qa_reason,
        "qa_retry_count": retry_count,
        "logs": logs,
    }