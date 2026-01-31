#!/usr/bin/env python3
"""
Startup script for Multilingual Mandi Backend
"""
import os
import sys
import uvicorn
from dotenv import load_dotenv

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    
    print(f"🚀 Starting Multilingual Mandi API Server")
    print(f"📍 Server will be available at: http://{host}:{port}")
    print(f"📊 Dashboard will be available at: http://{host}:{port}")
    print(f"📚 API docs will be available at: http://{host}:{port}/docs")
    print("=" * 50)
    
    # Check if HF_TOKEN is set
    if not os.getenv("HF_TOKEN"):
        print("⚠️  WARNING: HF_TOKEN not found in environment variables")
        print("   AI features will not work without a valid Hugging Face token")
        print("   Please set HF_TOKEN in your .env file")
        print("=" * 50)
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )