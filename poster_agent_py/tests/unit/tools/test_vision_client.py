import pytest
from tools.vision_client import vision_check
from errors import VisionError


class TestVisionCheck:
    @pytest.mark.unit
    def test_success_passed(self, mocker, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"fake_png")

        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = '{"passed": true, "reason": "ok"}'
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.vision_client._get_client", return_value=mock_client)

        result = vision_check(str(fake_img), "构图好")
        assert result["passed"] is True
        assert result["reason"] == "ok"

    @pytest.mark.unit
    def test_success_failed(self, mocker, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"fake_png")

        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = '{"passed": false, "reason": "颜色太杂"}'
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.vision_client._get_client", return_value=mock_client)

        result = vision_check(str(fake_img), "配色合理")
        assert result["passed"] is False
        assert result["reason"] == "颜色太杂"

    @pytest.mark.unit
    def test_file_not_found(self, mocker):
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mocker.MagicMock()
        mocker.patch("tools.vision_client._get_client", return_value=mock_client)

        with pytest.raises(VisionError):
            vision_check("/nonexistent/path.png", "criteria")

    @pytest.mark.unit
    def test_api_failure_raises(self, mocker, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"fake_png")

        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("api error")
        mocker.patch("tools.vision_client._get_client", return_value=mock_client)

        with pytest.raises(VisionError, match="vision check failed"):
            vision_check(str(fake_img), "criteria")

    @pytest.mark.unit
    def test_invalid_json_response(self, mocker, tmp_path):
        fake_img = tmp_path / "test.png"
        fake_img.write_bytes(b"fake_png")

        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = "not json"
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.vision_client._get_client", return_value=mock_client)

        with pytest.raises(VisionError):
            vision_check(str(fake_img), "criteria")