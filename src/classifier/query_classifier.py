
import re
from enum import Enum
from dataclasses import dataclass


class QueryType(str, Enum):
    CODE_GENERATION = "CODE_GENERATION"
    CODE_ANALYSIS = "CODE_ANALYSIS"
    ANALYSIS = "ANALYSIS"
    SUMMARIZATION = "SUMMARIZATION"
    CREATIVE_WRITING = "CREATIVE_WRITING"
    GENERAL = "GENERAL"


@dataclass
class ClassificationResult:
    """Classification result data class"""
    query_type: QueryType
    confidence: float
    keywords: list[str]


class QueryClassifier:
    """Query classifier using regex pattern matching"""

    PATTERNS = {
        QueryType.CODE_GENERATION: [
            r"\b(write|create|implement|generate|build)\b.*\b(code|function|class|script)\b",
            r"\b(debug|fix|refactor)\b.*\b(code|function|script|bug)\b",
        ],

        QueryType.CODE_ANALYSIS: [
            r"\b(explain|review|analyze|debug|optimize|inspect)\b.*\b(code|function|class)\b",
        ],

        QueryType.ANALYSIS: [
            r"\b(analyze|compare|evaluate|research|study|investigate)\b",
        ],

        QueryType.SUMMARIZATION: [
            r"\b(summary|summarize|paraphrase|translate|condense)\b",
        ],

        QueryType.CREATIVE_WRITING: [
            r"\b(write|create|compose)\b.*\b(story|article|blog|poem|essay)\b",
            r"\b(brainstorm|storytelling|creative writing)\b",
        ],
    }

    def classify(self, query: str) -> ClassificationResult:
        """Classify the user query."""

        if not isinstance(query, str):
            raise TypeError("Query must be a string.")

        query_lower = query.strip().lower()

        if not query_lower:
            return ClassificationResult(
                query_type=QueryType.GENERAL,
                confidence=0.5,
                keywords=[]
            )

        scores = {}
        matched_keywords = {}

        for qtype, patterns in self.PATTERNS.items():
            keywords = set()

            for pattern in patterns:
                matches = re.findall(pattern, query_lower)

                if matches:
                    for match in matches:
                        if isinstance(match, tuple):
                            keywords.update(
                                word for word in match if word
                            )
                        else:
                            keywords.add(match)

            if keywords:
                scores[qtype] = len(keywords)
                matched_keywords[qtype] = sorted(keywords)

        if not scores:
            return ClassificationResult(
                query_type=QueryType.GENERAL,
                confidence=0.5,
                keywords=[]
            )

        best_type = max(scores, key=scores.get)

        # Heuristic confidence based on the winning score
        confidence = min(0.6 + scores[best_type] * 0.1, 0.95)

        return ClassificationResult(
            query_type=best_type,
            confidence=round(confidence, 2),
            keywords=matched_keywords[best_type]
        )
