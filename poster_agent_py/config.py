import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
    VISION_MODEL = os.getenv("VISION_MODEL", "gpt-4o")
    IMAGE_MODEL = os.getenv("IMAGE_MODEL", "dall-e-3")
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./output")
    MAX_QA_RETRY = int(os.getenv("MAX_QA_RETRY", "3"))