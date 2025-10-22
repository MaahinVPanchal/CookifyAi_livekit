from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import noise_cancellation
from livekit.plugins import openai
from livekit.plugins.openai import realtime
from openai.types.beta.realtime.session import TurnDetection
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION
from tools import get_weather, search_web, send_email
import logging

load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Assistant(Agent):
    def __init__(self, llm) -> None:
        super().__init__(
            instructions=AGENT_INSTRUCTION,
            llm=llm,
            tools=[
                get_weather,
                search_web,
                send_email,
            ],
        )

async def entrypoint(ctx: agents.JobContext):
    try:
        logger.info("Starting voice agent...")
        
        llm_model = openai.realtime.RealtimeModel(
            voice="alloy",
            temperature=0.8,
            turn_detection=TurnDetection(
                type="server_vad",
                threshold=0.5,  # More sensitive for better detection
                prefix_padding_ms=300,
                silence_duration_ms=800,  # Shorter silence duration
                create_response=True,
                interrupt_response=True,  # Allow interruptions for better UX
            ),
            modalities=["text", "audio"],
        )
        
        await ctx.connect()
        logger.info("Connected to room")

        # Create TTS model for speech synthesis
        tts_model = openai.TTS(voice="alloy")
        
        session = AgentSession(
            llm=llm_model,
            tts=tts_model,  # Add TTS model for speech output
        )
        
        # Start the session with proper configuration
        await session.start(
            room=ctx.room,
            agent=Assistant(llm=llm_model),
            room_input_options=RoomInputOptions(
                video_enabled=True,
                noise_cancellation=noise_cancellation.BVC(),
            ),
        )
        
        logger.info("Agent session started successfully")
        
        # Send initial greeting - this should be done through the agent, not generate_reply
        await session.say(SESSION_INSTRUCTION, allow_interruptions=True)
        
    except Exception as e:
        logger.error(f"Error in entrypoint: {e}")
        raise

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))