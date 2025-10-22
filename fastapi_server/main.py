"""
FastAPI server for Bedrock Agent chat interface with Nova services.
"""

import asyncio
import logging
import base64
import io
import uuid
import random
from typing import Dict, Any, Optional, AsyncGenerator
from fastapi import FastAPI, HTTPException, File, UploadFile, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv
import boto3
from PIL import Image
import json

# Import Bedrock components
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bedrock_livekit.config.bedrock_config import BedrockConfig
from bedrock_livekit.agent.bedrock_llm import BedrockAgentLLM

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Bedrock Chat API with Nova Services", version="2.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
bedrock_llm: BedrockAgentLLM = None
bedrock_client = None
bedrock_list_client = None
s3_client = None

# Progress tracking for video generation
progress_tracker = {}

# Model IDs - get from environment variables with fallbacks
NOVA_SONIC_MODEL_ID = os.getenv("NOVA_SONIC_MODEL_ID", "amazon.nova-lite-v1:0")
NOVA_REEL_MODEL_ID = os.getenv("NOVA_REEL_MODEL_ID", "amazon.nova-reel-v1:0")
NOVA_CANVAS_MODEL_ID = os.getenv("NOVA_CANVAS_MODEL_ID", "amazon.nova-canvas-v1:0")
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME", "livekit-plate")

# Single cinematic viral prompt template
CINEMATIC_VIRAL_TEMPLATE = "Create a cinematic, gloomy, and atmospheric reel of {food_item} with moody lighting, dramatic shadows, smoky effects, and dark ambiance. {user_description}. Style: Film noir aesthetic, mysterious atmosphere, deep contrasts, ethereal smoke, cinematic camera movements."



def smart_truncate_prompt(prompt: str, max_length: int = 512) -> str:
    """Smart truncation that preserves viral keywords and core message."""
    if len(prompt) <= max_length:
        return prompt
    
    # Priority keywords to preserve
    priority_keywords = [
        "viral", "trending", "cinematic", "dramatic", "aesthetic", "satisfying",
        "golden hour", "Instagram-worthy", "TikTok-style", "addictive"
    ]
    
    # Try to preserve the most important parts
    sentences = prompt.split('. ')
    
    # Start with the first sentence (usually the main action)
    result = sentences[0]
    
    # Add priority keywords from other sentences if space allows
    for sentence in sentences[1:]:
        if any(keyword in sentence.lower() for keyword in priority_keywords):
            test_result = result + ". " + sentence
            if len(test_result) <= max_length - 3:  # Leave room for "..."
                result = test_result
            else:
                break
    
    # If still too long, truncate and add ellipsis
    if len(result) > max_length:
        result = result[:max_length-3] + "..."
    
    return result

def get_viral_prompt(user_input: str, category: str = None, max_tokens: int = 512) -> str:
    """Generate a cinematic, gloomy, and smoky viral prompt based on user input."""
    
    # Use the single cinematic template
    enhanced_prompt = CINEMATIC_VIRAL_TEMPLATE.format(
        food_item=user_input,
        user_description=user_input
    )
    
    # Smart truncation to fit token limit
    final_prompt = smart_truncate_prompt(enhanced_prompt, max_tokens)
    
    return final_prompt

def generate_hashtag_suggestions(category: str, description: str) -> list:
    """Generate hashtag suggestions for cinematic, gloomy content."""
    base_hashtags = ["#viral", "#trending", "#fyp", "#foryou", "#shorts"]
    
    # Cinematic and moody hashtags
    cinematic_hashtags = ["#cinematic", "#moody", "#atmospheric", "#filmnoir", "#dark", "#smoky", "#mysterious", "#aesthetic", "#foodie", "#cooking"]
    
    # Combine and return top suggestions
    all_hashtags = base_hashtags + cinematic_hashtags
    return random.sample(all_hashtags, min(10, len(all_hashtags)))

