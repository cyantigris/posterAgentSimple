import pytest
from nodes import n8_output


class TestN8Output:
    @pytest.mark.unit
    def test_happy_path(self, base_state, temp_history_file):
        state = {
            **base_state,
            "topic": "领导力",
            "style": "商务简约",
            "copywriting": {"title": "t", "subtitle": "s", "body": "b"},
            "image_path": "/tmp/test.png",
            "final_poster_path": "/tmp/final.png",
            "qa_passed": True,
            "qa_retry_count": 2,
            "logs": ["N1 done", "N2 done"],
        }
        result = n8_output.run(state)
        assert result["result"]["success"] is True
        assert result["result"]["final_poster_path"] == "/tmp/final.png"
        assert result["result"]["qa_passed"] is True
        assert len(result["logs"]) == 3  # 原有2条+N8追加1条

    @pytest.mark.unit
    def test_history_saved(self, base_state, temp_history_file):
        state = {
            **base_state,
            "topic": "测试",
            "style": "简约",
            "copywriting": {"title": "t", "subtitle": "s", "body": "b"},
            "final_poster_path": "/tmp/final.png",
            "qa_passed": True,
            "qa_retry_count": 1,
            "logs": [],
        }
        n8_output.run(state)
        import json
        with open(temp_history_file) as f:
            records = json.load(f)
        assert len(records) == 1
        assert records[0]["topic"] == "测试"

    @pytest.mark.unit
    def test_no_crash_on_missing_fields(self, base_state):
        state = {
            **base_state,
            "logs": [],
        }
        result = n8_output.run(state)
        assert result["result"]["success"] is not None