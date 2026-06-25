from state import PosterState
from tools.image_api import generate_image
from errors import StateContractError


def run(state: PosterState) -> dict:
    """N4：图片生成 - 基于主题+风格生成海报底图。"""
    topic = state.get("topic")
    style = state.get("style")
    if not topic or not style:
        raise StateContractError("N4: topic 或 style 缺失")

    print(f"[N4] 输入 topic={topic}, style={style}")
    url, path = generate_image(topic, style)
    print(f"[N4] image_url={url}, image_path={path}")

    logs = state.get("logs", [])
    logs.append(f"N4: 图片生成 -> {path}")
    return {
        "image_url": url,
        "image_path": path,
        "logs": logs,
    }