def generate_viral_captions(description: str, category: str) -> list:
    """Generate viral caption suggestions for cinematic, gloomy content."""
    hooks = [
        "Dark vibes only... 🖤",
        "This moody aesthetic hits different 🌫️",
        "Film noir meets food art 🎬",
        "When the lighting is everything ✨",
        "Atmospheric perfection 🌙",
        "This cinematic moment... 🎭",
        "Smoky, mysterious, perfect 💨",
        "The drama in this shot 🎪"
    ]
    
    return random.sample(hooks, min(3, len(hooks)))

def get_engaging_progress_message(elapsed_time: int) -> str:
    """Get engaging progress messages during cinematic video generation."""
    messages = {
        5: "🎬 Analyzing your image for cinematic potential...",
        10: "🌫️ Adding moody lighting and atmospheric effects...",
        15: "🎭 Creating film noir aesthetic...",
        20: "💨 Generating smoky, mysterious ambiance...",
        25: "🖤 Enhancing dramatic shadows and contrasts...",
        30: "🎪 Building mysterious atmosphere...",
        35: "🌙 Perfecting the gloomy aesthetic...",
        40: "⚡ Adding cinematic camera movements...",
        45: "🎨 Crafting ethereal smoke effects...",
        50: "🔮 Creating that dark, moody vibe...",
        55: "💫 Adding film grain and texture...",
        60: "🚀 Almost ready for your cinematic reel...",
        70: "🎭 Final atmospheric touches...",
        80: "📸 Polishing the noir aesthetic...",
        90: "🔥 Your moody masterpiece is almost ready...",
        100: "✨ Adding the final cinematic magic...",
        110: "🎬 Preparing your atmospheric creation...",
        120: "🌟 Just a few more seconds..."
    }
    
    # Find the closest message for the elapsed time
    for time_key in sorted(messages.keys()):
        if elapsed_time <= time_key:
            return messages[time_key]
    
    return "🎬 Creating your viral masterpiece..."


class QueryRequest(BaseModel):
    user_query: str

class QueryResponse(BaseModel):
    response: str
    session_id: str = None

class ServiceResponse(BaseModel):
    response: str
    image_url: Optional[str] = None
    video_url: Optional[str] = None
    processing_time: Optional[float] = None
    hashtags: Optional[list] = None
    captions: Optional[list] = None
    job_id: Optional[str] = None

class ProgressUpdate(BaseModel):
    job_id: str
    status: str
    message: str
    elapsed_time: int
    progress_percentage: Optional[int] = None

@app.on_event("startup")
async def startup_event():
    """Initialize Bedrock Agent and AWS clients on startup."""
    global bedrock_llm, bedrock_client, bedrock_list_client, s3_client
    try:
        # Initialize Bedrock Agent
        config = BedrockConfig()
        config.validate_all()
        bedrock_llm = BedrockAgentLLM(config)
        logger.info("✅ Bedrock Agent initialized successfully")
        
        # Initialize AWS clients - ensure we're using us-east-1
        bedrock_client = boto3.client('bedrock-runtime', region_name='us-east-1')
        logger.info("✅ Bedrock runtime client initialized successfully")
        
        # Initialize separate bedrock client for listing models
        bedrock_list_client = boto3.client('bedrock', region_name='us-east-1')
        logger.info("✅ Bedrock list client initialized successfully")
        
        # Initialize S3 client only if bucket is configured
        if S3_BUCKET_NAME and S3_BUCKET_NAME != "your-bucket-name":
            s3_client = boto3.client('s3', region_name='us-east-1')
            logger.info("✅ S3 client initialized successfully")
        else:
            logger.info("⚠️ S3 bucket not configured - video uploads will be disabled")
        
        # Test AWS credentials and model access
        try:
            # Test bedrock list client
            models = bedrock_list_client.list_foundation_models()
            logger.info(f"✅ Bedrock access verified - {len(models.get('modelSummaries', []))} models available")
        except Exception as e:
            logger.warning(f"⚠️ Bedrock client test failed: {e}")
            
        # Log model configuration
        logger.info(f"🤖 Nova Sonic Model ID: {NOVA_SONIC_MODEL_ID}")
        logger.info(f"🎬 Nova Reel Model ID: {NOVA_REEL_MODEL_ID}")
        logger.info(f"🎨 Nova Canvas Model ID: {NOVA_CANVAS_MODEL_ID}")
        logger.info(f"🪣 S3 Bucket: {S3_BUCKET_NAME}")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize services: {e}")
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global bedrock_llm
    if bedrock_llm:
        await bedrock_llm.cleanup()
        logger.info("🧹 Bedrock Agent cleanup completed")

