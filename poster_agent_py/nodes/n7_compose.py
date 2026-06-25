import os
import time

from PIL import Image, ImageDraw, ImageFont

from config import Config
from state import PosterState
from errors import StateContractError, PosterAgentError

# 尝试加载中文字体，如果失败则用默认
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "C:\\Windows\\Fonts\\msyh.ttc",
]


def _get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def run(state: PosterState) -> dict:
    """N7：海报合成 - 在底图上绘制文字，生成最终海报。"""
    layout = state.get("layout")
    image_path = state.get("image_path")
    copywriting = state.get("copywriting")

    if not layout or not image_path or not copywriting:
        raise StateContractError("N7: layout/image_path/copywriting 缺失")

    print(f"[N7] 合成: {image_path}")

    try:
        img = Image.open(image_path).convert("RGB")
        draw = ImageDraw.Draw(img)

        # 绘制标题
        title_font = _get_font(layout["title"]["size"])
        draw.text(
            (layout["title"]["x"], layout["title"]["y"]),
            copywriting["title"],
            fill="white",
            font=title_font,
        )

        # 绘制副标题
        subtitle_font = _get_font(layout["subtitle"]["size"])
        draw.text(
            (layout["subtitle"]["x"], layout["subtitle"]["y"]),
            copywriting["subtitle"],
            fill="white",
            font=subtitle_font,
        )

        # 绘制正文
        body_font = _get_font(layout["body"]["size"])
        draw.text(
            (layout["body"]["x"], layout["body"]["y"]),
            copywriting["body"],
            fill="white",
            font=body_font,
        )

        # 保存
        os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
        final_path = f"{Config.OUTPUT_DIR}/final_{int(time.time() * 1000)}.png"
        img.save(final_path)
        print(f"[N7] 海报已保存: {final_path}")

    except Exception as e:
        raise PosterAgentError(f"N7: 海报合成失败: {e}")

    logs = state.get("logs", [])
    logs.append(f"N7: 合成完成 -> {final_path}")
    return {
        "final_poster_path": final_path,
        "logs": logs,
    }