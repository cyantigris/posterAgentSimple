import pytest
from PIL import Image
from graph import build_graph


@pytest.mark.integration
def test_qa_fails_twice_then_pass(
    mocker,
    base_state,
    temp_history_file,
    tmp_path,
):
    # N4: mock 图片生成
    fake_img = tmp_path / "fake.png"
    Image.new("RGB", (1024, 1024), "white").save(fake_img)
    mocker.patch(
        "nodes.n4_image_gen.generate_image",
        return_value=("https://fake/img.png", str(fake_img)),
    )

    # N5: vision_check 依次失败2次，第3次通过
    vision_node = mocker.patch("nodes.n5_vision_qa.vision_check")
    vision_node.side_effect = [
        {"passed": False, "reason": "构图"},
        {"passed": False, "reason": "颜色"},
        {"passed": True, "reason": "ok"},
    ]

    mocker.patch(
        "nodes.n1_input.call_llm_json",
        return_value={"scene": "x"},
    )
    mocker.patch(
        "nodes.n2_topic.call_llm_json",
        return_value={"topic": "x", "style": "x"},
    )
    mocker.patch(
        "nodes.n3_copywriting.call_llm_json",
        return_value={"title": "x", "subtitle": "x", "body": "x"},
    )

    app = build_graph()
    final = app.invoke(base_state)

    assert vision_node.call_count == 3
    assert final["qa_passed"] is True
    assert final["qa_retry_count"] == 3


@pytest.mark.integration
def test_qa_exhausted_goes_to_n8(
    mocker,
    base_state,
    temp_history_file,
    tmp_path,
):
    # N4: mock 图片生成
    fake_img = tmp_path / "fake.png"
    Image.new("RGB", (1024, 1024), "white").save(fake_img)
    mocker.patch(
        "nodes.n4_image_gen.generate_image",
        return_value=("https://fake/img.png", str(fake_img)),
    )

    # N5: 始终失败
    mocker.patch(
        "nodes.n5_vision_qa.vision_check",
        return_value={"passed": False, "reason": "always fail"},
    )

    mocker.patch(
        "nodes.n1_input.call_llm_json",
        return_value={"scene": "x"},
    )
    mocker.patch(
        "nodes.n2_topic.call_llm_json",
        return_value={"topic": "x", "style": "x"},
    )
    mocker.patch(
        "nodes.n3_copywriting.call_llm_json",
        return_value={"title": "x", "subtitle": "x", "body": "x"},
    )

    app = build_graph()
    final = app.invoke(base_state)

    assert final["qa_retry_count"] == 3
    assert final["qa_passed"] is False
    assert final["result"]["success"] is False