# Helper functions
def encode_image_to_base64(image_file: UploadFile) -> str:
    """Convert uploaded image to base64 string."""
    image_content = image_file.file.read()
    image_file.file.seek(0)  # Reset file pointer
    return base64.b64encode(image_content).decode('utf-8')

def resize_image_for_nova_reel(image_file: UploadFile) -> str:
    """Resize uploaded image to 1280x720 for Nova Reel and convert to base64."""
    try:
        # Read image content
        image_content = image_file.file.read()
        image_file.file.seek(0)  # Reset file pointer
        
        # Open with PIL
        img = Image.open(io.BytesIO(image_content))
        
        # Convert to RGB if necessary
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize to exactly 1280x720 (Nova Reel requirement)
        resized_img = img.resize((1280, 720), Image.Resampling.LANCZOS)
        
        # Save to bytes
        img_byte_arr = io.BytesIO()
        resized_img.save(img_byte_arr, format='JPEG', quality=95)
        img_byte_arr = img_byte_arr.getvalue()
        
        # Encode to base64
        return base64.b64encode(img_byte_arr).decode('utf-8')
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to resize image for Nova Reel: {str(e)}")

def upload_to_s3(file_content: bytes, file_name: str, content_type: str) -> str:
    """Upload file to S3 and return public URL."""
    if not S3_BUCKET_NAME or S3_BUCKET_NAME == "your-bucket-name":
        logger.warning("S3 bucket not configured, skipping upload")
        return None
        
    try:
        s3_client.put_object(
            Bucket=S3_BUCKET_NAME,
            Key=file_name,
            Body=file_content,
            ContentType=content_type
        )
        return f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/{file_name}"
    except Exception as e:
        logger.error(f"Failed to upload to S3: {e}")
        return None
        
async def call_nova_sonic(image_base64: str, prompt: str) -> str:
    """Call Nova Sonic model for text generation with vision input."""
    try:
        payload = {
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "toolUse": {
                                "toolUseId": "visionask",
                                "name": "vision",
                                "input": {
                                    "task": "caption",
                                    "images": [
                                        {"format": "jpeg", "source": {"bytes": image_base64}}
                                    ],
                                    "text": prompt
                                }
                            }
                        }
                    ]
                }
            ],
            "inferenceConfig": {
                "maxTokens": 1000,
                "temperature": 0.7,
                "topP": 0.9
            }
        }

        response = bedrock_client.invoke_model(
            modelId=NOVA_SONIC_MODEL_ID,
            body=json.dumps(payload)
        )

        result = json.loads(response["body"].read().decode("utf-8"))
        return result["output"]["message"]["content"][0]["text"]

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Nova Sonic processing failed: {str(e)}")

