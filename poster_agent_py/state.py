from typing import TypedDict, Optional


class PosterState(TypedDict, total=False):
    user_input: str
    parsed_input: dict
    topic: str
    style: str
    copywriting: dict
    image_url: Optional[str]
    image_path: Optional[str]
    qa_passed: bool
    qa_reason: str
    qa_retry_count: int
    layout: dict
    final_poster_path: Optional[str]
    result: dict
    error: Optional[str]
    logs: list