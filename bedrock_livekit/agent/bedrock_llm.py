"""
Bedrock Agent LLM implementation for LiveKit integration.
"""

import asyncio
import logging
import uuid
from typing import Optional, Dict, Any, AsyncIterable
import boto3
from botocore.exceptions import ClientError, BotoCoreError

from ..config.bedrock_config import BedrockConfig
from ..config.exceptions import AgentInvocationError, SessionError
from .session_manager import BedrockSessionManager


class BedrockAgentLLM:
    """
    Custom LLM implementation that interfaces with AWS Bedrock Agent.
    
    This class provides the interface between LiveKit's agent framework
    and AWS Bedrock Agent for cooking guidance conversations.
    """
    
    def __init__(self, config: BedrockConfig):
        """
        Initialize the Bedrock Agent LLM.
        
        Args:
            config: BedrockConfig instance with validated configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize AWS Bedrock Agent Runtime client
        try:
            aws_config = config.get_aws_config()
            self.bedrock_agent_client = boto3.client(
                'bedrock-agent-runtime',
                **aws_config
            )
            self.logger.info("Bedrock Agent client initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize Bedrock Agent client: {e}")
            raise AgentInvocationError(f"Failed to initialize Bedrock Agent client: {e}")
        
        # Agent configuration
        self.agent_config = config.get_agent_config()
        self.session_config = config.get_session_config()
        
        # Session management
        self.session_manager = BedrockSessionManager(
            default_timeout=self.session_config["timeout"]
        )
        self.current_session_id: Optional[str] = None
        
        # Circuit breaker for service issues
        self.consecutive_failures = 0
        self.max_consecutive_failures = 3
        self.circuit_breaker_timeout = 60  # seconds
        
    async def agenerate(self, prompt: str, **kwargs) -> str:
        """
        Generate a response using the Bedrock Agent.
        
        This method is called by LiveKit's agent framework to get LLM responses.
        
        Args:
            prompt: The input text/prompt from the user
            **kwargs: Additional parameters (unused but kept for interface compatibility)
            
        Returns:
            str: The agent's response text
            
        Raises:
            AgentInvocationError: If agent invocation fails
        """
        try:
            # Ensure we have an active session
            if not self.current_session_id or not self.session_manager.is_session_active(self.current_session_id):
                await self.session_manager.start()  # Ensure session manager is running
                self.current_session_id = await self.session_manager.create_session()
                self.logger.info(f"Created new session: {self.current_session_id}")
            else:
                # Update activity for existing session
                self.session_manager.update_session_activity(self.current_session_id)
            
            # Invoke the Bedrock Agent
            response = await self._invoke_agent(self.current_session_id, prompt)
            
            self.logger.info(f"Agent response generated for session {self.current_session_id}")
            return response
            
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            return self._handle_agent_error(e)
    
    async def _invoke_agent(self, session_id: str, input_text: str) -> str:
        """
        Invoke the Bedrock Agent with retry logic.
        
        Args:
            session_id: The session ID for the conversation
            input_text: The user's input text
            
        Returns:
            str: The agent's response text
            
        Raises:
            AgentInvocationError: If all retry attempts fail
        """
        retry_attempts = self.session_config["retry_attempts"]
        retry_delay = self.session_config["retry_delay"]
        
        for attempt in range(retry_attempts + 1):
            try:
                # Prepare the request
                request = {
                    'agentId': self.agent_config["agent_id"],
                    'agentAliasId': self.agent_config["agent_alias_id"],
                    'sessionId': session_id,
                    'inputText': input_text
                }
                
                self.logger.debug(f"Invoking agent (attempt {attempt + 1}): {request}")
                
                # Make the API call
                response = self.bedrock_agent_client.invoke_agent(**request)
                
                # Process the response
                response_text = self._process_agent_response(response)
                
                if response_text:
                    # Reset failure counter on success
                    self.consecutive_failures = 0
                    return response_text
                else:
                    raise AgentInvocationError("Agent returned empty response")
                    
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', 'Unknown')
                error_message = e.response.get('Error', {}).get('Message', str(e))
                
                self.logger.warning(
                    f"Agent invocation failed (attempt {attempt + 1}): "
                    f"{error_code} - {error_message}"
                )
                
                # Don't retry on authentication errors
                if error_code in ['UnauthorizedOperation', 'AccessDenied', 'InvalidUserPoolConfiguration']:
                    raise AgentInvocationError(f"Authentication error: {error_message}")
                
                # Handle specific Bedrock service errors with longer delays
                if error_code in ['internalServerException', 'ServiceUnavailableException', 'ThrottlingException']:
                    if attempt < retry_attempts:
                        # Longer delay for service issues
                        delay = retry_delay * (3 ** attempt)  # More aggressive backoff for service issues
                        self.logger.info(f"Bedrock service issue detected, waiting {delay}s before retry...")
                        await asyncio.sleep(delay)
                        continue
                
                # Retry on other errors if we have attempts left
                if attempt < retry_attempts:
                    await asyncio.sleep(retry_delay * (2 ** attempt))  # Exponential backoff
                    continue
                else:
                    raise AgentInvocationError(f"Agent invocation failed after {retry_attempts + 1} attempts: {error_message}")
                    
            except BotoCoreError as e:
                self.logger.warning(f"Network error (attempt {attempt + 1}): {e}")
                
                if attempt < retry_attempts:
                    await asyncio.sleep(retry_delay * (2 ** attempt))
                    continue
                else:
                    raise AgentInvocationError(f"Network error after {retry_attempts + 1} attempts: {e}")
                    
            except Exception as e:
                self.logger.error(f"Unexpected error during agent invocation: {e}")
                raise AgentInvocationError(f"Unexpected error: {e}")
    
    def _process_agent_response(self, response: Dict[str, Any]) -> str:
        """
        Process the raw agent response and extract the text.
        
        Args:
            response: Raw response from Bedrock Agent
            
        Returns:
            str: Processed response text
        """
        try:
            # The response contains an EventStream
            completion = ""
            
            if 'completion' in response:
                event_stream = response['completion']
                
                for event in event_stream:
                    if 'chunk' in event:
                        chunk = event['chunk']
                        if 'bytes' in chunk:
                            completion += chunk['bytes'].decode('utf-8')
            
            if not completion.strip():
                self.logger.warning("Agent returned empty completion")
                return "I apologize, but I couldn't process your request right now. Please try again."
            
            return completion.strip()
            
        except Exception as e:
            self.logger.error(f"Error processing agent response: {e}")
            return "I encountered an error processing the response. Please try again."
    
    def _handle_agent_error(self, error: Exception) -> str:
        """
        Handle agent errors and return appropriate fallback responses.
        
        Args:
            error: The exception that occurred
            
        Returns:
            str: User-friendly error message
        """
        self.consecutive_failures += 1
        
        if isinstance(error, AgentInvocationError):
            error_msg = str(error).lower()
            if "internalserverexception" in error_msg or "service unavailable" in error_msg:
                return "The cooking assistant service is temporarily unavailable. AWS Bedrock is experiencing issues. Please try again in a few minutes."
            elif "throttling" in error_msg:
                return "The service is currently busy. Please wait a moment and try again."
            else:
                return "I'm having trouble connecting to the cooking assistant right now. Please try again in a moment."
        elif isinstance(error, SessionError):
            # Reset session on session errors
            self.current_session_id = None
            return "Let me restart our conversation. Please repeat your question."
        else:
            return "I encountered an unexpected error. Please try asking your question again."
    
    def _generate_session_id(self) -> str:
        """
        Generate a unique session ID.
        
        Returns:
            str: Unique session identifier
        """
        return f"cooking-session-{uuid.uuid4().hex[:12]}"
    
    async def reset_session(self) -> None:
        """Reset the current session, forcing creation of a new one."""
        old_session = self.current_session_id
        if old_session:
            await self.session_manager.end_session(old_session)
        self.current_session_id = None
        self.logger.info(f"Session reset: {old_session} -> None")
    
    def get_current_session_id(self) -> Optional[str]:
        """Get the current session ID."""
        return self.current_session_id
    
    async def cleanup(self) -> None:
        """Clean up resources when shutting down."""
        if self.current_session_id:
            await self.session_manager.end_session(self.current_session_id)
        await self.session_manager.stop()
        self.logger.info("BedrockAgentLLM cleanup completed")


