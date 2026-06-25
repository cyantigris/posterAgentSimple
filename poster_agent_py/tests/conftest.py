import pytest
from PIL import Image


# ---------- 工具层 mock ----------


@pytest.fixture
def mock_llm(mocker):
    """mock tools.llm_client.call_llm"""
    return mocker.patch("tools.llm_client.call_llm", return_value="mocked")


@pytest.fixture
def mock_llm_json(mocker):
    """mock tools.llm_client.call_llm_json"""
    return mocker.patch("tools.llm_client.call_llm_json")


@pytest.fixture
def mock_image_gen(mocker, tmp_path):
    fake = tmp_path / "fake.png"
    Image.new("RGB", (1024, 1024), "white").save(fake)
    return mocker.patch(
        "tools.image_api.generate_image",
        return_value=("https://fake/img.png", str(fake)),
    )


@pytest.fixture
def mock_vision_pass(mocker):
    return mocker.patch(
        "tools.vision_client.vision_check",
        return_value={"passed": True, "reason": "ok"},
    )


@pytest.fixture
def mock_vision_fail(mocker):
    return mocker.patch(
        "tools.vision_client.vision_check",
        return_value={"passed": False, "reason": "构图偏"},
    )


# ---------- 节点层 mock（由于节点用 from X import Y，需在节点模块级 patch）----------


@pytest.fixture
def mock_node_llm_json(mocker):
    """同时 mock tools 层和 nodes 各模块对 call_llm_json 的引用"""
    ret = {"scene": "meeting", "audience": "club", "deadline": "周三", "key_points": "领导力"}
    p1 = mocker.patch("tools.llm_client.call_llm_json", return_value=ret)
    p2 = mocker.patch("nodes.n1_input.call_llm_json", return_value=ret)
    p3 = mocker.patch("nodes.n2_topic.call_llm_json", return_value=ret)
    return p1


# ---------- 通用 state 固定件 ----------


@pytest.fixture
def base_state():
    return {
        "user_input": "萧山头马周三晚 meeting 海报",
        "qa_retry_count": 0,
        "logs": [],
    }


@pytest.fixture
def temp_history_file(tmp_path, monkeypatch):
    f = tmp_path / "history.json"
    monkeypatch.setattr("history.HISTORY_FILE", str(f))
    return f