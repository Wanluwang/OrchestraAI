import pytest

from src.classifier.query_classifier import QueryClassifier, QueryType


@pytest.fixture
def classifier():
    return QueryClassifier()


@pytest.mark.parametrize(
    "query, expected_type",
    [
        (
            "Implement a Python function to calculate factorial",
            QueryType.CODE_GENERATION,
        ),
        (
            "Explain this Python code",
            QueryType.CODE_ANALYSIS,
        ),
        (
            "Analyze the differences between PostgreSQL and MongoDB",
            QueryType.ANALYSIS,
        ),
        (
            "Summarize this article",
            QueryType.SUMMARIZATION,
        ),
        (
            "Write a short story about a robot",
            QueryType.CREATIVE_WRITING,
        ),
        (
            "What is the weather today?",
            QueryType.GENERAL,
        ),
    ],
)
def test_classify_query_type(classifier, query, expected_type):
    result = classifier.classify(query)

    assert result.query_type == expected_type


def test_empty_query_returns_general(classifier):
    result = classifier.classify("")

    assert result.query_type == QueryType.GENERAL


def test_whitespace_query_returns_general(classifier):
    result = classifier.classify("   ")

    assert result.query_type == QueryType.GENERAL


def test_confidence_is_between_zero_and_one(classifier):
    result = classifier.classify("Implement a Python function")

    assert 0.0 <= result.confidence <= 1.0


def test_keywords_are_actual_matched_words(classifier):
    result = classifier.classify("Implement a Python function")

    assert "implement" in result.keywords
    assert "function" in result.keywords
    
def test_python_alone_is_not_code_generation(classifier):
    result = classifier.classify("What is Python?")

    assert result.query_type == QueryType.GENERAL


def test_code_analysis_has_priority_over_analysis(classifier):
    result = classifier.classify("Analyze this Python code")

    assert result.query_type == QueryType.CODE_ANALYSIS


def test_code_generation_vs_creative_writing(classifier):
    result = classifier.classify("Write a Python function")

    assert result.query_type == QueryType.CODE_GENERATION


def test_creative_writing(classifier):
    result = classifier.classify("Write a story about AI")

    assert result.query_type == QueryType.CREATIVE_WRITING
    
def test_code_analysis_has_priority_over_analysis(classifier):
    result = classifier.classify("Analyze this Python code")

    assert result.query_type == QueryType.CODE_ANALYSIS


def test_general_analysis(classifier):
    result = classifier.classify("Analyze the market trends")

    assert result.query_type == QueryType.ANALYSIS
    
def test_mixed_code_generation_and_analysis(classifier):
    result = classifier.classify(
        "Write a Python function and explain how it works"
    )

    assert result.query_type == QueryType.CODE_GENERATION
    
def test_confidence_is_not_zero_for_matched_query(classifier):
    result = classifier.classify("Implement a Python function")

    assert result.confidence > 0.0


def test_keywords_contain_actual_matched_words(classifier):
    result = classifier.classify("Implement a Python function")

    assert "implement" in result.keywords
    assert "function" in result.keywords
    
