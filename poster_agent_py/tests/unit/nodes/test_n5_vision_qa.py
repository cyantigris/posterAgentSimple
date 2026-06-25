import pytest
from nodes import n5_vision_qa
from errors import StateContractError


class TestN5VisionQA:
    @pytest.mark.unit
    def test_happy_pass(self, mocker, base_state, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"png")
        mocker.patch(
            "nodes.n5_vision_qa.vision_check",
            return_value={"passed": True, "reason": "ok"},
        )
        state = {
            **base_state,
            "image_path": str(fake_img),
            "topic": "领导力",
            "style": "商务简约",
            "qa_retry_count": 0,
        }
        result = n5_vision_qa.run(state)
        assert result["qa_passed"] is True
        assert result["qa_reason"] == "ok"
        assert result["qa_retry_count"] == 1

    @pytest.mark.unit
    def test_happy_fail(self, mocker, base_state, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"png")
        mocker.patch(
            "nodes.n5_vision_qa.vision_check",
            return_value={"passed": False, "reason": "构图偏"},
        )
        state = {
            **base_state,
            "image_path": str(fake_img),
            "topic": "领导力",
            "style": "商务简约",
            "qa_retry_count": 0,
        }
        result = n5_vision_qa.run(state)
        assert result["qa_passed"] is False
        assert result["qa_reason"] == "构图偏"
        assert result["qa_retry_count"] == 1

    @pytest.mark.unit
    def test_missing_image_path_raises(self, base_state):
        state = {**base_state, "topic": "t", "style": "s"}
        with pytest.raises(StateContractError, match="image_path 不存在"):
            n5_vision_qa.run(state)

    @pytest.mark.unit
    def test_vision_fallback_on_exception(self, mocker, base_state, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"png")
        mocker.patch(
            "nodes.n5_vision_qa.vision_check",
            side_effect=Exception("network error"),
        )
        state = {
            **base_state,
            "image_path": str(fake_img),
            "topic": "t",
            "style": "s",
            "qa_retry_count": 0,
        }
        result = n5_vision_qa.run(state)
        assert result["qa_passed"] is False
        assert result["qa_reason"] == "vision_error"
        assert result["qa_retry_count"] == 1

    @pytest.mark.unit
    def test_retry_count_increments(self, mocker, base_state, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"png")
        mocker.patch(
            "nodes.n5_vision_qa.vision_check",
            return_value={"passed": False, "reason": "no"},
        )
        state = {
            **base_state,
            "image_path": str(fake_img),
            "topic": "t",
            "style": "s",
            "qa_retry_count": 2,
        }
        result = n5_vision_qa.run(state)
        assert result["qa_retry_count"] == 3