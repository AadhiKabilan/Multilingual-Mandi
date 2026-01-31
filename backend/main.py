# main.py - Enhanced Multilingual Mandi Backend
import os
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Import our service modules
from services.translation_service import TranslationService
from services.price_discovery_service import PriceDiscoveryService
from services.negotiation_service import NegotiationService

# Load environment variables
load_dotenv()

PORT = int(os.getenv("PORT", 8000))

# Initialize services
translation_service = TranslationService()
price_service = PriceDiscoveryService()
negotiation_service = NegotiationService()

# Create FastAPI app
app = FastAPI(
    title="Multilingual Mandi API",
    description="AI-powered platform for Indian local markets with multilingual support",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory="../public"), name="static")

# -------------------------
# API Request/Response Models
# -------------------------
class TranslateRequest(BaseModel):
    text: str
    target_language: str
    source_language: Optional[str] = "auto"

class PriceDiscoveryRequest(BaseModel):
    product: str
    location: Optional[str] = "chennai"
    language: Optional[str] = "english"

class NegotiateRequest(BaseModel):
    product: str
    location: str
    buyer_offer: float
    vendor_expected_price: float
    language: Optional[str] = "english"

# -------------------------
# API Endpoints
# -------------------------

@app.get("/")
async def serve_frontend():
    """Serve the main frontend page"""
    return FileResponse("../public/index.html")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "translation": "active",
            "price_discovery": "active", 
            "negotiation": "active"
        },
        "version": "1.0.0"
    }

@app.get("/api/price")
async def get_price_discovery(
    product: str = Query(..., description="Product name (e.g., tomato, onion)"),
    location: str = Query("chennai", description="Location (e.g., chennai, mumbai)")
):
    """Get real-time price discovery for agricultural products"""
    try:
        result = price_service.get_price_discovery(product, location)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Price discovery failed: {str(e)}")

@app.post("/api/price")
async def post_price_discovery(request: PriceDiscoveryRequest):
    """Get price discovery via POST request"""
    try:
        result = price_service.get_price_discovery(request.product, request.location)
        
        # Translate product name if needed
        if request.language.lower() != "english":
            translation_result = translation_service.translate_text(
                result["product"], request.language
            )
            if translation_result["success"]:
                result["product_translated"] = translation_result["translated_text"]
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Price discovery failed: {str(e)}")

@app.post("/api/translate")
async def translate_text(request: TranslateRequest):
    """Translate text between supported languages"""
    try:
        result = translation_service.translate_text(
            request.text, 
            request.target_language, 
            request.source_language
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")

@app.post("/api/negotiate")
async def get_negotiation_assistance(request: NegotiateRequest):
    """Get AI-powered negotiation suggestions"""
    try:
        # First get market price for context
        price_info = price_service.get_price_discovery(request.product, request.location)
        
        if not price_info["success"]:
            raise HTTPException(status_code=400, detail="Could not get market price data")
        
        market_price = price_info["price_range"]["average"]
        
        # Generate negotiation suggestions
        result = negotiation_service.generate_negotiation_response(
            product=request.product,
            location=request.location,
            buyer_offer=request.buyer_offer,
            vendor_price=request.vendor_expected_price,
            market_price=market_price,
            language=request.language
        )
        
        # Add market context to response
        if result["success"]:
            result["data"]["market_context"]["price_info"] = price_info["price_range"]
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Negotiation assistance failed: {str(e)}")

@app.get("/api/products")
async def get_supported_products():
    """Get list of supported products"""
    return {
        "products": price_service.get_supported_products(),
        "total": len(price_service.get_supported_products())
    }

@app.get("/api/locations")
async def get_supported_locations():
    """Get list of supported locations"""
    return {
        "locations": price_service.get_supported_locations(),
        "total": len(price_service.get_supported_locations())
    }

@app.get("/api/languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "languages": {
            "translation": translation_service.get_supported_languages(),
            "negotiation": negotiation_service.get_supported_languages()
        }
    }

@app.get("/api/voice/languages")
async def get_voice_supported_languages():
    """Get languages supported for voice interaction"""
    return {
        "voice_languages": [
            {"code": "en-IN", "name": "English (India)", "native": "English"},
            {"code": "hi-IN", "name": "Hindi (India)", "native": "हिंदी"},
            {"code": "ta-IN", "name": "Tamil (India)", "native": "தமிழ்"},
            {"code": "bn-IN", "name": "Bengali (India)", "native": "বাংলা"}
        ]
    }

# -------------------------
# Error Handlers
# -------------------------
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Endpoint not found", "status_code": 404}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return {"error": "Internal server error", "status_code": 500}

if __name__ == "__main__":
    import uvicorn
    print(f"Starting Multilingual Mandi API server on port {PORT}")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
