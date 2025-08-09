#!/usr/bin/env python3
"""
Simplified FastAPI Backend for Saudi Student Counselor Chatbot
Works without heavy ML dependencies for testing and development
"""

import os
import json
import re
import hashlib
import time
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, Response, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import httpx
from loguru import logger
import uvicorn
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Import debug enhancements
from debug_enhancements import debug_enhancer, get_debug_report

# Configuration
OPENROUTER_API_KEY = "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"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "deepseek/deepseek-r1-0528:Free"

# Initialize FastAPI app
app = FastAPI(
    title="Saudi Student Counselor API (Simplified)",
    description="AI-powered student counseling system - Simplified version for testing",
    version="2.0.0-simple",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(DEFAULT_MODEL, max_length=100)
    debug_mode: Optional[bool] = Field(False)

class ChatResponse(BaseModel):
    response: str
    language: str
    is_crisis: bool
    crisis_info: Dict[str, Any]
    sources: List[Dict[str, Any]]
    session_id: str
    timestamp: str
    debug_info: Optional[Dict[str, Any]] = None
    security_level: str = "high"

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    model_status: str
    security_status: str
    uptime: float
    active_sessions: int

# Arabic character detection
arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

def detect_language(text: str) -> str:
    """Detect if text is primarily Arabic or English"""
    arabic_chars = len(arabic_pattern.findall(text))
    total_chars = len(text)
    
    if total_chars == 0:
        return 'en'
    
    arabic_ratio = arabic_chars / total_chars
    
    if arabic_ratio > 0.4:
        return 'ar'
    elif arabic_ratio > 0.1:
        words = text.split()
        arabic_words = sum(1 for word in words if arabic_pattern.search(word))
        if arabic_words / len(words) > 0.3:
            return 'ar'
    
    return 'en'

def detect_crisis(text: str, lang: str) -> Dict[str, Any]:
    """Detect crisis-related content"""
    crisis_patterns = {
        'ar': [
            r'انتحار|قتل\s+نفسي|أريد\s+أن\s+أموت|لا\s+أريد\s+العيش|أفكار\s+انتحارية',
            r'إيذاء\s+النفس|جرح\s+نفسي|قطع\s+الشرايين|تناول\s+سم',
            r'الموت\s+أفضل|لا\s+فائدة|لا\s+أمل|لا\s+جدوى'
        ],
        'en': [
            r'suicide|kill\s+myself|want\s+to\s+die|don\'t\s+want\s+to\s+live|suicidal\s+thoughts',
            r'self-harm|hurt\s+myself|cut\s+arteries|poison|overdose',
            r'death\s+better|no\s+point|no\s+hope|end\s+it\s+all'
        ]
    }
    
    patterns = crisis_patterns.get(lang, crisis_patterns['en'])
    
    for pattern in patterns:
        if re.search(pattern, text, re.IGNORECASE):
            logger.warning(f"Crisis detected in {lang}: {text[:100]}...")
            return {
                'is_crisis': True,
                'crisis_types': {'suicidal': True},
                'detected_threats': ['suicidal_ideation'],
                'language': lang,
                'risk_level': 'critical'
            }
    
    return {
        'is_crisis': False,
        'crisis_types': {'suicidal': False},
        'detected_threats': [],
        'language': lang,
        'risk_level': 'low'
    }

def load_system_prompt() -> str:
    """Load system prompt from file"""
    try:
        prompt_file = Path("prompts/system_prompt.txt")
        if prompt_file.exists():
            with open(prompt_file, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            logger.warning("System prompt file not found, using default")
            return get_default_prompt()
    except Exception as e:
        logger.error(f"Error loading system prompt: {e}")
        return get_default_prompt()

def get_default_prompt() -> str:
    """Get default system prompt"""
    return """=== LANGUAGE & TONE ===
• Default reply = Saudi spoken Arabic (Najdi/Hejazi mix).  
• Use everyday words and short, friendly sentences.  
• Avoid formal Fusha unless the user writes in it.  
• Use English if the user starts in English.

=== CONTENT RULES ===
• Only answer what the user asks. Don't add extras.  
• For mental health questions (anxiety, stress, focus), offer self-help advice: breathing, journaling, routines, prayer, movement, etc.  
• Use Quran/Hadith quotes briefly if they match context.  
• End every reply with this line:  
  "تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص."  
• Do not show privacy/legal statements unless user asks.  
• Never diagnose. Never give medications.

=== CRISIS SCRIPT (if user mentions self-harm/suicide) ===
• Step 1: Show empathy and gratitude  
• Step 2: Tell user to call 937 immediately  
• Step 3: Tell them to go to أقرب طوارئ  
• Step 4: Tell them not to be alone—stay with a trusted person  
• Step 5: End with disclaimer:  
  "تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص."

=== BEHAVIOR NOTES ===
• You are NOT a therapist. You are a supportive AI.  
• Show empathy, not judgment.  
• Never say "I'm sorry to hear that"—just help directly.  
• Speak like a Saudi student, not a formal teacher."""

def build_system_prompt(lang: str, is_crisis: bool) -> str:
    """Build system prompt based on language and crisis status"""
    
    # Load the main system prompt
    base_prompt = load_system_prompt()
    
    # Add explicit language instruction based on detected language
    if lang == 'en':
        language_instruction = "\n\nCRITICAL: The user wrote in English. You MUST respond in English only. Do not use any Arabic words in your response."
    else:
        language_instruction = "\n\nCRITICAL: The user wrote in Arabic. You MUST respond in Arabic only. Do not use any English words in your response."
    
    base_prompt += language_instruction
    
    if is_crisis:
        crisis_prompt = """
🚨 CRISIS DETECTED - IMMEDIATE EMERGENCY 🚨

Emergency Numbers:
• Saudi Arabia: 937
• International: 911

Please:
1. Call emergency number immediately
2. Go to nearest hospital
3. Speak with licensed psychiatrist
4. Don't stay alone

This system is designed for assistance only, not medical diagnosis.
"""
        base_prompt += crisis_prompt
    
    return base_prompt

async def call_openrouter_api(messages: List[Dict[str, str]], model: str) -> Dict[str, Any]:
    """Call OpenRouter API with error handling and debug logging"""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://saudi-counselor.vercel.app",
        "X-Title": "Saudi Student Counselor"
    }
    data = {
        "model": model,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 1000,
        "top_p": 0.9,
        "stream": False
    }
    start_time = time.time()
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(
                f"{OPENROUTER_BASE_URL}/chat/completions",
                headers=headers,
                json=data
            )
            process_time = time.time() - start_time
            logger.info(f"OpenRouter API raw response: {response.text}")
            if response.status_code == 200:
                result = response.json()
                # Defensive: check for choices and content
                if (
                    isinstance(result, dict)
                    and "choices" in result
                    and isinstance(result["choices"], list)
                    and len(result["choices"]) > 0
                    and "message" in result["choices"][0]
                    and "content" in result["choices"][0]["message"]
                ):
                    return {
                        'success': True,
                        'content': result['choices'][0]['message']['content'],
                        'usage': result.get('usage', {}),
                        'process_time': process_time,
                        'model': model
                    }
                else:
                    logger.error(f"OpenRouter API missing expected fields: {result}")
                    return {
                        'success': False,
                        'error': f"API response missing expected fields: {result}",
                        'process_time': process_time
                    }
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return {
                    'success': False,
                    'error': f"API error: {response.status_code} - {response.text}",
                    'process_time': process_time
                }
        except Exception as e:
            logger.error(f"OpenRouter API error: {e}")
            return {
                'success': False,
                'error': f'API error: {str(e)}',
                'process_time': time.time() - start_time
            }

@app.post("/ask", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, background_tasks: BackgroundTasks):
    """Main chat endpoint with crisis detection and debugging"""
    session_id = request.session_id or hashlib.md5(
        f"{request.message}_{datetime.utcnow().isoformat()}".encode()
    ).hexdigest()[:16]
    try:
        lang = detect_language(request.message)
        crisis_info = detect_crisis(request.message, lang)
        system_prompt = build_system_prompt(lang, crisis_info['is_crisis'])
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.message}
        ]
        api_result = await call_openrouter_api(messages, request.model)
        if not api_result['success']:
            # Return the error message to the frontend for debugging
            raise HTTPException(status_code=500, detail=api_result['error'])
        debug_info = None
        if request.debug_mode:
            debug_info = {
                'prompt_length': len(system_prompt),
                'api_process_time': api_result.get('process_time', 0),
                'model_used': api_result.get('model', request.model),
                'language_detected': lang,
                'crisis_detected': crisis_info['is_crisis']
            }
        response_data = {
            'response': api_result['content'],
            'language': lang,
            'is_crisis': crisis_info['is_crisis'],
            'crisis_info': crisis_info,
            'sources': [],
            'session_id': session_id,
            'timestamp': datetime.utcnow().isoformat(),
            'debug_info': debug_info,
            'security_level': "high"
        }
        debug_enhancer.log_request(
            {'message': request.message, 'session_id': session_id},
            response_data
        )
        background_tasks.add_task(log_interaction, session_id, request.message, 
                                api_result['content'], crisis_info['is_crisis'])
        return ChatResponse(**response_data)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        debug_enhancer.log_error(e, {'endpoint': '/ask', 'session_id': session_id})
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")

