"""
Main agent application for Bedrock LiveKit integration.

This application creates a LiveKit agent that uses AWS Bedrock Agent
for cooking guidance conversations with voice interaction capabilities.
"""

import asyncio
import logging
import signal
import sys
from typing import Optional

from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli
from livekit.plugins import aws
from livekit import rtc

from bedrock_livekit.config.bedrock_config import BedrockConfig
from bedrock_livekit.config.exceptions import MissingCredentialsError, InvalidConfigurationError
from bedrock_livekit.agent.bedrock_llm import BedrockAgentLLM


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BedrockCookingAgent:
    """Main cooking agent using Bedrock Agent and LiveKit."""
    
    def __init__(self):
        self.config: Optional[BedrockConfig] = None
        self.bedrock_llm: Optional[BedrockAgentLLM] = None
        self.is_running = False
    
    async def initialize(self) -> None:
        """Initialize the agent with configuration and services."""
        try:
            # Load and validate configuration
            self.config = BedrockConfig()
            self.config.validate_all()
            logger.info("Configuration loaded and validated successfully")
            
            # Initialize Bedrock LLM
            self.bedrock_llm = BedrockAgentLLM(self.config)
            logger.info("Bedrock Agent LLM initialized successfully")
            
            self.is_running = True
            
        except MissingCredentialsError as e:
            logger.error(f"Missing AWS credentials: {e}")
            raise
        except InvalidConfigurationError as e:
            logger.error(f"Invalid configuration: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to initialize agent: {e}")
            raise
    
    async def cleanup(self) -> None:
        """Clean up resources."""
        self.is_running = False
        if self.bedrock_llm:
            await self.bedrock_llm.cleanup()
        logger.info("Agent cleanup completed")


# Global agent instance
cooking_agent = BedrockCookingAgent()


async def entrypoint(ctx: JobContext) -> None:
    """
    Main entrypoint for the LiveKit agent.
    
    This function is called when a new participant joins the room.
    """
    try:
        # Initialize agent if not already done
        if not cooking_agent.is_running:
            await cooking_agent.initialize()
        
        logger.info(f"Starting cooking agent for room: {ctx.room.name}")
        
        # Wait for participant to connect
        await ctx.wait_for_participant()
        
        # Create STT and TTS instances (they use AWS credentials from environment)
        stt = aws.STT(language="en-US")
        
        tts = aws.TTS(
            voice="Ruth",
            speech_engine="generative",
            language="en-US"
        )
        
        logger.info("Cooking agent session started successfully")
        
        # Simple message handler for now
        @ctx.room.on("track_published")
        def on_track_published(publication: rtc.RemoteTrackPublication, participant: rtc.RemoteParticipant):
            logger.info(f"Track published: {publication.sid}")
        
        # Keep the connection alive
        while True:
            await asyncio.sleep(1)
        
    except Exception as e:
        logger.error(f"Error in agent entrypoint: {e}")
        raise


async def shutdown_handler() -> None:
    """Handle graceful shutdown."""
    logger.info("Shutting down cooking agent...")
    await cooking_agent.cleanup()


def main() -> None:
    """Main function to start the agent."""
    # Set up signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        logger.info(f"Received signal {signum}, initiating shutdown...")
        asyncio.create_task(shutdown_handler())
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Start the LiveKit agent
        cli.run_app(
            WorkerOptions(
                entrypoint_fnc=entrypoint,
                # Optional: Configure worker options
                # prewarm_fnc=...,
            )
        )
    except KeyboardInterrupt:
        logger.info("Agent stopped by user")
    except Exception as e:
        logger.error(f"Agent failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()