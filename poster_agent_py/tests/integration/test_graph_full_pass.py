import pytest
from PIL import Image
from graph import build_graph


@pytest.mark.integration
def test_happy_path(
    mocker,
    base_state,
    temp_history_file,
    tmp_path,
):
    # N1-N3: mock LLM 调用（节点级）
    mocker.patch(
        "nodes.n1_input.call_llm_json",
        return_value={"scene": "meeting", "audience": "club"},
    )
    mocker.patch(
        "nodes.n2_topic.call_llm_json",
        return_value={"topic": "领导力", "style": "商务简约"},
    )
    mocker.patch(
        "nodes.n3_copywriting.call_llm_json",
        return_value={"title": "标题", "subtitle": "副标题", "body": "正文"},
    )

    # N4: mock 图片生成（节点级）
    fake_img = tmp_path / "fake.png"
    Image.new("RGB", (1024, 1024), "white").save(fake_img)
    mocker.patch(
        "nodes.n4_image_gen.generate_image",
        return_value=("https://fake/img.png", str(fake_img)),
    )

    # N5: mock 视觉质检（节点级）
    mocker.patch(
        "nodes.n5_vision_qa.vision_check",
        return_value={"passed": True, "reason": "ok"},
    )

    # N7: mock 合成
    out = tmp_path / "final.png"
    out.write_bytes(b"png")
    mocker.patch(
        "nodes.n7_compose.run",
        return_value={"final_poster_path": str(out), "logs": ["n7 done"]},
    )

    app = build_graph()
    final = app.invoke(base_state)

    assert final["result"]["success"] is True
    assert final["qa_passed"] is True
    assert final["qa_retry_count"] == 1


@pytest.mark.integration
def test_graph_full_pass_with_qa_mock(
    mocker,
    base_state,
    temp_history_file,
    tmp_path,
):
    """完整路径测试：模拟全流程通过。"""
    mocker.patch(
        "nodes.n1_input.call_llm_json",
        return_value={"scene": "meeting", "audience": "club"},
    )
    mocker.patch(
        "nodes.n2_topic.call_llm_json",
        return_value={"topic": "领导力", "style": "商务简约"},
    )
    mocker.patch(
        "nodes.n3_copywriting.call_llm_json",
        return_value={"title": "标题", "subtitle": "副标题", "body": "正文"},
    )

    fake_img = tmp_path / "fake.png"
    Image.new("RGB", (1024, 1024), "white").save(fake_img)
    mocker.patch(
        "nodes.n4_image_gen.generate_image",
        return_value=("https://fake/img.png", str(fake_img)),
    )

    mocker.patch(
        "nodes.n5_vision_qa.vision_check",
        return_value={"passed": True, "reason": "ok"},
    )

    out = tmp_path / "final.png"
    out.write_bytes(b"png")
    mocker.patch(
        "nodes.n7_compose.run",
        return_value={"final_poster_path": str(out), "logs": ["n7 done"]},
    )

    app = build_graph()
    final = app.invoke(base_state)

    assert final["result"]["success"] is True
    assert final["qa_passed"] is True