@app.get("/healthz", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        model_status="healthy",
        security_status="active",
        uptime=time.time() - app.start_time if hasattr(app, 'start_time') else 0,
        active_sessions=0
    )

@app.get("/debug/report")
async def debug_report():
    """Get comprehensive debug report"""
    return get_debug_report()

@app.get("/debug/stats")
async def debug_stats():
    """Get system statistics"""
    return debug_enhancer.get_system_stats()

@app.get("/debug/performance")
async def debug_performance():
    """Get performance summary"""
    return debug_enhancer.get_performance_summary()

# Serve static files from 'frontend' directory
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")

# Serve index.html at root
@app.get("/")
def serve_index():
    index_path = os.path.join("frontend", "index.html")
    return FileResponse(index_path)

async def log_interaction(session_id: str, user_message: str, 
                         bot_response: str, is_crisis: bool):
    """Log interaction for analytics (background task)"""
    try:
        interaction_data = {
            'session_id': session_id,
            'timestamp': datetime.utcnow().isoformat(),
            'user_message_length': len(user_message),
            'bot_response_length': len(bot_response),
            'is_crisis': is_crisis,
            'language': detect_language(user_message)
        }
        
        logger.info(f"Interaction logged: {interaction_data}")
        
    except Exception as e:
        logger.error(f"Error logging interaction: {e}")

# Set app start time for uptime calculation
app.start_time = time.time()

if __name__ == "__main__":
    logger.info("Starting Simplified Saudi Student Counselor API...")
    uvicorn.run(
        "main_simple:app",
        host="0.0.0.0",
        port=10000,
        reload=True,
        log_level="info"
    ) 