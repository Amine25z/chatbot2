import json
from pathlib import Path
from unittest.mock import patch

from Model.KnowledgeBase import KnowledgeBase
from Service.AnswerGenerator import AnswerGenerator
from Service.AnswerService import AnswerService


def test_fertilizer_question_requests_missing_crop():
    answer = AnswerGenerator.clarify("What fertilizer should I use?")
    assert answer == "Which crop are you growing? Please provide its name."


def test_fertilizer_question_requests_missing_soil():
    answer = AnswerGenerator.clarify("What fertilizer should I use for rice?")
    assert answer is not None
    assert "soil" in answer.lower()


def test_answer_generator_combines_results():
    answer = AnswerGenerator.generate([
        {"text": "Use Urea for maize.", "metadata": {"type": "fertilizer"}},
        {"text": "Use DAP for maize.", "metadata": {"type": "fertilizer"}},
    ])
    assert "Based on the available fertilizer records:" in answer
    assert "Use Urea for maize." in answer
    assert "Use DAP for maize." in answer


def test_knowledge_answer_is_not_rejected_by_manual_threshold():
    results = [{"text": "Use Urea for maize.", "score": 0.60, "metadata": {}}]
    with patch.object(AnswerGenerator, "clarify", return_value=None), \
         patch.object(KnowledgeBase, "search", return_value=results), \
         patch.object(AnswerService, "MANUAL_THRESHOLD", 0.75), \
         patch("Service.AnswerService.MetaEmbed.load", return_value=[]), \
         patch("Service.AnswerService.text_to_vector", return_value=[1.0]):
        assert AnswerService.get_answer("fertilizer for maize sandy soil") is not None


def test_manual_answer_falls_back_when_knowledge_has_no_match():
    manual = type("Manual", (), {
        "question_embedding": [1.0],
        "answer": "Use compost.",
    })()
    with patch.object(AnswerGenerator, "clarify", return_value=None), \
         patch.object(KnowledgeBase, "search", return_value=[]), \
         patch("Service.AnswerService.MetaEmbed.load", return_value=[manual]), \
         patch("Service.AnswerService.text_to_vector", return_value=[1.0]):
        assert AnswerService.get_answer("fertilizer for maize sandy soil") == "Use compost."


def test_build_normalizes_aliases_and_skips_missing_values(tmp_path):
    dataset = tmp_path / "records.json"
    dataset.write_text(json.dumps([
        {
            "text": "pepper__bell has healthy leaves.",
            "metadata": {"type": "crop", "crop": "pepper__bell"},
        },
        {
            "text": "soil has nan texture.",
            "metadata": {"type": "soil"},
        },
    ]), encoding="utf-8")

    with patch("Model.KnowledgeBase.texts_to_vectors", return_value=[[1.0, 0.0]]):
        original_dir = KnowledgeBase.DB_DIR
        original_index = KnowledgeBase.INDEX_FILE
        original_records = KnowledgeBase.RECORDS_FILE
        try:
            KnowledgeBase.DB_DIR = tmp_path
            KnowledgeBase.INDEX_FILE = tmp_path / "index.npz"
            KnowledgeBase.RECORDS_FILE = tmp_path / "records.json"
            assert KnowledgeBase.build([Path(dataset)]) == 1
            saved = json.loads(KnowledgeBase.RECORDS_FILE.read_text(encoding="utf-8"))
            assert saved[0]["metadata"]["crop"] == "pepper bell"
            assert "pepper bell" in saved[0]["text"]
        finally:
            KnowledgeBase.DB_DIR = original_dir
            KnowledgeBase.INDEX_FILE = original_index
            KnowledgeBase.RECORDS_FILE = original_records
