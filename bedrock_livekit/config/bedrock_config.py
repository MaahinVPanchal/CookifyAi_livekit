"""
Configuration management for Bedrock LiveKit integration.
"""

import os
import logging
from typing import Dict, Optional
from dotenv import load_dotenv
from .exceptions import MissingCredentialsError, InvalidConfigurationError


class BedrockConfig:
    """Configuration manager for AWS Bedrock Agent and LiveKit integration."""
    
    def __init__(self, env_file: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            env_file: Optional path to .env file. If None, uses default .env
        """
        # Load environment variables
        if env_file:
            load_dotenv(env_file)
        else:
            load_dotenv()
        
        # AWS Configuration
        self.aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
        self.aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
        self.aws_region = os.getenv("AWS_REGION", "us-east-1")
        
        # Bedrock Agent Configuration
        self.bedrock_agent_id = os.getenv("BEDROCK_AGENT_ID", "ERPMYYP4DB")
        self.bedrock_agent_arn = os.getenv(
            "BEDROCK_AGENT_ARN", 
            "arn:aws:bedrock:us-east-1:717279715087:agent/ERPMYYP4DB"
        )
        self.bedrock_agent_alias_id = os.getenv("BEDROCK_AGENT_ALIAS_ID", "TSTALIASID")
        
        # Session Configuration
        self.session_timeout = int(os.getenv("SESSION_TIMEOUT", "600"))
        self.retry_attempts = int(os.getenv("RETRY_ATTEMPTS", "3"))
        self.retry_delay = float(os.getenv("RETRY_DELAY", "1.0"))
    
    def validate_credentials(self) -> bool:
        """
        Validate that all required AWS credentials are present.
        
        Returns:
            bool: True if all required credentials are present
            
        Raises:
            MissingCredentialsError: If required credentials are missing
        """
        required_vars = [
            ("AWS_ACCESS_KEY_ID", self.aws_access_key_id),
            ("AWS_SECRET_ACCESS_KEY", self.aws_secret_access_key),
            ("AWS_REGION", self.aws_region)
        ]
        
        missing_vars = []
        for var_name, var_value in required_vars:
            if not var_value or not var_value.strip():
                missing_vars.append(var_name)
        
        if missing_vars:
            error_msg = (
                f"Missing required environment variables: {', '.join(missing_vars)}. "
                f"Please ensure these are set in your .env file or environment."
            )
            logging.error(f"Configuration validation failed: {error_msg}")
            raise MissingCredentialsError(error_msg)
        
        return True
    
    def validate_agent_config(self) -> bool:
        """
        Validate Bedrock Agent configuration.
        
        Returns:
            bool: True if agent configuration is valid
            
        Raises:
            InvalidConfigurationError: If agent configuration is invalid
        """
        if not self.bedrock_agent_id or not self.bedrock_agent_id.strip():
            raise InvalidConfigurationError("Bedrock Agent ID cannot be empty")
        
        if not self.bedrock_agent_arn or not self.bedrock_agent_arn.strip():
            raise InvalidConfigurationError("Bedrock Agent ARN cannot be empty")
        
        # Validate ARN format
        if not self.bedrock_agent_arn.startswith("arn:aws:bedrock:"):
            raise InvalidConfigurationError(
                f"Invalid Bedrock Agent ARN format: {self.bedrock_agent_arn}"
            )
        
        # Validate session timeout
        if self.session_timeout <= 0:
            raise InvalidConfigurationError(
                f"Session timeout must be positive, got: {self.session_timeout}"
            )
        
        # Validate retry configuration
        if self.retry_attempts < 0:
            raise InvalidConfigurationError(
                f"Retry attempts must be non-negative, got: {self.retry_attempts}"
            )
        
        if self.retry_delay < 0:
            raise InvalidConfigurationError(
                f"Retry delay must be non-negative, got: {self.retry_delay}"
            )
        
        return True
    
    def validate_all(self) -> bool:
        """
        Validate all configuration settings.
        
        Returns:
            bool: True if all configuration is valid
            
        Raises:
            MissingCredentialsError: If required credentials are missing
            InvalidConfigurationError: If configuration values are invalid
        """
        self.validate_credentials()
        self.validate_agent_config()
        logging.info("Configuration validation successful")
        return True
    
    def get_agent_config(self) -> Dict[str, str]:
        """
        Get Bedrock Agent configuration as a dictionary.
        
        Returns:
            Dict containing agent configuration
        """
        return {
            "agent_id": self.bedrock_agent_id,
            "agent_arn": self.bedrock_agent_arn,
            "agent_alias_id": self.bedrock_agent_alias_id,
            "region": self.aws_region
        }
    
    def get_aws_config(self) -> Dict[str, str]:
        """
        Get AWS configuration as a dictionary.
        
        Returns:
            Dict containing AWS configuration
        """
        return {
            "aws_access_key_id": self.aws_access_key_id,
            "aws_secret_access_key": self.aws_secret_access_key,
            "region_name": self.aws_region
        }
    
    def get_session_config(self) -> Dict[str, int]:
        """
        Get session configuration as a dictionary.
        
        Returns:
            Dict containing session configuration
        """
        return {
            "timeout": self.session_timeout,
            "retry_attempts": self.retry_attempts,
            "retry_delay": self.retry_delay
        }