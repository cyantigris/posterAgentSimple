import pytest
from nodes import n1_input
from errors import StateContractError, LLMError


class TestN1Input:
    @pytest.mark.unit
    def test_happy_path(self, mock_node_llm_json, base_state):
        result = n1_input.run(base_state)
        assert result["parsed_input"]["scene"] == "meeting"
        assert result["parsed_input"]["audience"] == "club"
        assert "logs" in result
        assert len(result["logs"]) == 1

    @pytest.mark.unit
    def test_empty_input_raises(self):
        with pytest.raises(StateContractError, match="user_input 为空"):
            n1_input.run({"logs": []})

    @pytest.mark.unit
    def test_llm_failure_raises(self, mocker, base_state):
        mocker.patch("nodes.n1_input.call_llm_json", side_effect=LLMError("api down"))
        with pytest.raises(LLMError):
            n1_input.run(base_state)

    @pytest.mark.unit
    def test_partial_parsed_input(self, mocker, base_state):
        mocker.patch(
            "nodes.n1_input.call_llm_json",
            return_value={"scene": "event"},
        )
        result = n1_input.run(base_state)
        assert result["parsed_input"]["scene"] == "event"
        assert "audience" not in result["parsed_input"]