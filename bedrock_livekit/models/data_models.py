"""
Data models for Bedrock LiveKit integration.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class AgentRequest:
    """Request model for agent interactions."""
    session_id: str
    input_text: str
    timestamp: datetime
    user_id: Optional[str] = None
    
    @classmethod
    def create(cls, session_id: str, input_text: str, user_id: Optional[str] = None) -> 'AgentRequest':
        """Create a new agent request with current timestamp."""
        return cls(
            session_id=session_id,
            input_text=input_text,
            timestamp=datetime.now(),
            user_id=user_id
        )


@dataclass
class AgentResponse:
    """Response model for agent interactions."""
    response_text: str
    session_id: str
    timestamp: datetime
    confidence_score: Optional[float] = None
    error: Optional[str] = None
    
    @classmethod
    def create(cls, response_text: str, session_id: str, 
               confidence_score: Optional[float] = None, 
               error: Optional[str] = None) -> 'AgentResponse':
        """Create a new agent response with current timestamp."""
        return cls(
            response_text=response_text,
            session_id=session_id,
            timestamp=datetime.now(),
            confidence_score=confidence_score,
            error=error
        )


@dataclass
class BedrockAgentConfig:
    """Configuration model for Bedrock Agent settings."""
    agent_id: str
    agent_arn: str
    region: str
    session_timeout: int
    retry_attempts: int = 3
    retry_delay: float = 1.0
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if self.session_timeout <= 0:
            raise ValueError("Session timeout must be positive")
        if self.retry_attempts < 0:
            raise ValueError("Retry attempts must be non-negative")
        if self.retry_delay < 0:
            raise ValueError("Retry delay must be non-negative")


@dataclass
class SessionMetrics:
    """Metrics for session monitoring."""
    session_id: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_response_time: float
    session_duration: float
    
    @property
    def success_rate(self) -> float:
        """Calculate the success rate as a percentage."""
        if self.total_requests == 0:
            return 0.0
        return (self.successful_requests / self.total_requests) * 100.0
    
    @property
    def failure_rate(self) -> float:
        """Calculate the failure rate as a percentage."""
        return 100.0 - self.success_rate