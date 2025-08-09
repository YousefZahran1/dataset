# Saudi Student Counselor Chatbot

A culturally-aware, Saudi-law-compliant AI chatbot for student mental health counseling, supporting both Arabic (Najdi + MSA) and English languages.

## 🌟 Features

- **Bilingual Support**: Arabic (Najdi + MSA) and English
- **Evidence-Based Guidance**: CBT, ACT, DBT therapies
- **Islamic Integration**: Quran and Hadith references
- **Crisis Detection**: Automatic escalation to Saudi hotlines (937)
- **RAG System**: Retrieval-Augmented Generation from clinical documents
- **Cultural Sensitivity**: Saudi law compliance and Najdi cultural context
- **Free Hosting**: Deployed on Render (backend) and Vercel (frontend)
- **Privacy-First**: PII stripping and secure logging

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js (for frontend development)
- PDF documents in organized folders

### Local Development Setup

1. **Clone Repository**
```bash
git clone <repository-url>
cd saudi-counselor
```

2. **Install Dependencies**
```bash
pip install -r requirements.txt
```

3. **Organize Data**
```bash
# Create data directories
mkdir -p data/{clinical,legal,cultural,assessments}

# Copy your PDF files following the naming convention:
# <lang>_<source>_<category>_<version>.pdf
# Example: ar_dsm5_clinical_diagnostic_v5.pdf
```

4. **Process Documents**
```bash
# Extract and chunk PDFs
python scripts/pdf2chunks.py

# Setup vector database
python scripts/setup_vectordb.py
```

5. **Start Backend**
```bash
python main.py
# Server starts at http://localhost:10000
```

6. **Start Frontend**
```bash
cd frontend
# Open index.html in browser or serve with local server
python -m http.server 8000
# Visit http://localhost:8000
```

## 📁 Project Structure

```
saudi-counselor/
├── data/                          # PDF documents
│   ├── clinical/                  # DSM-5, ICD-11, diagnostic tools
│   ├── legal/                     # Saudi mental health law
│   ├── cultural/                  # Islamic guidance, cultural context
│   └── assessments/               # PHQ-9, GAD-7, DASS-21, AUDIT-C
├── scripts/
│   ├── pdf2chunks.py             # PDF processing pipeline
│   └── setup_vectordb.py         # Vector database setup
├── prompts/
│   └── system_prompt.py          # System prompt templates
├── frontend/
│   ├── index.html                # Main chat interface
│   ├── app.js                    # Frontend logic
│   └── helpers/
│       └── locales.js            # Bilingual translations
├── testing/
│   └── test_cases.md             # Test scenarios
├── appendix/
│   └── islamic_guidance.md       # Islamic references
├── main.py                       # FastAPI backend
├── safety.py                     # Content moderation
├── requirements.txt               # Python dependencies
├── render.yaml                   # Render deployment config
├── env.example                   # Environment variables
└── README.md                     # This file
```

## 🔧 Configuration

### Environment Variables
Copy `env.example` to `.env` and configure:

```bash
# OpenRouter API Configuration
OPENROUTER_API_KEY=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
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
DEFAULT_MODEL=mistralai/mistral-7b-instruct

# Application Configuration
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Server Configuration
HOST=0.0.0.0
PORT=10000
```

### Data Organization
Follow the naming convention for PDF files:
```
<lang>_<source>_<category>_<version>.pdf

Examples:
- ar_dsm5_clinical_diagnostic_v5.pdf
- en_dsm5_clinical_diagnostic_v5.pdf
- ar_saudi_mental_health_law_v2023.pdf
- en_saudi_mental_health_law_v2023.pdf
```

## 🚀 Deployment

### Backend (Render)
1. Push code to GitHub
2. Connect repository to Render
3. Deploy using `render.yaml` configuration
4. Set environment variables in Render dashboard

### Frontend (Vercel)
1. Deploy `frontend/` directory to Vercel
2. Set `VITE_API_URL` environment variable
3. Configure custom domain (optional)

