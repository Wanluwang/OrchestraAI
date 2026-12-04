from src.classifier.query_classifier import QueryType
from src.router.models import Capability


QUERY_CAPABILITY_MAP = {
    QueryType.CODE_GENERATION: Capability.CODE,
    QueryType.CODE_ANALYSIS: Capability.CODE,
    QueryType.ANALYSIS: Capability.ANALYSIS,
    QueryType.SUMMARIZATION: Capability.SUMMARIZATION,
    QueryType.CREATIVE_WRITING: Capability.CREATIVE_WRITING,
    QueryType.GENERAL: Capability.GENERAL,
}