# 🍳 CookifyAI Integration Flow

## Your Tech Stack Integration

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              CookifyAI User                                    │
│                         (Voice + Image Interactions)                          │
└─────────────────────┬───────────────────────────────────────────────────────────┘
                      │
                      │ Real-time Voice + Image Upload
                      │
┌─────────────────────▼───────────────────────────────────────────────────────────┐
│                            LiveKit WebRTC                                     │
│                        (Sub-200ms Voice Streaming)                            │
│                                                                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐                │
│  │   Voice Input   │  │   Voice Output  │  │   Session Mgmt  │                │
│  │   Streaming     │  │   Streaming     │  │   & Context     │                │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘                │
└─────────────────────┬───────────────────────────────────────────────────────────┘
                      │
                      │ WebSocket Connection
                      │
┌─────────────────────▼───────────────────────────────────────────────────────────┐
│                           FastAPI Backend                                     │
│                      (Async Request Orchestration)                            │
│                                                                                │
│  ┌─────────────────────────────────────────────────────────────────────────┐  │
│  │                    Request Router & Session Manager                     │  │
│  │                                                                         │  │
│  │  Voice Request ──┐    Image Request ──┐    Video Generation ──┐        │  │
│  │                  │                     │                       │        │  │
│  │                  ▼                     ▼                       ▼        │  │
│  │            ┌──────────┐         ┌──────────┐            ┌──────────┐    │  │
│  │            │ Bedrock  │         │   Nova   │            │   Nova   │    │  │
│  │            │ Handler  │         │ Analysis │            │   Video  │    │  │
│  │            └──────────┘         └──────────┘            └──────────┘    │  │
│  └─────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────────────────────────┘
                      │
                      │ API Calls
                      │
┌─────────────────────▼───────────────────────────────────────────────────────────┐
│                          AWS Services Layer                                   │
│                                                                                │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐                │
│  │   Amazon        │  │   Amazon Nova   │  │   Amazon S3     │                │
│  │   Bedrock       │  │   Pro Models    │  │   Bucket        │                │
│  │                 │  │                 │  │                 │                │
│  │ ┌─────────────┐ │  │ ┌─────────────┐ │  │ ┌─────────────┐ │                │
│  │ │Preparation  │ │  │ │Image Analysis│ │  │ │User Uploads │ │                │
│  │ │Agent        │ │  │ │& Recognition │ │  │ │& Generated  │ │                │
│  │ │(ERPMYYP4DB) │ │  │ └─────────────┘ │  │ │Content      │ │                │
│  │ └─────────────┘ │  │ ┌─────────────┐ │  │ └─────────────┘ │                │
│  │                 │  │ │Video        │ │  │ ┌─────────────┐ │                │
│  │ • Cooking Tips  │  │ │Generation   │ │  │ │Static Assets│ │                │
│  │ • Techniques    │  │ │for Social   │ │  │ │& Media Files│ │                │
│  │ • Recipes       │  │ │Media        │ │  │ └─────────────┘ │                │
│  │ • Guidance      │  │ └─────────────┘ │  │                 │                │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘                │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Detailed Integration Flow

### 1. Voice Interaction Flow
```
User Speaks → LiveKit Captures Audio → FastAPI Receives Stream
                                            ↓
                                    Route to Bedrock Agent
                                            ↓
                              Bedrock PreparationAgent Processes
                                            ↓
                                  Generate Cooking Response
                                            ↓
                              FastAPI Sends Response → LiveKit
                                            ↓
                                    User Hears Response
                                    
Timeline: <200ms end-to-end
```

### 2. Image Analysis Flow
```
User Uploads Food Image → S3 Bucket Storage → FastAPI Triggers Nova
                                                      ↓
                                              Nova Pro Analyzes Image
                                                      ↓
                                            Generate Presentation Tips
                                                      ↓
                                          Return Analysis to FastAPI
                                                      ↓
                                            Send Tips to User via LiveKit

Timeline: <5 seconds for analysis
```

### 3. Video Generation Flow
```
Cooking Session Complete → FastAPI Collects Session Data
                                    ↓
                          Trigger Nova Video Generation
                                    ↓
                          Nova Creates Social Media Video
                                    ↓
                            Store Video in S3 Bucket
                                    ↓
                          Return Video URL to User
                                    ↓
                        User Downloads/Shares Content

Timeline: <30 seconds for 60-second video
```

