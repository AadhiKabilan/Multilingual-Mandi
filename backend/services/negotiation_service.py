# backend/services/negotiation_service.py
import os
import json
import requests
import random
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

class NegotiationService:
    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN")
        self.model = os.getenv("MODEL", "deepseek-ai/DeepSeek-V3.2:novita")
        self.api_url = "https://router.huggingface.co/v1/chat/completions"
        
        # Cultural negotiation patterns for different languages
        self.cultural_patterns = {
            "english": {
                "respectful_terms": ["Sir", "Madam", "Please", "Thank you"],
                "negotiation_style": "direct but polite",
                "common_phrases": ["fair price", "good quality", "reasonable offer"]
            },
            "hindi": {
                "respectful_terms": ["भाई साहब", "जी", "आप", "धन्यवाद"],
                "negotiation_style": "relationship-based with respect",
                "common_phrases": ["उचित दाम", "अच्छी क्वालिटी", "सही भाव"]
            },
            "tamil": {
                "respectful_terms": ["அண்ணா", "அக்का", "சார்", "நன்றி"],
                "negotiation_style": "respectful with family terms",
                "common_phrases": ["நல்ல விலை", "நல்ல குணம்", "சரியான விலை"]
            },
            "bengali": {
                "respectful_terms": ["দাদা", "দিদি", "স্যার", "ধন্যবাদ"],
                "negotiation_style": "warm and respectful",
                "common_phrases": ["ভালো দাম", "ভালো মান", "উচিত দাম"]
            }
        }
        
        # Negotiation strategies
        self.strategies = [
            "market_price_reference",
            "quality_emphasis", 
            "quantity_discount",
            "relationship_building",
            "seasonal_factor",
            "competition_comparison"
        ]
    
    def call_llm_chat(self, messages: List[Dict[str, str]], max_tokens: int = 400) -> str:
        """Call HuggingFace Router for chat completion"""
        if not self.hf_token:
            raise Exception("HF_TOKEN is missing from environment")
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.7,  # Higher temperature for more creative responses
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
    
    def calculate_fair_price(self, buyer_offer: float, vendor_price: float, market_price: float) -> float:
        """Calculate a fair negotiation price"""
        # Weighted average favoring market price
        fair_price = (market_price * 0.5 + buyer_offer * 0.2 + vendor_price * 0.3)
        
        # Ensure it's within reasonable bounds
        min_acceptable = min(buyer_offer, vendor_price) * 0.9
        max_acceptable = max(buyer_offer, vendor_price) * 1.1
        
        return max(min_acceptable, min(fair_price, max_acceptable))
    
    def get_negotiation_strategy(self, buyer_offer: float, vendor_price: float, market_price: float) -> str:
        """Determine the best negotiation strategy"""
        price_gap = abs(vendor_price - buyer_offer)
        market_position = (market_price - buyer_offer) / (vendor_price - buyer_offer) if vendor_price != buyer_offer else 0.5
        
        if price_gap < market_price * 0.1:  # Small gap
            return "relationship_building"
        elif buyer_offer < market_price * 0.8:  # Buyer offer too low
            return "market_price_reference"
        elif vendor_price > market_price * 1.2:  # Vendor price too high
            return "competition_comparison"
        elif market_position < 0.3:  # Market closer to buyer
            return "quality_emphasis"
        else:
            return "quantity_discount"
    
    def generate_negotiation_response(self, 
                                    product: str,
                                    location: str,
                                    buyer_offer: float,
                                    vendor_price: float,
                                    market_price: float,
                                    language: str = "english") -> Dict:
        """Generate AI-powered negotiation suggestions"""
        try:
            # Calculate fair price and strategy
            fair_price = self.calculate_fair_price(buyer_offer, vendor_price, market_price)
            strategy = self.get_negotiation_strategy(buyer_offer, vendor_price, market_price)
            
            # Get cultural context
            cultural_info = self.cultural_patterns.get(language.lower(), self.cultural_patterns["english"])
            
            # Create context for AI
            context = f"""
            Product: {product}
            Location: {location}
            Buyer Offer: ₹{buyer_offer}
            Vendor Expected: ₹{vendor_price}
            Market Price: ₹{market_price}
            Fair Price: ₹{fair_price:.2f}
            Strategy: {strategy}
            Language: {language}
            Cultural Style: {cultural_info['negotiation_style']}
            """
            
            messages = [
                {
                    "role": "system",
                    "content": (
                        f"You are a culturally-aware negotiation assistant for Indian markets. "
                        f"Generate negotiation responses in {language} that are respectful, "
                        f"culturally appropriate, and help both parties reach a fair agreement. "
                        f"Use the {cultural_info['negotiation_style']} approach. "
                        f"Respond with a JSON object containing: "
                        f"{{\"buyer_suggestion\": \"text\", \"vendor_suggestion\": \"text\", "
                        f"\"counter_offer\": number, \"justification\": \"text\", \"fairness_score\": number}}"
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Help negotiate for {product} in {location}. "
                        f"Buyer offers ₹{buyer_offer}, vendor wants ₹{vendor_price}, "
                        f"market price is ₹{market_price}. "
                        f"Suggest fair responses for both parties in {language}."
                    )
                }
            ]
            
            response = self.call_llm_chat(messages, max_tokens=500)
            
            # Try to parse JSON response
            try:
                negotiation_data = json.loads(response)
                
                # Add additional context
                negotiation_data.update({
                    "strategy_used": strategy,
                    "market_context": {
                        "product": product,
                        "location": location,
                        "market_price": market_price,
                        "price_gap": abs(vendor_price - buyer_offer),
                        "gap_percentage": round((abs(vendor_price - buyer_offer) / market_price) * 100, 1)
                    },
                    "cultural_notes": {
                        "language": language,
                        "style": cultural_info["negotiation_style"],
                        "respectful_terms": cultural_info["respectful_terms"][:2]
                    },
                    "tips": self.get_negotiation_tips(strategy, language)
                })
                
                return {
                    "success": True,
                    "data": negotiation_data
                }
                
            except json.JSONDecodeError:
                # Fallback response
                return self.generate_fallback_response(
                    product, buyer_offer, vendor_price, fair_price, language
                )
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "data": self.generate_fallback_response(
                    product, buyer_offer, vendor_price, 
                    (buyer_offer + vendor_price) / 2, language
                )
            }
    
    def generate_fallback_response(self, product: str, buyer_offer: float, 
                                 vendor_price: float, fair_price: float, language: str) -> Dict:
        """Generate fallback negotiation response when AI fails"""
        responses = {
            "english": {
                "buyer_suggestion": f"The market rate for {product} is around ₹{fair_price:.0f}. Could we settle at this fair price?",
                "vendor_suggestion": f"This is good quality {product}. Considering the market rate, ₹{fair_price:.0f} would be reasonable.",
                "justification": "Based on current market conditions and quality"
            },
            "hindi": {
                "buyer_suggestion": f"{product} का बाजार भाव ₹{fair_price:.0f} है। क्या इस उचित दाम में हो सकता है?",
                "vendor_suggestion": f"यह अच्छी क्वालिटी का {product} है। बाजार भाव देखते हुए ₹{fair_price:.0f} ठीक रहेगा।",
                "justification": "वर्तमान बाजार स्थिति और गुणवत्ता के आधार पर"
            },
            "tamil": {
                "buyer_suggestion": f"{product} சந்தை விலை ₹{fair_price:.0f} இருக்கு। இந்த நியாயமான விலையில் முடிக்கலாமா?",
                "vendor_suggestion": f"இது நல்ல குணமான {product}. சந்தை விலை பார்த்தா ₹{fair_price:.0f} சரியா இருக்கும்.",
                "justification": "தற்போதைய சந்தை நிலவரம் மற்றும் தரத்தின் அடிப்படையில்"
            }
        }
        
        lang_response = responses.get(language.lower(), responses["english"])
        
        return {
            "buyer_suggestion": lang_response["buyer_suggestion"],
            "vendor_suggestion": lang_response["vendor_suggestion"],
            "counter_offer": round(fair_price, 2),
            "justification": lang_response["justification"],
            "fairness_score": 75,
            "strategy_used": "market_price_reference"
        }
    
    def get_negotiation_tips(self, strategy: str, language: str) -> List[str]:
        """Get negotiation tips based on strategy and language"""
        tips_db = {
            "english": {
                "market_price_reference": [
                    "Reference current market rates",
                    "Show price comparison data",
                    "Emphasize fair market value"
                ],
                "quality_emphasis": [
                    "Highlight product quality",
                    "Mention freshness and grade",
                    "Compare with premium products"
                ],
                "quantity_discount": [
                    "Negotiate bulk purchase discounts",
                    "Offer to buy more for better rates",
                    "Discuss long-term business relationship"
                ]
            },
            "hindi": {
                "market_price_reference": [
                    "बाजार भाव का संदर्भ दें",
                    "दाम की तुलना दिखाएं",
                    "उचित बाजार मूल्य पर जोर दें"
                ],
                "quality_emphasis": [
                    "उत्पाद की गुणवत्ता पर जोर दें",
                    "ताजगी और ग्रेड का जिक्र करें",
                    "प्रीमियम उत्पादों से तुलना करें"
                ]
            },
            "tamil": {
                "market_price_reference": [
                    "சந்தை விலையை குறிப்பிடுங்கள்",
                    "விலை ஒப்பீட்டு தரவு காட்டுங்கள்",
                    "நியாயமான சந்தை மதிப்பை வலியுறுத்துங்கள்"
                ],
                "quality_emphasis": [
                    "தயாரிப்பு தரத்தை முன்னிலைப்படுத்துங்கள்",
                    "புத்துணர்வு மற்றும் தரத்தை குறிப்பிடுங்கள்",
                    "பிரீமியம் தயாரிப்புகளுடன் ஒப்பிடுங்கள்"
                ]
            }
        }
        
        lang_tips = tips_db.get(language.lower(), tips_db["english"])
        return lang_tips.get(strategy, lang_tips.get("market_price_reference", []))
    
    def get_supported_languages(self) -> List[str]:
        """Return list of supported languages for negotiation"""
        return list(self.cultural_patterns.keys())
    
    def get_negotiation_strategies(self) -> List[str]:
        """Return list of available negotiation strategies"""
        return self.strategies