async def call_nova_canvas_image_variation(image_base64: str, prompt: str) -> str:
    """Call Nova Canvas model for image conditioning based on input image and prompt."""
    try:
        body = {
            "taskType": "IMAGE_CONDITIONING",
            "imageConditioningParams": {
                "text": prompt,
                "negativeText": "blurry, low quality, distorted, unappetizing, messy presentation, different food type",
                "conditionImage": image_base64,
                "controlMode": "CANNY_EDGE",
                "controlStrength": 0.7
            },
            "imageGenerationConfig": {
                "numberOfImages": 1,
                "height": 1024,
                "width": 1024,
                "cfgScale": 8.0,
                "quality": "standard"
            }
        }
        
        response = bedrock_client.invoke_model(
            modelId=NOVA_CANVAS_MODEL_ID,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        
        # The response contains image data that needs to be processed
        if 'images' in response_body and len(response_body['images']) > 0:
            image_data = base64.b64decode(response_body['images'][0])
            image_filename = f"plating_{uuid.uuid4().hex}.png"
            
            if S3_BUCKET_NAME and S3_BUCKET_NAME != "your-bucket-name":
                image_url = upload_to_s3(image_data, image_filename, "image/png")
                if image_url:
                    return image_url
                else:
                    return "Image generated but upload to S3 failed. Please configure S3 bucket."
            else:
                return "Image generated successfully! (S3 bucket not configured for image storage)"
        else:
            return "Image generation completed but no image data received"
            
    except Exception as e:
        logger.error(f"Nova Canvas image variation call failed: {e}")
        raise HTTPException(status_code=500, detail=f"Nova Canvas processing failed: {str(e)}")

async def call_nova_canvas(unused_param: str, prompt: str) -> str:
    """Call Nova Canvas model for image generation based on text prompt."""
    try:
        body = {
            "taskType": "TEXT_IMAGE",
            "textToImageParams": {
                "text": prompt,
                "negativeText": "blurry, low quality, distorted, unappetizing, messy presentation"
            },
            "imageGenerationConfig": {
                "numberOfImages": 1,
                "height": 1024,
                "width": 1024,
                "cfgScale": 8.0,
                "seed": 42,
                "quality": "standard"
            }
        }
        
        response = bedrock_client.invoke_model(
            modelId=NOVA_CANVAS_MODEL_ID,
            body=json.dumps(body)
        )
        
        response_body = json.loads(response['body'].read())
        
        # The response contains image data that needs to be processed
        if 'images' in response_body and len(response_body['images']) > 0:
            image_data = base64.b64decode(response_body['images'][0])
            image_filename = f"plating_{uuid.uuid4().hex}.png"
            
            if S3_BUCKET_NAME and S3_BUCKET_NAME != "your-bucket-name":
                image_url = upload_to_s3(image_data, image_filename, "image/png")
                if image_url:
                    return image_url
                else:
                    return "Image generated but upload to S3 failed. Please configure S3 bucket."
            else:
                return "Image generated successfully! (S3 bucket not configured for image storage)"
        else:
            return "Image generation completed but no image data received"
            
    except Exception as e:
        logger.error(f"Nova Canvas call failed: {e}")
        raise HTTPException(status_code=500, detail=f"Nova Canvas processing failed: {str(e)}")

async def check_model_availability(model_id: str) -> bool:
    """Check if a model is available in the current region."""
    try:
        if not bedrock_list_client:
            logger.warning("Bedrock list client not initialized")
            return False
            
        models = bedrock_list_client.list_foundation_models()
        available_models = [model['modelId'] for model in models.get('modelSummaries', [])]
        return model_id in available_models
    except Exception as e:
        logger.error(f"Failed to check model availability: {e}")
        return False

async def call_nova_reel(image_base64: str, prompt: str, job_id: str = None) -> str:
    """Call Nova Reel model for video generation using async API."""
    try:
        # First check if Nova Reel is available
        if not await check_model_availability(NOVA_REEL_MODEL_ID):
            logger.error(f"Nova Reel model {NOVA_REEL_MODEL_ID} is not available in region {os.getenv('AWS_REGION', 'us-east-1')}")
            
            # Try alternative model IDs
            alternative_models = [
                "amazon.nova-reel-v1:0",
                "amazon.nova-reel-v1:1"
            ]
            
            working_model = None
            for alt_model in alternative_models:
                if await check_model_availability(alt_model):
                    working_model = alt_model
                    logger.info(f"Using alternative Nova Reel model: {alt_model}")
                    break
            
            if not working_model:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Nova Reel model is not available in region {os.getenv('AWS_REGION', 'us-east-1')}. Please check if Nova Reel is enabled in your AWS account and region."
                )
            
            # Use the working model
            model_to_use = working_model
        else:
            model_to_use = NOVA_REEL_MODEL_ID
        
        # Limit prompt length for Nova Reel
        if len(prompt) > 512:
            prompt = prompt[:508] + "..."
            logger.warning(f"Prompt truncated to {len(prompt)} characters for Nova Reel")
        
        # Check if S3 bucket is configured for async operation
        if not S3_BUCKET_NAME or S3_BUCKET_NAME == "your-bucket-name":
            raise HTTPException(
                status_code=400,
                detail="S3 bucket must be configured for Nova Reel video generation. Please set S3_BUCKET_NAME in your environment."
            )
        
        # Prepare payload for async call
        payload = {
            "modelId": model_to_use,
            "modelInput": {
                "taskType": "TEXT_VIDEO",
                "textToVideoParams": {
                    "text": prompt,
                    "images": [
                        {
                            "format": "jpeg",
                            "source": {
                                "bytes": image_base64
                            }
                        }
                    ]
                },
                "videoGenerationConfig": {
                    "durationSeconds": 6,  # Perfect for short-form content
                    "fps": 24,  # Smooth motion for viral content
                    "dimension": "1280x720",  # Optimized for social media
                    "seed": random.randint(1, 1000)  # Random seed for unique viral content
                }
            },
            "outputDataConfig": {
                "s3OutputDataConfig": {
                    "s3Uri": f"s3://{S3_BUCKET_NAME}/"
                }
            },
            "clientRequestToken": str(uuid.uuid4())
        }
        
        logger.info(f"Starting async Nova Reel job with model: {model_to_use}")
        logger.info(f"Prompt length: {len(prompt)} characters")
        
        # Start async job
        response = bedrock_client.start_async_invoke(**payload)
        invocation_arn = response['invocationArn']
        
        logger.info(f"Nova Reel job started: {invocation_arn}")
        
        # Initialize progress tracking
        if job_id:
            progress_tracker[job_id] = {
                'status': 'in_progress',
                'message': '🎬 Starting viral video generation...',
                'elapsed_time': 0,
                'progress_percentage': 0,
                'invocation_arn': invocation_arn
            }
        
        # Poll for completion (with timeout)
        max_wait_time = 180  # 3 minutes
        poll_interval = 5    # 5 seconds
        elapsed_time = 0
        
        while elapsed_time < max_wait_time:
            await asyncio.sleep(poll_interval)
            elapsed_time += poll_interval
            
            try:
                status_response = bedrock_client.get_async_invoke(
                    invocationArn=invocation_arn
                )
                
                status = status_response['status']
                progress_message = get_engaging_progress_message(elapsed_time)
                progress_percentage = min(int((elapsed_time / max_wait_time) * 100), 95)
                
                # Update progress tracker
                if job_id and job_id in progress_tracker:
                    progress_tracker[job_id].update({
                        'status': 'in_progress',
                        'message': progress_message,
                        'elapsed_time': elapsed_time,
                        'progress_percentage': progress_percentage
                    })
                
                logger.info(f"Nova Reel job status: {status} (elapsed: {elapsed_time}s) - {progress_message}")
                
                if status == 'Completed':
                    output_data_config = status_response.get('outputDataConfig', {})
                    s3_config = output_data_config.get('s3OutputDataConfig', {})
                    s3_uri = s3_config.get('s3Uri', '')
                    
                    if s3_uri:
                        # Extract the S3 key from the URI and add output.mp4
                        s3_key = s3_uri.replace(f"s3://{S3_BUCKET_NAME}/", "")
                        video_url = f"https://{S3_BUCKET_NAME}.s3.amazonaws.com/{s3_key}/output.mp4"
                        
                        # Update progress tracker with completion
                        if job_id and job_id in progress_tracker:
                            progress_tracker[job_id].update({
                                'status': 'completed',
                                'message': '🎉 Your viral reel is ready!',
                                'elapsed_time': elapsed_time,
                                'progress_percentage': 100,
                                'video_url': video_url
                            })
                        
                        logger.info(f"Video generated successfully: {video_url}")
                        return video_url
                    else:
                        if job_id and job_id in progress_tracker:
                            progress_tracker[job_id].update({
                                'status': 'completed',
                                'message': 'Video generation completed!',
                                'elapsed_time': elapsed_time,
                                'progress_percentage': 100
                            })
                        return f"Video generation completed! Job ID: {invocation_arn}"
                        
                elif status == 'Failed':
                    failure_message = status_response.get('failureMessage', 'Unknown error')
                    
                    # Update progress tracker with failure
                    if job_id and job_id in progress_tracker:
                        progress_tracker[job_id].update({
                            'status': 'failed',
                            'message': f'❌ Generation failed: {failure_message}',
                            'elapsed_time': elapsed_time,
                            'progress_percentage': 0
                        })
                    
                    logger.error(f"Nova Reel job failed: {failure_message}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Video generation failed: {failure_message}"
                    )
                    
            except Exception as poll_error:
                logger.warning(f"Error polling job status: {poll_error}")
                continue
        
        # Timeout reached
        if job_id and job_id in progress_tracker:
            progress_tracker[job_id].update({
                'status': 'timeout',
                'message': '⏰ Generation taking longer than expected. Check back later.',
                'elapsed_time': elapsed_time,
                'progress_percentage': 95
            })
        
        logger.warning(f"Nova Reel job timed out after {max_wait_time} seconds")
        return f"Video generation in progress. Job ID: {invocation_arn}. Check S3 bucket {S3_BUCKET_NAME} for output."
            
    except Exception as e:
        logger.error(f"Nova Reel call failed: {e}")
        raise HTTPException(status_code=500, detail=f"Nova Reel processing failed: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Bedrock Chat API is running"}