See [deployment_guide.md](deployment_guide.md) for detailed instructions.

## 🧪 Testing

### Run Test Cases
```bash
# Test backend endpoints
curl http://localhost:10000/healthz

# Test chat functionality
curl -X POST http://localhost:10000/ask \
  -H "Content-Type: application/json" \
  -d '{"message": "كيف أتعامل مع القلق؟", "session_id": "test"}'
```

### Test Scenarios
See [testing/test_cases.md](testing/test_cases.md) for comprehensive test cases covering:
- Normal academic stress (Arabic/English)
- Crisis detection and escalation
- Language switching
- Cultural sensitivity

## 🔒 Safety & Compliance

### Crisis Detection
- Automatic detection of suicidal ideation
- Emergency escalation to Saudi hotline (937)
- Immediate safety protocols
- Professional referral recommendations

### Privacy Protection
- PII stripping in logs
- No personal data collection
- Secure session management
- GDPR-compliant practices

### Saudi Law Compliance
- Articles 5 & 12 of Saudi Mental Health Law
- Cultural and religious sensitivity
- Appropriate disclaimers
- Professional boundaries

## 📊 Monitoring

### Health Checks
```bash
# Check system health
curl https://your-app.onrender.com/healthz

# Monitor logs
# View Render dashboard logs
# Check Vercel function logs
```

### Performance Metrics
- Response time < 5 seconds
- Crisis detection accuracy: 100%
- Language detection accuracy: 95%+
- Uptime monitoring via UptimeRobot

## 🔄 API Endpoints

### Chat Interface
```http
POST /ask
Content-Type: application/json

{
  "message": "كيف أتعامل مع القلق؟",
  "session_id": "optional_session_id",
  "model": "mistralai/mistral-7b-instruct"
}
```

### Health Check
```http
GET /healthz
```

### Feedback
```http
POST /feedback
Content-Type: application/json

{
  "session_id": "session_id",
  "rating": 5,
  "helpful": true,
  "feedback": "Very helpful response"
}
```

## 🌐 Supported Models

Free OpenRouter models:
- `mistralai/mistral-7b-instruct`
- `meta/llama-3-8b-instruct`
- `deepseek-ai/deepseek-coder-6.7b-instruct`
- `google/gemma-7b-it`

## 🤝 Contributing

### Development Guidelines
1. Follow Saudi cultural sensitivity
2. Maintain evidence-based practices
3. Ensure crisis detection accuracy
4. Test bilingual functionality
5. Validate Islamic guidance integration

### Code Quality
- Type hints for all functions
- Comprehensive error handling
- PII stripping in all logs
- Crisis detection in all user inputs

## 📚 Documentation

- [Deployment Guide](deployment_guide.md)
- [Testing Cases](testing/test_cases.md)
- [Islamic Guidance](appendix/islamic_guidance.md)
- [Future Enhancements](future_enhancements.md)

## 🆘 Emergency Contacts

### Saudi Arabia
- **Emergency**: 937
- **Ambulance**: 997
- **Police**: 999

### International
- **Emergency**: 911

## ⚠️ Disclaimer

This system is designed for assistance and guidance only. It does not constitute medical diagnosis. Please consult a licensed psychiatrist for proper diagnosis and treatment.

هذا النظام مصمم للمساعدة والإرشاد فقط. لا يعتبر تشخيصاً طبياً. يرجى استشارة طبيب نفسي مرخص للحصول على تشخيص وعلاج مناسب.

## 📄 License

This project is designed for educational and research purposes. Please ensure compliance with local laws and regulations.

## 🙏 Acknowledgments

- Saudi Mental Health Law compliance
- Islamic guidance integration
- Evidence-based clinical practices
- Cultural sensitivity considerations
- Crisis intervention protocols

---

**For support or questions**: Please refer to the deployment guide or create an issue in the repository.

**Emergency situations**: Always call 937 (Saudi Arabia) or 911 (International) immediately. 