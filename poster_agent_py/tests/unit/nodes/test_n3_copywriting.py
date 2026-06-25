import pytest
from nodes import n3_copywriting
from errors import StateContractError, LLMError


class TestN3Copywriting:
    @pytest.mark.unit
    def test_happy_path(self, mocker, base_state):
        mocker.patch(
            "nodes.n3_copywriting.call_llm_json",
            return_value={
                "title": "领导力的边界",
                "subtitle": "萧山头马周三晚分享",
                "body": "欢迎参加本次关于领导力边界的深度分享与交流。",
            },
        )
        state = {**base_state, "topic": "领导力"}
        result = n3_copywriting.run(state)
        assert result["copywriting"]["title"] == "领导力的边界"
        assert result["copywriting"]["subtitle"] == "萧山头马周三晚分享"
        assert result["copywriting"]["body"] is not None

    @pytest.mark.unit
    def test_missing_topic_raises(self, base_state):
        with pytest.raises(StateContractError, match="topic 为空"):
            n3_copywriting.run(base_state)

    @pytest.mark.unit
    def test_missing_field_retries_then_raises(self, mocker, base_state):
        mocker.patch(
            "nodes.n3_copywriting.call_llm_json",
            return_value={"title": "only title"},
        )
        state = {**base_state, "topic": "领导力"}
        with pytest.raises(LLMError, match="缺少字段"):
            n3_copywriting.run(state)

    @pytest.mark.unit
    def test_llm_failure_raises(self, mocker, base_state):
        mocker.patch(
            "nodes.n3_copywriting.call_llm_json",
            side_effect=LLMError("api down"),
        )
        state = {**base_state, "topic": "领导力"}
        with pytest.raises(LLMError):
            n3_copywriting.run(state)