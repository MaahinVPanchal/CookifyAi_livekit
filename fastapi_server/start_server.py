#!/usr/bin/env python3
"""
Startup script for the Bedrock FastAPI server.
"""

import uvicorn
import sys
import os

# Add the parent directory to the path so we can import bedrock_livekit
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    print("🚀 Starting Bedrock FastAPI Server...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📋 API endpoint: http://localhost:8000/api/query")
    print("🏥 Health check: http://localhost:8000/api/health")
    print("🔄 Reset session: http://localhost:8000/api/reset-session")
    print("\n" + "="*50)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )