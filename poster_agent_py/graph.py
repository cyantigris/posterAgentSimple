from langgraph.graph import StateGraph, START, END

from state import PosterState
from nodes import (
    n1_input,
    n2_topic,
    n3_copywriting,
    n4_image_gen,
    n5_vision_qa,
    n6_layout,
    n7_compose,
    n8_output,
)
from config import Config


def qa_router(state: PosterState) -> str:
    """质检路由：
    - passed → N6
    - failed 且 retry < max → N4（重试）
    - failed 且 retry >= max → N8（超限）
    """
    if state.get("qa_passed"):
        return "n6"
    if state.get("qa_retry_count", 0) >= Config.MAX_QA_RETRY:
        return "n8"
    return "n4"


def build_graph():
    """构建并编译 LangGraph 图。"""
    g = StateGraph(PosterState)

    g.add_node("n1", n1_input.run)
    g.add_node("n2", n2_topic.run)
    g.add_node("n3", n3_copywriting.run)
    g.add_node("n4", n4_image_gen.run)
    g.add_node("n5", n5_vision_qa.run)
    g.add_node("n6", n6_layout.run)
    g.add_node("n7", n7_compose.run)
    g.add_node("n8", n8_output.run)

    g.add_edge(START, "n1")
    g.add_edge("n1", "n2")
    g.add_edge("n2", "n3")
    g.add_edge("n3", "n4")
    g.add_edge("n4", "n5")

    g.add_conditional_edges(
        "n5",
        qa_router,
        {"n4": "n4", "n6": "n6", "n8": "n8"},
    )

    g.add_edge("n6", "n7")
    g.add_edge("n7", "n8")
    g.add_edge("n8", END)

    return g.compile()