@app.get("/reel-demo", response_class=HTMLResponse)
async def reel_demo():
    """Serve the reel progress demo page."""
    try:
        with open("fastapi_server/reel_progress_example.html", "r") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Demo page not found</h1>")

@app.get("/api/reel/progress/{job_id}")
async def stream_reel_progress(job_id: str):
    """Stream progress updates for reel generation."""
    async def generate_progress():
        while job_id in progress_tracker:
            progress_data = progress_tracker[job_id]
            
            # Send progress update as SSE
            yield f"data: {json.dumps(progress_data)}\n\n"
            
            # If completed or failed, remove from tracker and break
            if progress_data.get('status') in ['completed', 'failed', 'timeout']:
                await asyncio.sleep(2)  # Give UI time to process final update
                break
                
            await asyncio.sleep(1)  # Update every second
    
    return StreamingResponse(
        generate_progress(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
        }
    )

@app.get("/api/reel/result/{job_id}")
async def get_reel_result(job_id: str):
    """Get the final result of reel generation."""
    if job_id not in progress_tracker:
        raise HTTPException(status_code=404, detail="Job not found")
    
    progress_data = progress_tracker[job_id]
    
    if progress_data.get('status') == 'completed':
        # Clean up tracker after returning result
        result = dict(progress_data)
        del progress_tracker[job_id]
        return result
    elif progress_data.get('status') == 'failed':
        # Clean up tracker after returning error
        error_msg = progress_data.get('message', 'Generation failed')
        del progress_tracker[job_id]
        raise HTTPException(status_code=500, detail=error_msg)
    else:
        return progress_data

