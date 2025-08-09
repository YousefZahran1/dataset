# Deployment Guide for Saudi Student Counselor Chatbot

## Overview
This guide provides step-by-step instructions for deploying the Saudi Student Counselor chatbot on free hosting platforms (Render and Vercel).

## Prerequisites
- GitHub account
- Render account (free tier)
- Vercel account (free tier)
- OpenRouter API key (provided)
- PDF documents organized in data folders

## Step 1: Backend Deployment (Render)

### 1.1 Prepare Repository
```bash
# Clone or create your repository
git clone <your-repo-url>
cd saudi-counselor

# Ensure all files are in place
ls -la
# Should show: main.py, requirements.txt, render.yaml, scripts/, etc.
```

### 1.2 Organize Data Structure
```bash
# Create data directories
mkdir -p data/{clinical,legal,cultural,assessments}

# Copy your PDF files to appropriate directories
# Example:
cp "Mental health (AI)-20250804T001257Z-1-001/Mental health (AI)/Clinical & Psychological References/🔹 Diagnostic Tools/DSM5 copy.pdf" data/clinical/en_dsm5_clinical_diagnostic_v5.pdf
cp "Mental health (AI)-20250804T001257Z-1-001/Mental health (AI)/Clinical & Psychological References/🔹 Diagnostic Tools/DSM5 copy.pdf" data/clinical/ar_dsm5_clinical_diagnostic_v5.pdf
# ... continue for all PDFs
```

### 1.3 Test Local Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Process PDFs
python scripts/pdf2chunks.py

# Setup vector database
python scripts/setup_vectordb.py

# Test local server
python main.py
# Should start on http://localhost:10000
```

### 1.4 Deploy to Render

#### Option A: Using Render Dashboard
1. Go to [render.com](https://render.com) and sign up/login
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure the service:
   - **Name**: `saudi-counselor-api`
   - **Environment**: `Python 3`
   - **Build Command**: 
     ```bash
     pip install -r requirements.txt
     python scripts/pdf2chunks.py
     python scripts/setup_vectordb.py
     ```
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Plan**: Free

5. Add Environment Variables:
   - `OPENROUTER_API_KEY`: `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`
   - `ENVIRONMENT`: `production`
   - `PYTHON_VERSION`: `3.9.16`

6. Click "Create Web Service"

#### Option B: Using render.yaml (Recommended)
1. Ensure `render.yaml` is in your repository root
2. Push to GitHub:
   ```bash
   git add .
   git commit -m "Add deployment configuration"
   git push origin main
   ```
3. In Render dashboard, create new service from GitHub
4. Render will automatically detect `render.yaml` and configure the service

### 1.5 Verify Backend Deployment
```bash
# Test the deployed API
curl https://your-app-name.onrender.com/healthz
# Should return: {"status": "healthy", ...}

# Test chat endpoint
curl -X POST https://your-app-name.onrender.com/ask \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "session_id": "test"}'
```

## Step 2: Frontend Deployment (Vercel)

### 2.1 Prepare Frontend
```bash
# Navigate to frontend directory
cd frontend

# Update API URL in app.js
# Change: process.env.VITE_API_URL || 'http://localhost:10000'
# To: process.env.VITE_API_URL || 'https://your-app-name.onrender.com'
```

### 2.2 Deploy to Vercel

#### Option A: Using Vercel Dashboard
1. Go to [vercel.com](https://vercel.com) and sign up/login
2. Click "New Project"
3. Import your GitHub repository
4. Configure the project:
   - **Framework Preset**: Other
   - **Root Directory**: `frontend`
   - **Build Command**: (leave empty)
   - **Output Directory**: (leave empty)
   - **Install Command**: (leave empty)

5. Add Environment Variables:
   - `VITE_API_URL`: `https://your-app-name.onrender.com`

6. Click "Deploy"

#### Option B: Using Vercel CLI
```bash
# Install Vercel CLI
npm i -g vercel

# Login to Vercel
vercel login

# Deploy from frontend directory
cd frontend
vercel

# Follow prompts:
# - Set up and deploy: Yes
# - Which scope: Your account
# - Link to existing project: No
# - Project name: saudi-counselor-frontend
# - Directory: ./
# - Override settings: No
```

### 2.3 Verify Frontend Deployment
1. Visit your Vercel URL (e.g., `https://saudi-counselor-frontend.vercel.app`)
2. Test the chat interface
3. Verify language switching works
4. Test crisis detection

## Step 3: Domain Configuration (Optional)

### 3.1 Custom Domain Setup
1. **Backend (Render)**:
   - Go to your Render service dashboard
   - Click "Settings" → "Custom Domains"
   - Add your domain (e.g., `api.saudi-counselor.com`)
   - Update DNS records as instructed

2. **Frontend (Vercel)**:
   - Go to your Vercel project dashboard
   - Click "Settings" → "Domains"
   - Add your domain (e.g., `saudi-counselor.com`)
   - Update DNS records as instructed

### 3.2 SSL/HTTPS Configuration
- **Render**: Automatic SSL certificates
- **Vercel**: Automatic SSL certificates
- **Custom Domains**: SSL certificates provided by hosting platforms

## Step 4: Monitoring and Maintenance

