from PIL import Image, ImageFont

from state import PosterState
from errors import StateContractError

# 默认回退布局（当字体测量失败时使用）
_DEFAULT_LAYOUT = {
    "title": {"x": 100, "y": 80, "size": 60},
    "subtitle": {"x": 120, "y": 180, "size": 40},
    "body": {"x": 100, "y": 260, "size": 30},
}


def _measure_text(text: str, font_size: int) -> tuple[int, int]:
    """用 Pillow 测量文字真实像素宽高。"""
    try:
        font = ImageFont.load_default()
        bbox = font.getbbox(text)
        if bbox:
            return bbox[2] - bbox[0], bbox[3] - bbox[1]
        return len(text) * font_size // 2, font_size
    except Exception:
        return len(text) * font_size // 2, font_size


def run(state: PosterState) -> dict:
    """N6：文字排布 - 基于文案和底图尺寸计算文字坐标。"""
    copywriting = state.get("copywriting")
    image_path = state.get("image_path")
    if not copywriting or not image_path:
        raise StateContractError("N6: copywriting 或 image_path 缺失")

    try:
        img = Image.open(image_path)
        img_w, img_h = img.size
    except Exception:
        img_w, img_h = 1024, 1024

    print(f"[N6] 底图尺寸: {img_w}x{img_h}, 文案: {copywriting.get('title')}")

    # 计算各文本区域尺寸和位置
    try:
        t_w, t_h = _measure_text(copywriting.get("title", ""), 60)
        s_w, s_h = _measure_text(copywriting.get("subtitle", ""), 40)
        b_w, b_h = _measure_text(copywriting.get("body", ""), 30)

        layout = {
            "title": {
                "x": (img_w - t_w) // 2,
                "y": int(img_h * 0.15),
                "size": 60,
                "w": t_w,
                "h": t_h,
            },
            "subtitle": {
                "x": (img_w - s_w) // 2,
                "y": int(img_h * 0.15) + t_h + 30,
                "size": 40,
                "w": s_w,
                "h": s_h,
            },
            "body": {
                "x": int(img_w * 0.1),
                "y": int(img_h * 0.15) + t_h + s_h + 60,
                "size": 30,
                "w": b_w,
                "h": b_h,
            },
        }
    except Exception as e:
        print(f"[N6] 字号测量失败，使用默认 layout: {e}")
        layout = _DEFAULT_LAYOUT.copy()

    print(f"[N6] layout title: {layout['title']}")

    logs = state.get("logs", [])
    logs.append(f"N6: 排布完成 -> title@({layout['title']['x']},{layout['title']['y']})")
    return {
        "layout": layout,
        "logs": logs,
    }