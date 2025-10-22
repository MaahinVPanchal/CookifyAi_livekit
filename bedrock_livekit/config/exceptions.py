"""
Custom exceptions for Bedrock LiveKit integration.
"""


class BedrockConfigError(Exception):
    """Base exception for configuration-related errors."""
    pass


class MissingCredentialsError(BedrockConfigError):
    """Raised when required AWS credentials are missing."""
    pass


class InvalidConfigurationError(BedrockConfigError):
    """Raised when configuration values are invalid."""
    pass


class BedrockAgentError(Exception):
    """Base exception for Bedrock Agent-related errors."""
    pass


class AgentInvocationError(BedrockAgentError):
    """Raised when agent invocation fails."""
    pass


class SessionError(BedrockAgentError):
    """Raised when session management fails."""
    pass