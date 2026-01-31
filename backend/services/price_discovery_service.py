# backend/services/price_discovery_service.py
import os
import json
import requests
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

class PriceDiscoveryService:
    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN")
        self.model = os.getenv("MODEL", "deepseek-ai/DeepSeek-V3.2:novita")
        self.api_url = "https://router.huggingface.co/v1/chat/completions"
        
        # Mock market data for different locations
        self.market_data = {
            "chennai": {
                "markets": ["Koyambedu Wholesale Market", "Thiruvanmiyur Market", "T.Nagar Market"],
                "price_multiplier": 1.0,
                "currency": "INR"
            },
            "puducherry": {
                "markets": ["Puducherry Central Market", "Lawspet Market"],
                "price_multiplier": 0.95,
                "currency": "INR"
            },
            "bangalore": {
                "markets": ["KR Market", "Yeshwantpur Market", "Madiwala Market"],
                "price_multiplier": 1.1,
                "currency": "INR"
            },
            "mumbai": {
                "markets": ["Crawford Market", "Dadar Market", "Vashi APMC"],
                "price_multiplier": 1.3,
                "currency": "INR"
            }
        }
        
        # Product categories with base prices (INR per kg)
        self.product_base_prices = {
            "tomato": {"base": 35, "volatility": 0.3, "seasonal_factor": {"winter": 0.9, "summer": 1.2, "monsoon": 1.1}},
            "onion": {"base": 30, "volatility": 0.4, "seasonal_factor": {"winter": 0.8, "summer": 1.3, "monsoon": 1.0}},
            "potato": {"base": 25, "volatility": 0.2, "seasonal_factor": {"winter": 0.9, "summer": 1.1, "monsoon": 1.0}},
            "fish": {"base": 250, "volatility": 0.2, "seasonal_factor": {"winter": 1.1, "summer": 0.9, "monsoon": 1.2}},
            "rice": {"base": 45, "volatility": 0.1, "seasonal_factor": {"winter": 1.0, "summer": 1.0, "monsoon": 0.95}},
            "wheat": {"base": 40, "volatility": 0.15, "seasonal_factor": {"winter": 0.9, "summer": 1.1, "monsoon": 1.0}},
            "carrot": {"base": 40, "volatility": 0.25, "seasonal_factor": {"winter": 0.8, "summer": 1.2, "monsoon": 1.1}},
            "cabbage": {"base": 20, "volatility": 0.3, "seasonal_factor": {"winter": 0.7, "summer": 1.3, "monsoon": 1.0}},
            "cauliflower": {"base": 35, "volatility": 0.35, "seasonal_factor": {"winter": 0.7, "summer": 1.4, "monsoon": 1.1}}
        }
    
    def call_llm_chat(self, messages: List[Dict[str, str]], max_tokens: int = 300) -> str:
        """Call HuggingFace Router for chat completion"""
        if not self.hf_token:
            raise Exception("HF_TOKEN is missing from environment")
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_new_tokens": max_tokens,
        }
        
        headers = {
            "Authorization": f"Bearer {self.hf_token}",
            "Content-Type": "application/json",
        }
        
        resp = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
        if resp.status_code != 200:
            raise Exception(f"HF API error {resp.status_code}: {resp.text}")
        
        data = resp.json()
        
        try:
            choices = data.get("choices")
            if choices and len(choices) > 0:
                message = choices[0].get("message", {})
                content = message.get("content", "")
                return content.strip()
            return json.dumps(data)
        except Exception as e:
            raise Exception(f"Unexpected response format: {e}")
    
    def get_current_season(self) -> str:
        """Determine current season based on month"""
        month = datetime.now().month
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "summer"
        elif month in [6, 7, 8, 9]:
            return "monsoon"
        else:
            return "winter"  # Oct-Nov
    
    def calculate_price_range(self, product: str, location: str) -> Dict:
        """Calculate realistic price range for a product in a location"""
        product_lower = product.lower()
        location_lower = location.lower()
        
        # Get base price data
        if product_lower not in self.product_base_prices:
            # Use AI to estimate price for unknown products
            return self.ai_estimate_price(product, location)
        
        product_data = self.product_base_prices[product_lower]
        base_price = product_data["base"]
        volatility = product_data["volatility"]
        seasonal_factors = product_data["seasonal_factor"]
        
        # Apply location multiplier
        location_data = self.market_data.get(location_lower, {"price_multiplier": 1.0, "markets": ["Local Market"]})
        location_multiplier = location_data["price_multiplier"]
        
        # Apply seasonal factor
        current_season = self.get_current_season()
        seasonal_multiplier = seasonal_factors.get(current_season, 1.0)
        
        # Calculate adjusted base price
        adjusted_base = base_price * location_multiplier * seasonal_multiplier
        
        # Add some randomness for market volatility
        random_factor = random.uniform(0.9, 1.1)
        final_base = adjusted_base * random_factor
        
        # Calculate range
        price_spread = final_base * volatility
        min_price = max(1, final_base - price_spread)
        max_price = final_base + price_spread
        
        # Generate confidence score
        confidence = random.uniform(0.75, 0.95)
        
        return {
            "minimum": round(min_price, 2),
            "maximum": round(max_price, 2),
            "average": round(final_base, 2),
            "confidence": round(confidence, 2),
            "currency": "INR",
            "unit": "kg"
        }
    
    def ai_estimate_price(self, product: str, location: str) -> Dict:
        """Use AI to estimate price for unknown products"""
        try:
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a market price analyst for Indian agricultural products. "
                        "Provide realistic price estimates in INR per kg. "
                        "Respond with only a JSON object containing: "
                        '{"minimum": number, "maximum": number, "average": number, "confidence": 0.6}'
                    )
                },
                {
                    "role": "user",
                    "content": f"Estimate the current market price range for {product} in {location}, India. Consider seasonal factors and local market conditions."
                }
            ]
            
            response = self.call_llm_chat(messages, max_tokens=150)
            
            # Try to parse JSON response
            try:
                price_data = json.loads(response)
                price_data["currency"] = "INR"
                price_data["unit"] = "kg"
                return price_data
            except json.JSONDecodeError:
                # Fallback to default estimation
                return {
                    "minimum": 20,
                    "maximum": 50,
                    "average": 35,
                    "confidence": 0.6,
                    "currency": "INR",
                    "unit": "kg"
                }
                
        except Exception:
            # Fallback pricing
            return {
                "minimum": 20,
                "maximum": 50,
                "average": 35,
                "confidence": 0.5,
                "currency": "INR",
                "unit": "kg"
            }
    
    def get_price_discovery(self, product: str, location: str = "chennai") -> Dict:
        """Main price discovery function"""
        try:
            price_range = self.calculate_price_range(product, location)
            location_data = self.market_data.get(location.lower(), {"markets": ["Local Market"]})
            
            # Generate mock historical trends
            trends = {
                "daily": f"{random.choice(['+', '-'])}{random.randint(1, 5)}%",
                "weekly": f"{random.choice(['+', '-'])}{random.randint(2, 15)}%",
                "monthly": f"{random.choice(['+', '-'])}{random.randint(5, 25)}%"
            }
            
            # Generate last updated time (within last 4 hours)
            last_updated = datetime.now() - timedelta(hours=random.randint(1, 4))
            
            return {
                "success": True,
                "product": product.title(),
                "location": location.title(),
                "price_range": price_range,
                "sources": ["AGMARKNET", "Regional Market Data", "Local Traders"],
                "markets": location_data["markets"],
                "trends": trends,
                "last_updated": last_updated.isoformat(),
                "season": self.get_current_season(),
                "quality_grades": ["Grade A", "Grade B", "Grade C"],
                "factors_affecting_price": [
                    "Seasonal demand",
                    "Transportation costs", 
                    "Storage conditions",
                    "Market competition"
                ]
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "product": product,
                "location": location
            }
    
    def get_supported_products(self) -> List[str]:
        """Return list of supported products"""
        return list(self.product_base_prices.keys())
    
    def get_supported_locations(self) -> List[str]:
        """Return list of supported locations"""
        return list(self.market_data.keys())