## FastAPI Endpoint Structure

### Core Endpoints
```python
# Voice Processing
POST /voice/stream          # LiveKit voice stream handler
POST /voice/process         # Process voice input with Bedrock

# Image Analysis  
POST /image/upload          # Upload food image to S3
POST /image/analyze         # Analyze image with Nova Pro
GET  /image/{image_id}      # Retrieve image analysis results

# Video Generation
POST /video/generate        # Generate social media video
GET  /video/{video_id}      # Get video generation status
GET  /video/download/{id}   # Download generated video

# Session Management
POST /session/start         # Start cooking session
GET  /session/{session_id}  # Get session context
POST /session/end           # End session and trigger video gen
```

## Service Integration Details

### LiveKit Configuration
```python
# Real-time voice streaming setup
LIVEKIT_CONFIG = {
    "url": "wss://your-livekit-server.com",
    "api_key": "your-api-key",
    "api_secret": "your-api-secret",
    "room_config": {
        "audio_codec": "opus",
        "video_codec": "h264",
        "max_participants": 2  # User + AI Agent
    }
}
```

### Bedrock Agent Integration
```python
# AWS Bedrock PreparationAgent setup
BEDROCK_CONFIG = {
    "agent_id": "ERPMYYP4DB",
    "agent_arn": "arn:aws:bedrock:us-east-1:717279715087:agent/ERPMYYP4DB",
    "region": "us-east-1",
    "session_timeout": 600,
    "retry_attempts": 3
}
```

### Nova Pro Integration
```python
# AWS Nova Models configuration
NOVA_CONFIG = {
    "image_analysis_model": "amazon.nova-pro-v1:0",
    "video_generation_model": "amazon.nova-reel-v1:0", 
    "max_image_size": "10MB",
    "video_formats": ["mp4", "mov"],
    "social_media_presets": {
        "tiktok": {"duration": 60, "aspect_ratio": "9:16"},
        "instagram": {"duration": 30, "aspect_ratio": "1:1"}
    }
}
```

### S3 Bucket Structure
```
cookifyai-bucket/
├── user-uploads/
│   ├── images/
│   │   └── {user_id}/{session_id}/{timestamp}.jpg
│   └── videos/
│       └── {user_id}/{session_id}/raw_footage.mp4
├── generated-content/
│   ├── videos/
│   │   └── {user_id}/{session_id}/social_media_video.mp4
│   └── thumbnails/
│       └── {user_id}/{session_id}/thumbnail.jpg
└── static-assets/
    ├── templates/
    └── overlays/
```

## Performance Optimizations

### Connection Management
- **LiveKit**: Persistent WebSocket connections for voice streaming
- **Bedrock**: Connection pooling for agent requests
- **Nova**: Async batch processing for multiple requests
- **S3**: Multipart uploads for large video files

### Caching Strategy
- **Redis**: Session state and user preferences
- **CloudFront**: Static assets and generated videos
- **Application Cache**: Frequently used Bedrock responses

### Error Handling & Fallbacks
- **Voice Latency**: Fallback to text if voice processing fails
- **Bedrock Timeout**: Cached responses for common cooking questions
- **Nova Processing**: Queue system for video generation during high load
- **S3 Upload**: Retry mechanism with exponential backoff

## Monitoring & Analytics

### Key Performance Indicators
- **Voice Response Time**: Target <200ms
- **Image Analysis Speed**: Target <5 seconds  
- **Video Generation Time**: Target <30 seconds
- **User Session Duration**: Average cooking session length
- **Content Creation Rate**: Videos generated per session

### Real-time Monitoring
```python
# CloudWatch custom metrics
metrics = {
    "voice_latency": "milliseconds",
    "bedrock_response_time": "milliseconds", 
    "nova_processing_time": "seconds",
    "s3_upload_speed": "mbps",
    "concurrent_sessions": "count"
}
```

This integration architecture ensures your CookifyAI system delivers the sub-200ms voice experience while seamlessly coordinating between LiveKit, Bedrock, Nova Pro, FastAPI, and S3 for a complete AI sous chef experience!