@app.post("/api/query", response_model=QueryResponse)
async def query_bedrock(request: QueryRequest):
    """
    Query the Bedrock Agent with user input.
    
    Args:
        request: QueryRequest containing user_query
        
    Returns:
        QueryResponse with agent response and session_id
    """
    try:
        if not bedrock_llm:
            raise HTTPException(status_code=500, detail="Bedrock Agent not initialized")
        
        if not request.user_query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        logger.info(f"📝 User query: {request.user_query}")
        
        # Get response from Bedrock Agent
        response = await bedrock_llm.agenerate(request.user_query)
        session_id = bedrock_llm.get_current_session_id()
        
        logger.info(f"🤖 Agent response: {response}")
        
        return QueryResponse(
            response=response,
            session_id=session_id
        )
        
    except Exception as e:
        logger.error(f"❌ Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    health_status = {
        "status": "healthy",
        "bedrock_initialized": bedrock_llm is not None,
        "session_id": bedrock_llm.get_current_session_id() if bedrock_llm else None,
        "aws_clients": {
            "bedrock": bedrock_client is not None,
            "s3": s3_client is not None,
            "s3_configured": S3_BUCKET_NAME != "your-bucket-name" and S3_BUCKET_NAME is not None
        },
        "models": {
            "nova_sonic": NOVA_SONIC_MODEL_ID,
            "nova_reel": NOVA_REEL_MODEL_ID,
            "nova_canvas": NOVA_CANVAS_MODEL_ID
        },
        "s3_bucket": S3_BUCKET_NAME,
        "agent_test": None
    }
    
    # Test agent connectivity
    if bedrock_llm:
        try:
            test_response = await bedrock_llm.agenerate("Hello, are you working?")
            health_status["agent_test"] = "success"
            health_status["agent_response_preview"] = test_response[:100] + "..." if len(test_response) > 100 else test_response
        except Exception as e:
            health_status["agent_test"] = f"failed: {str(e)}"
            health_status["status"] = "degraded"
    
    # Test bedrock access and check model availability
    try:
        if bedrock_list_client:
            models = bedrock_list_client.list_foundation_models()
            health_status["bedrock_access"] = "ok"
            health_status["available_models_count"] = len(models.get('modelSummaries', []))
            
            # Check specific Nova model availability
            available_models = [model['modelId'] for model in models.get('modelSummaries', [])]
            health_status["nova_models_available"] = {
                "sonic": NOVA_SONIC_MODEL_ID in available_models,
                "reel": NOVA_REEL_MODEL_ID in available_models,
                "canvas": NOVA_CANVAS_MODEL_ID in available_models
            }
            
            # List Nova models that are available
            nova_models = [m for m in available_models if 'nova' in m.lower()]
            health_status["available_nova_models"] = nova_models[:10]  # Limit to first 10
            
        else:
            health_status["bedrock_access"] = "not_initialized"
    except Exception as e:
        health_status["bedrock_access"] = f"error: {str(e)}"
    
    return health_status

