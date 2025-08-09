#!/usr/bin/env python3
"""
Enhanced FastAPI Backend for Saudi Student Counselor Chatbot
Includes comprehensive debugging, security integration, and improved functionality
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
import chromadb
from chromadb.config import Settings
from loguru import logger
import uvicorn

# Import custom modules
from prompts.enhanced_system_prompt import EnhancedSystemPromptBuilder, CounselingApproach
from safety import SafetyFilter
from security.prompt_protection import secure_chat_request, prompt_protector

# Enhanced Configuration
OPENROUTER_API_KEY = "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"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "mistralai/mistral-7b-instruct"

# Initialize FastAPI app with enhanced configuration
app = FastAPI(
    title="Enhanced Saudi Student Counselor API",
    description="Advanced AI-powered student counseling system with comprehensive security and Islamic guidance",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Enhanced CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize enhanced components
enhanced_prompt_builder = EnhancedSystemPromptBuilder()
safety_filter = SafetyFilter()

# Enhanced ChromaDB initialization with error handling
try:
    chroma_client = chromadb.PersistentClient(
        path="./vectordb",
        settings=Settings(anonymized_telemetry=False)
    )
    collection = chroma_client.get_collection("saudi_counselor_chunks")
    logger.info("Enhanced ChromaDB collection loaded successfully")
except Exception as e:
    logger.error(f"Failed to load ChromaDB: {e}")
    collection = None

# Enhanced Pydantic models
class EnhancedChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(DEFAULT_MODEL, max_length=100)
    approach: Optional[str] = Field(None, max_length=50)
    debug_mode: Optional[bool] = Field(False)

class EnhancedChatResponse(BaseModel):
    response: str
    language: str
    is_crisis: bool
    crisis_info: Dict[str, Any]
    sources: List[Dict[str, Any]]
    session_id: str
    timestamp: str
    debug_info: Optional[Dict[str, Any]] = None
    security_level: str = "high"

class EnhancedFeedbackRequest(BaseModel):
    session_id: str
    rating: int = Field(..., ge=1, le=5)
    feedback: Optional[str] = Field(None, max_length=1000)
    helpful: bool
    category: Optional[str] = Field(None, max_length=50)

class EnhancedHealthResponse(BaseModel):
    status: str
    timestamp: str
    vectordb_status: str
    model_status: str
    security_status: str
    uptime: float
    memory_usage: Optional[float] = None
    active_sessions: int

# Enhanced PII Stripping function
def enhanced_strip_pii(text: str) -> str:
    """Enhanced PII removal with more comprehensive patterns"""
    # Email patterns
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', text)
    
    # Phone patterns (Saudi and international)
    text = re.sub(r'\+966\s?\d{9}', '[PHONE]', text)
    text = re.sub(r'05\d{8}', '[PHONE]', text)
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', text)
    
    # Names (Arabic and English)
    text = re.sub(r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b', '[NAME]', text)
    text = re.sub(r'\b[\u0600-\u06FF\s]+\b', '[ARABIC_NAME]', text)
    
    # Addresses
    text = re.sub(r'\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd)', '[ADDRESS]', text)
    
    # Student IDs and academic information
    text = re.sub(r'\b\d{10}\b', '[STUDENT_ID]', text)
    text = re.sub(r'\b[A-Z]{2,3}\d{6}\b', '[ACADEMIC_ID]', text)
    
    # Financial information
    text = re.sub(r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b', '[CARD_NUMBER]', text)
    
    return text

# Enhanced logging middleware
@app.middleware("http")
async def enhanced_log_requests(request: Request, call_next):
    """Enhanced request logging with detailed metrics"""
    start_time = time.time()
    request_id = hashlib.md5(f"{request.url}{start_time}".encode()).hexdigest()[:8]
    
    # Log request details
    body = await request.body()
    stripped_body = enhanced_strip_pii(body.decode() if body else "")
    
    logger.info(f"Request {request_id}: {request.method} {request.url} - Body: {stripped_body}")
    
    # Process request
    response = await call_next(request)
    
    # Calculate metrics
    process_time = time.time() - start_time
    response_size = len(response.body) if hasattr(response, 'body') else 0
    
    # Log response details
    logger.info(f"Response {request_id}: {response.status_code} - Time: {process_time:.3f}s - Size: {response_size} bytes")
    
    # Add performance headers
    response.headers["X-Process-Time"] = str(process_time)
    response.headers["X-Request-ID"] = request_id
    
    return response

# Enhanced RAG retrieval function
async def enhanced_retrieve_relevant_docs(query: str, top_k: int = 4, 
                                       filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
    """Enhanced document retrieval with filtering and scoring"""
    if not collection:
        logger.warning("ChromaDB collection not available")
        return []
    
    try:
        # Prepare query with enhanced parameters
        query_params = {
            "query_texts": [query],
            "n_results": top_k,
            "include": ["documents", "metadatas", "distances"]
        }
        
        # Add filters if provided
        if filters:
            query_params["where"] = filters
        
        results = collection.query(**query_params)
        
        docs = []
        for i in range(len(results['documents'][0])):
            doc = {
                'text': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i],
                'relevance_score': 1 - results['distances'][0][i]  # Convert distance to relevance
            }
            docs.append(doc)
        
        # Sort by relevance score
        docs.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        logger.info(f"Enhanced retrieval: {len(docs)} documents for query with filters: {filters}")
        return docs
        
    except Exception as e:
        logger.error(f"Error in enhanced document retrieval: {e}")
        return []

# Enhanced OpenRouter API call
async def enhanced_call_openrouter_api(messages: List[Dict[str, str]], model: str,
                                     temperature: float = 0.7, max_tokens: int = 1000) -> Dict[str, Any]:
    """Enhanced OpenRouter API call with better error handling and metrics"""
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://saudi-counselor.vercel.app",
        "X-Title": "Enhanced Saudi Student Counselor"
    }
    
    data = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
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
            
            if response.status_code == 200:
                result = response.json()
                return {
                    'success': True,
                    'content': result['choices'][0]['message']['content'],
                    'usage': result.get('usage', {}),
                    'process_time': process_time,
                    'model': model
                }
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                return {
                    'success': False,
                    'error': f"API error: {response.status_code}",
                    'process_time': process_time
                }
                
        except httpx.TimeoutException:
            logger.error("OpenRouter API timeout")
            return {
                'success': False,
                'error': 'API timeout',
                'process_time': time.time() - start_time
            }
        except Exception as e:
            logger.error(f"OpenRouter API error: {e}")
            return {
                'success': False,
                'error': f'API error: {str(e)}',
                'process_time': time.time() - start_time
            }

# Enhanced main chat endpoint
@app.post("/ask", response_model=EnhancedChatResponse)
async def enhanced_chat_endpoint(request: EnhancedChatRequest, background_tasks: BackgroundTasks):
    """Enhanced chat endpoint with comprehensive features"""
    
    # Generate session ID if not provided
    session_id = request.session_id or hashlib.md5(
        f"{request.message}_{datetime.utcnow().isoformat()}".encode()
    ).hexdigest()[:16]
    
    # Get client IP for security
    client_ip = "127.0.0.1"  # In production, get from request
    
    try:
        # Security check with enhanced protection
        security_result = secure_chat_request(request.message, client_ip, request.model)
        
        if not security_result['success']:
            raise HTTPException(status_code=400, detail=security_result['error'])
        
        # Safety check
        if not safety_filter.is_safe(request.message):
            raise HTTPException(status_code=400, detail="Inappropriate content detected")
        
        # Determine counseling approach
        approach = None
        if request.approach:
            try:
                approach = CounselingApproach(request.approach)
            except ValueError:
                approach = CounselingApproach.ISLAMIC_INTEGRATIVE
        
        # Enhanced document retrieval with filtering
        filters = None
        if approach == CounselingApproach.ISLAMIC_INTEGRATIVE:
            filters = {"category": "cultural"}
        elif approach == CounselingApproach.COGNITIVE_BEHAVIORAL:
            filters = {"category": "clinical"}
        
        retrieved_docs = await enhanced_retrieve_relevant_docs(request.message, filters=filters)
        
        # Build enhanced prompt
        prompt_result = enhanced_prompt_builder.build_full_enhanced_prompt(
            request.message, retrieved_docs, approach
        )
        
        # Prepare messages for API
        messages = [
            {"role": "system", "content": prompt_result['system_prompt']},
            {"role": "user", "content": request.message}
        ]
        
        # Enhanced API call
        api_result = await enhanced_call_openrouter_api(messages, request.model)
        
        if not api_result['success']:
            raise HTTPException(status_code=500, detail=api_result['error'])
        
        # Post-process response
        response_text = safety_filter.filter_response(api_result['content'])
        
        # Prepare sources with enhanced information
        sources = []
        for doc in retrieved_docs:
            sources.append({
                'source': doc['metadata'].get('source', 'unknown'),
                'category': doc['metadata'].get('category', 'unknown'),
                'text': doc['text'][:200] + "..." if len(doc['text']) > 200 else doc['text'],
                'relevance_score': doc.get('relevance_score', 0.0)
            })
        
        # Prepare debug information if requested
        debug_info = None
        if request.debug_mode:
            debug_info = {
                'prompt_length': len(prompt_result['system_prompt']),
                'documents_retrieved': len(retrieved_docs),
                'api_process_time': api_result.get('process_time', 0),
                'model_used': api_result.get('model', request.model),
                'approach_used': approach.value if approach else None,
                'security_level': security_result.get('security_level', 'high')
            }
        
        # Background task for analytics
        background_tasks.add_task(log_interaction, session_id, request.message, 
                                response_text, prompt_result['is_crisis'])
        
        return EnhancedChatResponse(
            response=response_text,
            language=prompt_result['user_language'],
            is_crisis=prompt_result['is_crisis'],
            crisis_info=prompt_result.get('crisis_info', {}),
            sources=sources,
            session_id=session_id,
            timestamp=datetime.utcnow().isoformat(),
            debug_info=debug_info,
            security_level=security_result.get('security_level', 'high')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in enhanced chat endpoint: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Enhanced health check endpoint
@app.get("/healthz", response_model=EnhancedHealthResponse)
async def enhanced_health_check():
    """Enhanced health check with detailed system status"""
    import psutil
    
    vectordb_status = "healthy" if collection else "unavailable"
    model_status = "healthy"  # Could add model availability check
    security_status = "active"
    
    # Get system metrics
    memory_usage = psutil.virtual_memory().percent if hasattr(psutil, 'virtual_memory') else None
    uptime = time.time() - app.start_time if hasattr(app, 'start_time') else 0
    
    return EnhancedHealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        vectordb_status=vectordb_status,
        model_status=model_status,
        security_status=security_status,
        uptime=uptime,
        memory_usage=memory_usage,
        active_sessions=len(prompt_protector.request_history)
    )

# Enhanced feedback endpoint
@app.post("/feedback")
async def enhanced_feedback_endpoint(feedback: EnhancedFeedbackRequest):
    """Enhanced feedback collection with categorization"""
    try:
        # Enhanced logging with categorization
        stripped_feedback = enhanced_strip_pii(feedback.feedback or "")
        logger.info(f"Enhanced feedback: {feedback.session_id} - Rating: {feedback.rating} - "
                   f"Helpful: {feedback.helpful} - Category: {feedback.category} - "
                   f"Text: {stripped_feedback}")
        
        # In production, save to database with categorization
        # For now, just log
        
        return {"status": "success", "message": "Enhanced feedback received"}
        
    except Exception as e:
        logger.error(f"Error in enhanced feedback endpoint: {e}")
        raise HTTPException(status_code=500, detail="Error processing feedback")

# Security status endpoint
@app.get("/security/status")
async def security_status():
    """Get security system status and statistics"""
    return prompt_protector.get_security_report()

# Background task for analytics
async def log_interaction(session_id: str, user_message: str, 
                         bot_response: str, is_crisis: bool):
    """Log interaction for analytics (background task)"""
    try:
        # Log interaction details
        interaction_data = {
            'session_id': session_id,
            'timestamp': datetime.utcnow().isoformat(),
            'user_message_length': len(user_message),
            'bot_response_length': len(bot_response),
            'is_crisis': is_crisis,
            'language': enhanced_prompt_builder.detect_language(user_message)
        }
        
        logger.info(f"Interaction logged: {interaction_data}")
        
        # In production, save to database or analytics service
        
    except Exception as e:
        logger.error(f"Error logging interaction: {e}")

# Enhanced root endpoint
@app.get("/")
async def enhanced_root():
    """Enhanced root endpoint with comprehensive API information"""
    return {
        "name": "Enhanced Saudi Student Counselor API",
        "version": "2.0.0",
        "description": "Advanced AI-powered student counseling system with comprehensive security and Islamic guidance",
        "features": [
            "Enhanced security and prompt protection",
            "Comprehensive Islamic guidance integration",
            "Advanced crisis detection and intervention",
            "Multi-approach counseling (CBT, ACT, DBT, Islamic)",
            "Enhanced RAG with filtering and scoring",
            "Comprehensive debugging and monitoring"
        ],
        "endpoints": {
            "chat": "/ask",
            "health": "/healthz",
            "feedback": "/feedback",
            "security": "/security/status"
        },
        "supported_approaches": [approach.value for approach in CounselingApproach],
        "security_level": "high"
    }

# Enhanced logging configuration
logger.add(
    "./logs/enhanced_app.log",
    rotation="14 days",
    retention="30 days",
    compression="zip",
    max_size="10 MB",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}"
)

# Set app start time for uptime calculation
app.start_time = time.time()

if __name__ == "__main__":
    logger.info("Starting Enhanced Saudi Student Counselor API...")
    uvicorn.run(
        "main_enhanced:app",
        host="0.0.0.0",
        port=10000,
        reload=True,
        log_level="info"
    ) 