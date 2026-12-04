class QueryServiceError(Exception):
    """Base exception for query service errors."""


class NoAvailableModelsError(QueryServiceError):
    pass


class ProviderConfigurationError(QueryServiceError):
    pass


class ProviderUnavailableError(QueryServiceError):
    pass