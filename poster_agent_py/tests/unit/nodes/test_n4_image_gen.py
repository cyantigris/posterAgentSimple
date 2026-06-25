import pytest
from PIL import Image
from nodes import n4_image_gen
from errors import StateContractError, ImageGenError


class TestN4ImageGen:
    @pytest.mark.unit
    def test_happy_path(self, mocker, base_state, tmp_path):
        fake = tmp_path / "fake.png"
        Image.new("RGB", (1024, 1024), "white").save(fake)
        mocker.patch(
            "nodes.n4_image_gen.generate_image",
            return_value=("https://fake/img.png", str(fake)),
        )
        state = {**base_state, "topic": "领导力", "style": "商务简约"}
        result = n4_image_gen.run(state)
        assert result["image_url"] == "https://fake/img.png"
        assert result["image_path"] is not None
        assert result["image_path"].endswith(".png")

    @pytest.mark.unit
    def test_missing_topic_raises(self, base_state):
        state = {**base_state, "style": "商务"}
        with pytest.raises(StateContractError, match="topic 或 style 缺失"):
            n4_image_gen.run(state)

    @pytest.mark.unit
    def test_missing_style_raises(self, base_state):
        state = {**base_state, "topic": "领导力"}
        with pytest.raises(StateContractError, match="topic 或 style 缺失"):
            n4_image_gen.run(state)

    @pytest.mark.unit
    def test_api_failure_raises(self, mocker, base_state):
        mocker.patch(
            "nodes.n4_image_gen.generate_image",
            side_effect=ImageGenError("gen failed"),
        )
        state = {**base_state, "topic": "领导力", "style": "商务"}
        with pytest.raises(ImageGenError):
            n4_image_gen.run(state)