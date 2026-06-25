import json

from openai import OpenAI

from config import Config
from errors import LLMError

_client = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=Config.OPENAI_API_KEY, base_url=Config.OPENAI_BASE_URL)
    return _client


def call_llm(system: str, user: str) -> str:
    """调用 LLM 返回纯文本。"""
    try:
        resp = _get_client().chat.completions.create(
            model=Config.LLM_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        raise LLMError(f"LLM call failed: {e}")


def call_llm_json(system: str, user: str) -> dict:
    """调用 LLM 并解析返回 JSON。"""
    text = call_llm(system, user + "\n\n请只返回严格 JSON，不要任何额外文字。")
    try:
        start = text.find("{")
        end = text.rfind("}")
        if start == -1 or end == -1:
            raise ValueError("No JSON object found in response")
        return json.loads(text[start:end + 1])
    except Exception as e:
        raise LLMError(f"LLM JSON parse failed: {e}; raw={text[:200]}")