@app.post("/api/reset-session")
async def reset_session():
    """Reset the current Bedrock session."""
    try:
        if not bedrock_llm:
            raise HTTPException(status_code=500, detail="Bedrock Agent not initialized")
        
        old_session = bedrock_llm.get_current_session_id()
        await bedrock_llm.reset_session()
        
        logger.info(f"🔄 Session reset: {old_session} -> None")
        
        return {
            "message": "Session reset successfully",
            "old_session_id": old_session
        }
        
    except Exception as e:
        logger.error(f"❌ Error resetting session: {e}")
        raise HTTPException(status_code=500, detail=f"Error resetting session: {str(e)}")

@app.post("/api/finishingtouch", response_model=ServiceResponse)
async def finishing_touch_service(
    image: UploadFile = File(...),
    service: str = Form(...),
    text: str = Form("")
):
    """
    Finishing Touch service - Get ingredient suggestions based on image.
    """
    import time
    start_time = time.time()
    
    try:
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Encode image to base64
        image_base64 = encode_image_to_base64(image)
        
        # Create prompt for ingredient suggestions
        prompt = f"""
        Look at this food image and suggest ingredients to enhance it.
        
        {f"User requirements: {text}" if text else ""}
        
        Provide a simple list of:
        • Ingredients to add
        • Garnishes
        • Seasonings
        • Quick presentation tips
        
        Keep it concise - just list the items without detailed descriptions.
        """
        
        # Call Nova Sonic for text generation
        response_text = await call_nova_sonic(image_base64, prompt)
        
        processing_time = time.time() - start_time
        logger.info(f"🍽️ Finishing touch completed in {processing_time:.2f}s")
        
        return ServiceResponse(
            response=response_text,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"❌ Finishing touch service error: {e}")
        raise HTTPException(status_code=500, detail=f"Service error: {str(e)}")





