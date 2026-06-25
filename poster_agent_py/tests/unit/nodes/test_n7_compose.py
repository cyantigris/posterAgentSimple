import pytest
from nodes import n7_compose
from errors import StateContractError


class TestN7Compose:
    @pytest.mark.unit
    def test_happy_path(self, base_state, tmp_path):
        from PIL import Image
        bg = tmp_path / "bg.png"
        Image.new("RGB", (1024, 1024), "white").save(bg)

        state = {
            **base_state,
            "copywriting": {"title": "标题", "subtitle": "副标题", "body": "正文"},
            "image_path": str(bg),
            "layout": {
                "title": {"x": 100, "y": 100, "size": 60},
                "subtitle": {"x": 100, "y": 200, "size": 40},
                "body": {"x": 100, "y": 300, "size": 30},
            },
        }
        result = n7_compose.run(state)
        assert result["final_poster_path"] is not None
        assert result["final_poster_path"].endswith(".png")

    @pytest.mark.unit
    def test_missing_layout_raises(self, base_state):
        state = {**base_state, "image_path": "/tmp/x.png", "copywriting": {"title": "t"}}
        with pytest.raises(StateContractError, match="layout/image_path/copywriting 缺失"):
            n7_compose.run(state)

    @pytest.mark.unit
    def test_missing_image_path_raises(self, base_state):
        state = {**base_state, "copywriting": {"title": "t"}, "layout": {"title": {}}}
        with pytest.raises(StateContractError, match="layout/image_path/copywriting 缺失"):
            n7_compose.run(state)

    @pytest.mark.unit
    def test_bad_image_raises(self, base_state):
        state = {
            **base_state,
            "copywriting": {"title": "标题", "subtitle": "副标题", "body": "正文"},
            "image_path": "/tmp/nonexistent.png",
            "layout": {
                "title": {"x": 100, "y": 100, "size": 60},
                "subtitle": {"x": 100, "y": 200, "size": 40},
                "body": {"x": 100, "y": 300, "size": 30},
            },
        }
        with pytest.raises(Exception):
            n7_compose.run(state)