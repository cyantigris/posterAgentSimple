import pytest
from tools.image_api import generate_image
from errors import ImageGenError


class TestGenerateImage:
    @pytest.mark.unit
    def test_success(self, mocker, tmp_path):
        mock_resp = mocker.MagicMock()
        mock_resp.data[0].url = "https://example.com/img.png"
        mock_client = mocker.MagicMock()
        mock_client.images.generate.return_value = mock_resp
        mocker.patch("tools.image_api._get_client", return_value=mock_client)

        mock_get = mocker.patch("tools.image_api.requests.get")
        mock_get.return_value.content = b"fake_png_bytes"
        mock_get.return_value.raise_for_status.return_value = None

        mocker.patch("tools.image_api.Config.OUTPUT_DIR", str(tmp_path))

        url, path = generate_image("test prompt", "minimal")
        assert url == "https://example.com/img.png"
        assert path.startswith(str(tmp_path))
        assert path.endswith(".png")

    @pytest.mark.unit
    def test_failure_after_retry(self, mocker):
        mock_client = mocker.MagicMock()
        mock_client.images.generate.side_effect = Exception("api error")
        mocker.patch("tools.image_api._get_client", return_value=mock_client)

        with pytest.raises(ImageGenError, match="image gen failed after 2 retries"):
            generate_image("test", "style")