async def process_reel_background(job_id: str, image_base64: str, viral_prompt: str, user_description: str, dish_analysis: str, text: str):
    """Background task to process reel generation."""
    try:
        # Call Nova Reel for viral video generation
        video_url = await call_nova_reel(image_base64, viral_prompt, job_id)
        
        # Auto-detect category for hashtag suggestions
        detected_category = "food_transformation"  # Default for food content
        if text:
            user_lower = text.lower()
            if any(word in user_lower for word in ["aesthetic", "lifestyle", "cozy", "vibe"]):
                detected_category = "lifestyle_aesthetic"
            elif any(word in user_lower for word in ["reveal", "surprise", "transform"]):
                detected_category = "dramatic_reveal"
            elif any(word in user_lower for word in ["transition", "change", "morph"]):
                detected_category = "trending_transition"
            elif any(word in user_lower for word in ["satisfying", "asmr", "relaxing"]):
                detected_category = "satisfying_process"
        
        # Generate hashtag and caption suggestions for social media
        hashtags = generate_hashtag_suggestions(detected_category, user_description)
        captions = generate_viral_captions(user_description, detected_category)
        
        # Update final progress with results
        if job_id in progress_tracker:
            progress_tracker[job_id].update({
                'hashtags': hashtags,
                'captions': captions,
                'video_url': video_url
            })
        
    except Exception as e:
        logger.error(f"❌ Background reel processing error: {e}")
        if job_id in progress_tracker:
            progress_tracker[job_id].update({
                'status': 'failed',
                'message': f'❌ Generation failed: {str(e)}',
                'progress_percentage': 0
            })

@app.post("/api/reel", response_model=ServiceResponse)
async def reel_service(
    background_tasks: BackgroundTasks,
    image: UploadFile = File(...),
    service: str = Form(...),
    text: str = Form("")
):
    """
    Viral Reel service - Generate competitive short-form video content for YouTube Shorts, TikTok & Instagram Reels.
    Returns immediately with job_id for progress tracking.
    """
    import time
    start_time = time.time()
    
    try:
        if not image.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Resize and encode image to base64 for Nova Reel (requires 1280x720)
        image_base64 = resize_image_for_nova_reel(image)
        
        # Enhanced dish analysis for viral content creation (shortened for token limit)
        analysis_prompt = "Identify this dish type and describe its most appealing visual elements in 1-2 sentences."
        
        try:
            dish_analysis = await call_nova_sonic(image_base64, analysis_prompt)
            logger.info(f"🔍 Viral dish analysis: {dish_analysis}")
        except Exception as e:
            logger.warning(f"Failed to analyze dish: {e}")
            dish_analysis = "delicious food dish with appealing presentation"
        
        # Extract dish name for viral prompt generation
        dish_name = dish_analysis.split('.')[0] if dish_analysis else "food dish"
        
        # Combine user context with dish analysis for viral prompt
        user_description = f"{dish_name}. {text}" if text else dish_name
        
        # Generate viral-optimized prompt with 512 token limit
        logger.info(f"🔥 Generating viral prompt for: {user_description}")
        viral_prompt = get_viral_prompt(user_description, category="food_transformation", max_tokens=512)
        
        logger.info(f"🎬 Viral prompt ({len(viral_prompt)} chars): {viral_prompt}")
        
        # Start background processing
        background_tasks.add_task(
            process_reel_background, 
            job_id, 
            image_base64, 
            viral_prompt, 
            user_description, 
            dish_analysis, 
            text
        )
        
        processing_time = time.time() - start_time
        
        # Generate initial hashtags and captions for immediate response
        hashtags = generate_hashtag_suggestions("food_transformation", user_description)
        captions = generate_viral_captions(user_description, "food_transformation")
        hashtag_string = " ".join(hashtags[:6])
        
        logger.info(f"🎯 Viral reel service started in {processing_time:.2f}s")
        
        # Enhanced response with viral marketing elements
        dish_summary = dish_analysis.split('.')[0][:50] if dish_analysis else "your dish"
        response_text = f"🔥 Viral food reel generation started! Creating competitive short-form content showcasing {dish_summary}... Perfect for YouTube Shorts, TikTok & Instagram Reels!\n\n📱 Suggested hashtags: {hashtag_string}\n\n💬 Viral captions: {' | '.join(captions)}\n\n💡 Pro tip: Post during peak hours (6-10pm) for maximum reach!\n\n🎬 Track progress at: /api/reel/progress/{job_id}"
        
        return ServiceResponse(
            response=response_text,
            job_id=job_id,
            hashtags=hashtags,
            captions=captions,
            processing_time=processing_time
        )
        
    except Exception as e:
        logger.error(f"❌ Viral reel service error: {e}")
        raise HTTPException(status_code=500, detail=f"Viral reel generation failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)