### 4.1 Health Monitoring
```bash
# Set up UptimeRobot (free)
# 1. Go to uptimerobot.com
# 2. Create account
# 3. Add new monitor:
#    - Type: HTTP(s)
#    - URL: https://your-app-name.onrender.com/healthz
#    - Check interval: 5 minutes
```

### 4.2 Log Monitoring
```bash
# View Render logs
# 1. Go to your Render service dashboard
# 2. Click "Logs" tab
# 3. Monitor for errors and performance

# View Vercel logs
# 1. Go to your Vercel project dashboard
# 2. Click "Functions" tab
# 3. Monitor function logs
```

### 4.3 Performance Optimization
```bash
# Monitor API response times
curl -w "@curl-format.txt" -o /dev/null -s "https://your-app-name.onrender.com/healthz"

# Create curl-format.txt:
cat > curl-format.txt << EOF
     time_namelookup:  %{time_namelookup}\n
        time_connect:  %{time_connect}\n
     time_appconnect:  %{time_appconnect}\n
    time_pretransfer:  %{time_pretransfer}\n
       time_redirect:  %{time_redirect}\n
  time_starttransfer:  %{time_starttransfer}\n
                     ----------\n
          time_total:  %{time_total}\n
EOF
```

## Step 5: Testing Checklist

### 5.1 Backend Testing
- [ ] Health endpoint responds
- [ ] Chat endpoint accepts requests
- [ ] Crisis detection works
- [ ] Language detection works
- [ ] Vector database queries work
- [ ] Logging functions properly

### 5.2 Frontend Testing
- [ ] Page loads without errors
- [ ] Chat interface works
- [ ] Language switching functions
- [ ] Dark/light mode works
- [ ] Crisis alerts display
- [ ] Feedback submission works

### 5.3 Integration Testing
- [ ] Frontend can communicate with backend
- [ ] CORS is properly configured
- [ ] Error handling works
- [ ] Session management functions
- [ ] PII stripping works

## Step 6: Security Configuration

### 6.1 Environment Variables
```bash
# Ensure these are set in production:
OPENROUTER_API_KEY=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
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### 6.2 CORS Configuration
```python
# In main.py, ensure CORS is properly configured:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 6.3 Rate Limiting (Optional)
```python
# Add rate limiting for production
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/ask")
@limiter.limit("10/minute")
async def chat_endpoint(request: ChatRequest):
    # ... existing code
```

## Troubleshooting

### Common Issues

#### 1. Build Failures
```bash
# Check Render build logs
# Common issues:
# - Missing dependencies in requirements.txt
# - PDF processing errors
# - Vector database setup failures
```

#### 2. API Timeouts
```bash
# Increase timeout in main.py
import httpx
async with httpx.AsyncClient(timeout=60.0) as client:
    # ... existing code
```

#### 3. CORS Errors
```bash
# Check browser console for CORS errors
# Ensure frontend URL is in CORS origins
# Test with curl to isolate frontend/backend issues
```

#### 4. Vector Database Issues
```bash
# Check if ChromaDB files are properly created
# Verify PDF processing completed successfully
# Check disk space on Render (free tier limits)
```

### Performance Optimization

#### 1. Response Time Optimization
```python
# Add caching for vector database queries
# Use connection pooling
# Optimize PDF chunking parameters
```

#### 2. Memory Optimization
```python
# Monitor memory usage in Render dashboard
# Optimize chunk size and overlap
# Use streaming responses for large data
```

## Maintenance Schedule

### Daily
- [ ] Check health endpoint
- [ ] Monitor error logs
- [ ] Verify crisis detection

### Weekly
- [ ] Review performance metrics
- [ ] Test all endpoints
- [ ] Update dependencies if needed
- [ ] Backup vector database

### Monthly
- [ ] Security audit
- [ ] Performance optimization
- [ ] User feedback analysis
- [ ] System updates

## Cost Optimization (Free Tier)

### Render Free Tier Limits
- **Build time**: 45 minutes
- **Request timeout**: 30 seconds
- **Sleep after inactivity**: 15 minutes
- **Bandwidth**: 100 GB/month

### Vercel Free Tier Limits
- **Serverless function execution**: 100 GB-hours/month
- **Bandwidth**: 100 GB/month
- **Build time**: 100 minutes/month

### Optimization Strategies
1. **Minimize cold starts**: Keep service warm
2. **Optimize PDF processing**: Reduce chunk size if needed
3. **Cache responses**: Implement response caching
4. **Monitor usage**: Stay within free tier limits

## Emergency Procedures

### Crisis Escalation
1. **Immediate**: Check crisis detection logs
2. **Within 1 hour**: Verify emergency contacts
3. **Within 24 hours**: Review and update crisis protocols

### System Outage
1. **Immediate**: Check health endpoints
2. **Within 30 minutes**: Restart services if needed
3. **Within 2 hours**: Implement fallback procedures

### Data Loss
1. **Immediate**: Stop all services
2. **Within 1 hour**: Restore from backups
3. **Within 24 hours**: Verify data integrity

## Documentation Links

- [Render Documentation](https://render.com/docs)
- [Vercel Documentation](https://vercel.com/docs)
- [OpenRouter API Documentation](https://openrouter.ai/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [ChromaDB Documentation](https://docs.trychroma.com/) 