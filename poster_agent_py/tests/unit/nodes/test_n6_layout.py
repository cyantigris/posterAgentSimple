import pytest
from nodes import n6_layout
from errors import StateContractError


class TestN6Layout:
    @pytest.mark.unit
    def test_happy_path(self, base_state, tmp_path):
        fake_img = tmp_path / "bg.png"
        from PIL import Image
        Image.new("RGB", (1024, 1024), "white").save(fake_img)
        state = {
            **base_state,
            "copywriting": {"title": "标题", "subtitle": "副标题", "body": "正文内容"},
            "image_path": str(fake_img),
        }
        result = n6_layout.run(state)
        layout = result["layout"]
        assert "title" in layout
        assert "subtitle" in layout
        assert "body" in layout
        for key in ("title", "subtitle", "body"):
            assert "x" in layout[key]
            assert "y" in layout[key]
            assert "size" in layout[key]

    @pytest.mark.unit
    def test_missing_copywriting_raises(self, base_state):
        state = {**base_state, "image_path": "/tmp/x.png"}
        with pytest.raises(StateContractError, match="copywriting 或 image_path 缺失"):
            n6_layout.run(state)

    @pytest.mark.unit
    def test_missing_image_path_raises(self, base_state):
        state = {**base_state, "copywriting": {"title": "t"}}
        with pytest.raises(StateContractError, match="copywriting 或 image_path 缺失"):
            n6_layout.run(state)

    @pytest.mark.unit
    def test_fallback_on_bad_image(self, mocker, base_state):
        mocker.patch("nodes.n6_layout.Image.open", side_effect=Exception("bad file"))
        state = {
            **base_state,
            "copywriting": {"title": "标题", "subtitle": "副标题", "body": "正文"},
            "image_path": "/tmp/nonexistent.png",
        }
        result = n6_layout.run(state)
        # Should still produce a layout using defaults
        assert "layout" in result