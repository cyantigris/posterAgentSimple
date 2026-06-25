class PosterAgentError(Exception):
    """所有自定义异常的基类"""


class LLMError(PosterAgentError):
    """LLM 调用异常"""


class ImageGenError(PosterAgentError):
    """图片生成异常"""


class VisionError(PosterAgentError):
    """视觉质检异常"""


class StateContractError(PosterAgentError):
    """State 字段缺失/类型异常"""