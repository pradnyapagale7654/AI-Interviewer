from app.services.llm import calculate_overall, validate_evaluation, GroqUnavailable

def test_weighted_score():
    scores = {
        "technical_or_role_knowledge": 8,
        "relevance_and_completeness": 7,
        "problem_solving_reasoning": 6,
        "clarity_and_structure": 9,
    }
    assert calculate_overall(scores) == 75.5

def test_evaluation_schema_clamps_scores():
    payload = {"category_scores": {
        "technical_or_role_knowledge": 12,
        "relevance_and_completeness": 4,
        "problem_solving_reasoning": -2,
        "clarity_and_structure": 8,
    }, "feedback": {"strengths": ["Clear"], "gaps": [], "practice_tips": ["Add evidence"], "evidence": []}}
    result = validate_evaluation(payload)
    assert result["category_scores"]["technical_or_role_knowledge"] == 10
    assert result["category_scores"]["problem_solving_reasoning"] == 0

def test_evaluation_requires_category_scores():
    try:
        validate_evaluation({"category_scores": {}, "feedback": {}})
        assert False
    except GroqUnavailable:
        assert True
