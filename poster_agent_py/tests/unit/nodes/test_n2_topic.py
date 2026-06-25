import pytest
from nodes import n2_topic
from errors import StateContractError, LLMError


class TestN2Topic:
    @pytest.mark.unit
    def test_happy_path(self, mocker, base_state):
        mocker.patch(
            "nodes.n2_topic.call_llm_json",
            return_value={"topic": "领导力的边界", "style": "商务简约"},
        )
        state = {**base_state, "parsed_input": {"scene": "meeting"}}
        result = n2_topic.run(state)
        assert result["topic"] == "领导力的边界"
        assert result["style"] == "商务简约"
        assert len(result["topic"]) <= 30

    @pytest.mark.unit
    def test_missing_parsed_input_raises(self, base_state):
        with pytest.raises((StateContractError, KeyError)):
            n2_topic.run(base_state)

    @pytest.mark.unit
    def test_llm_failure_raises(self, mocker, base_state):
        mocker.patch(
            "nodes.n2_topic.call_llm_json",
            side_effect=LLMError("api down"),
        )
        state = {**base_state, "parsed_input": {"scene": "meeting"}}
        with pytest.raises(LLMError):
            n2_topic.run(state)

    @pytest.mark.unit
    def test_topic_truncated(self, mocker, base_state):
        mocker.patch(
            "nodes.n2_topic.call_llm_json",
            return_value={"topic": "x" * 50, "style": "x"},
        )
        state = {**base_state, "parsed_input": {"scene": "x"}}
        result = n2_topic.run(state)
        assert len(result["topic"]) <= 30