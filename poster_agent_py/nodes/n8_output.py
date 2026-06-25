import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from state import PosterState


def run(state: PosterState) -> dict:
    """N8：输出 - 组装 result 并落库。"""
    user_input = state.get("user_input", "")
    topic = state.get("topic", "")
    style = state.get("style", "")
    final_poster_path = state.get("final_poster_path")
    qa_passed = state.get("qa_passed", False)
    qa_retry_count = state.get("qa_retry_count", 0)
    logs = state.get("logs", [])

    # 质检耗尽时标记失败
    if not qa_passed and qa_retry_count >= Config.MAX_QA_RETRY:
        success = False
    else:
        success = bool(final_poster_path)

    result = {
        "success": success,
        "final_poster_path": final_poster_path,
        "qa_passed": qa_passed,
        "qa_retry_count": qa_retry_count,
    }

    print(f"[N8] result: {result}")

    # 落库
    try:
        import history
        record = {
            "user_input": user_input,
            "topic": topic,
            "style": style,
            "copywriting": state.get("copywriting"),
            "image_path": state.get("image_path"),
            "final_poster_path": final_poster_path,
            "qa_passed": qa_passed,
            "qa_retry_count": qa_retry_count,
            "result": result,
            "logs": logs,
        }
        history.save_one(record)
        print("[N8] 历史已落库")
    except Exception as e:
        print(f"[N8] 落库失败（不影响返回）: {e}")

    logs.append(f"N8: 完成 -> success={success}, poster={final_poster_path}")
    return {
        "result": result,
        "logs": logs,
    }