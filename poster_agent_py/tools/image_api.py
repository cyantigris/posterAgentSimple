import os
import time

import requests
from openai import OpenAI

from config import Config
from errors import ImageGenError

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=Config.OPENAI_API_KEY, base_url=Config.OPENAI_BASE_URL)
    return _client


def generate_image(prompt: str, style: str) -> tuple[str, str]:
    """生成海报底图，返回 (url, local_path)。"""
    full_prompt = f"{prompt}, style: {style}, high quality poster background, no text"
    last_err: Exception | None = None
    for attempt in range(2):
        try:
            resp = _get_client().images.generate(
                model=Config.IMAGE_MODEL,
                prompt=full_prompt,
                size="1024x1024",
                n=1,
            )
            url = resp.data[0].url
            os.makedirs(Config.OUTPUT_DIR, exist_ok=True)
            path = f"{Config.OUTPUT_DIR}/raw_{int(time.time() * 1000)}.png"
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)
            return url, path
        except Exception as e:
            last_err = e
            time.sleep(1)
    raise ImageGenError(f"image gen failed after 2 retries: {last_err}")