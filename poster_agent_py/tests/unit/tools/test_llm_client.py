import pytest
from tools.llm_client import call_llm, call_llm_json
from errors import LLMError


class TestCallLlm:
    @pytest.mark.unit
    def test_call_llm_success(self, mocker):
        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = "  hello world  "
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.llm_client._get_client", return_value=mock_client)
        result = call_llm("sys", "user")
        assert result == "hello world"

    @pytest.mark.unit
    def test_call_llm_failure_raises(self, mocker):
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.side_effect = Exception("api error")
        mocker.patch("tools.llm_client._get_client", return_value=mock_client)
        with pytest.raises(LLMError, match="LLM call failed"):
            call_llm("sys", "user")


class TestCallLlmJson:
    @pytest.mark.unit
    def test_json_success(self, mocker):
        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = '{"key": "value"}'
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.llm_client._get_client", return_value=mock_client)
        result = call_llm_json("sys", "user")
        assert result == {"key": "value"}

    @pytest.mark.unit
    def test_json_with_extra_text(self, mocker):
        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = '这里是一些文字{"a":1}更多文字'
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.llm_client._get_client", return_value=mock_client)
        result = call_llm_json("sys", "user")
        assert result == {"a": 1}

    @pytest.mark.unit
    def test_json_failure_raises(self, mocker):
        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = "not json at all"
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.llm_client._get_client", return_value=mock_client)
        with pytest.raises(LLMError, match="LLM JSON parse failed"):
            call_llm_json("sys", "user")

    @pytest.mark.unit
    def test_empty_response_raises(self, mocker):
        mock_resp = mocker.MagicMock()
        mock_resp.choices[0].message.content = ""
        mock_client = mocker.MagicMock()
        mock_client.chat.completions.create.return_value = mock_resp
        mocker.patch("tools.llm_client._get_client", return_value=mock_client)
        with pytest.raises(LLMError):
            call_llm_json("sys", "user")