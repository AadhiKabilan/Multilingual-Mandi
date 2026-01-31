# backend/services/translation_service.py
import os
import json
import requests
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()

class TranslationService:
    def __init__(self):
        self.hf_token = os.getenv("HF_TOKEN")
        self.model = os.getenv("MODEL", "deepseek-ai/DeepSeek-V3.2:novita")
        self.api_url = "https://router.huggingface.co/v1/chat/completions"
        
        # Language mappings for better context
        self.language_contexts = {
            "tamil": "Tamil (தமிழ்) - South Indian language",
            "hindi": "Hindi (हिंदी) - North Indian language", 
            "english": "English - International language",
            "bengali": "Bengali (বাংলা) - East Indian language",
            "telugu": "Telugu (తెలుగు) - South Indian language",
            "marathi": "Marathi (मराठी) - West Indian language"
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
    
    def translate_text(self, text: str, target_language: str, source_language: str = "auto") -> Dict:
        """Translate text with market context awareness"""
        try:
            # Get language context
            target_context = self.language_contexts.get(target_language.lower(), target_language)
            
            messages = [
                {
                    "role": "system",
                    "content": (
                        "You are a professional translation assistant specialized for Indian agricultural markets. "
                        "Preserve trade vocabulary, market terms, and cultural context. "
                        "Keep translations natural and appropriate for local market interactions. "
                        "Only return the translated text, nothing else."
                    )
                },
                {
                    "role": "user",
                    "content": f"Translate this text to {target_context}:\n\n{text}"
                }
            ]
            
            translated = self.call_llm_chat(messages, max_tokens=200)
            
            return {
                "success": True,
                "translated_text": translated,
                "source_language": source_language,
                "target_language": target_language,
                "confidence": 0.85  # Mock confidence score
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "translated_text": text  # Fallback to original
            }
    
    def detect_language(self, text: str) -> str:
        """Detect language of input text"""
        try:
            messages = [
                {
                    "role": "system",
                    "content": "You are a language detection assistant. Respond with only the language name in English (e.g., 'Tamil', 'Hindi', 'English')."
                },
                {
                    "role": "user",
                    "content": f"What language is this text: {text}"
                }
            ]
            
            detected = self.call_llm_chat(messages, max_tokens=50)
            return detected.lower().strip()
            
        except Exception:
            return "unknown"
    
    def get_supported_languages(self) -> List[str]:
        """Return list of supported languages"""
        return list(self.language_contexts.keys())