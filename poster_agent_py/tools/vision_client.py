import base64
import json

from openai import OpenAI

from config import Config
from errors import VisionError

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=Config.OPENAI_API_KEY, base_url=Config.OPENAI_BASE_URL)
    return _client


def vision_check(image_path: str, criteria: str) -> dict:
    """视觉 LLM 质检，返回 {"passed": bool, "reason": str}。"""
    try:
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()

        resp = _get_client().chat.completions.create(
            model=Config.VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"判断这张海报底图是否符合：{criteria}\n返回严格 JSON：{{\"passed\": bool, \"reason\": str}}",
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/png;base64,{b64}"},
                        },
                    ],
                }
            ],
        )
        text = resp.choices[0].message.content
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("No JSON found in vision response")
        return json.loads(text[start:end + 1])
    except Exception as e:
        raise VisionError(f"vision check failed: {e}")