import json
import pytest
import history


class TestHistory:
    @pytest.mark.unit
    def test_save_one_creates_file(self, temp_history_file):
        history.save_one({"topic": "test"})
        assert temp_history_file.exists()
        with open(temp_history_file) as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["topic"] == "test"

    @pytest.mark.unit
    def test_save_one_adds_id_and_timestamp(self, temp_history_file):
        history.save_one({"topic": "test"})
        with open(temp_history_file) as f:
            data = json.load(f)
        assert "id" in data[0]
        assert len(data[0]["id"]) == 12
        assert "created_at" in data[0]

    @pytest.mark.unit
    def test_save_one_inserts_at_front(self, temp_history_file):
        history.save_one({"topic": "first"})
        history.save_one({"topic": "second"})
        data = history.load_all()
        assert data[0]["topic"] == "second"
        assert data[1]["topic"] == "first"

    @pytest.mark.unit
    def test_load_all_empty(self, tmp_path, monkeypatch):
        monkeypatch.setattr("history.HISTORY_FILE", str(tmp_path / "empty.json"))
        assert history.load_all() == []

    @pytest.mark.unit
    def test_search_empty(self, temp_history_file):
        assert history.search("") == []

    @pytest.mark.unit
    def test_search_by_keyword(self, temp_history_file):
        history.save_one({"topic": "领导力", "style": "商务"})
        history.save_one({"topic": "团建活动", "style": "活泼"})
        results = history.search("领导力")
        assert len(results) == 1
        assert results[0]["topic"] == "领导力"

    @pytest.mark.unit
    def test_search_case_insensitive(self, temp_history_file):
        history.save_one({"topic": "Leadership"})
        results = history.search("leadership")
        assert len(results) == 1

    @pytest.mark.unit
    def test_get_by_id_found(self, temp_history_file):
        history.save_one({"id": "abc123def456", "topic": "test"})
        record = history.get_by_id("abc123def456")
        assert record is not None
        assert record["topic"] == "test"

    @pytest.mark.unit
    def test_get_by_id_not_found(self, temp_history_file):
        history.save_one({"topic": "test"})
        record = history.get_by_id("nonexistent")
        assert record is None