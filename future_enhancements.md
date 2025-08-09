# Future Enhancements (Phase 2)

## Voice Input/Output Integration

### Voice Input (Whisper)
```python
# voice_input.py
import whisper
import sounddevice as sd
import numpy as np

class VoiceInput:
    def __init__(self):
        self.model = whisper.load_model("base")
        
    def record_audio(self, duration=5):
        """Record audio from microphone"""
        sample_rate = 16000
        audio = sd.rec(int(duration * sample_rate), 
                      samplerate=sample_rate, 
                      channels=1)
        sd.wait()
        return audio
        
    def transcribe_audio(self, audio):
        """Transcribe audio to text"""
        result = self.model.transcribe(audio)
        return result["text"]
```

### Voice Output (pyttsx3)
```python
# voice_output.py
import pyttsx3

class VoiceOutput:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.setup_voices()
        
    def setup_voices(self):
        """Setup Arabic and English voices"""
        voices = self.engine.getProperty('voices')
        # Configure Arabic voice
        for voice in voices:
            if 'arabic' in voice.name.lower():
                self.arabic_voice = voice
                break
                
    def speak(self, text, language='en'):
        """Convert text to speech"""
        if language == 'ar':
            self.engine.setProperty('voice', self.arabic_voice.id)
        else:
            self.engine.setProperty('voice', 'english')
            
        self.engine.say(text)
        self.engine.runAndWait()
```

## SAML-Based University SSO

### SAML Configuration
```python
# auth/saml_config.py
from onelogin.saml2.auth import OneLogin_Saml2_Auth
from onelogin.saml2.settings import OneLogin_Saml2_Settings

class SAMLAuth:
    def __init__(self):
        self.settings = {
            "strict": True,
            "debug": True,
            "sp": {
                "entityId": "https://saudi-counselor.vercel.app/saml/metadata",
                "assertionConsumerService": {
                    "url": "https://saudi-counselor.vercel.app/saml/acs",
                    "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"
                },
                "singleLogoutService": {
                    "url": "https://saudi-counselor.vercel.app/saml/sls",
                    "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect"
                },
                "NameIDFormat": "urn:oasis:names:tc:SAML:1.1:nameid-format:unspecified"
            },
            "idp": {
                "entityId": "https://university-idp.edu.sa/saml/metadata",
                "singleSignOnService": {
                    "url": "https://university-idp.edu.sa/saml/sso",
                    "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect"
                },
                "singleLogoutService": {
                    "url": "https://university-idp.edu.sa/saml/slo",
                    "binding": "urn:oasis:names:tc:SAML:2.0:bindings:HTTP-Redirect"
                },
                "x509cert": "UNIVERSITY_CERT_HERE"
            }
        }
        
    def authenticate(self, request):
        """Authenticate user via SAML"""
        auth = OneLogin_Saml2_Auth(request, self.settings)
        auth.login()
        
    def process_response(self, request):
        """Process SAML response"""
        auth = OneLogin_Saml2_Auth(request, self.settings)
        auth.process_response()
        
        if auth.is_authenticated():
            return {
                'user_id': auth.get_nameid(),
                'attributes': auth.get_attributes(),
                'session_index': auth.get_session_index()
            }
        return None
```

### Role-Based Access Control (RBAC)
```python
# auth/rbac.py
from enum import Enum
from typing import List, Dict

class UserRole(Enum):
    STUDENT = "student"
    COUNSELOR = "counselor"
    ADMIN = "admin"
    FACULTY = "faculty"

class Permission(Enum):
    VIEW_CHAT = "view_chat"
    CREATE_CHAT = "create_chat"
    VIEW_ANALYTICS = "view_analytics"
    MANAGE_USERS = "manage_users"
    CRISIS_ESCALATION = "crisis_escalation"

class RBACManager:
    def __init__(self):
        self.role_permissions = {
            UserRole.STUDENT: [
                Permission.VIEW_CHAT,
                Permission.CREATE_CHAT
            ],
            UserRole.COUNSELOR: [
                Permission.VIEW_CHAT,
                Permission.CREATE_CHAT,
                Permission.VIEW_ANALYTICS,
                Permission.CRISIS_ESCALATION
            ],
            UserRole.ADMIN: [
                Permission.VIEW_CHAT,
                Permission.CREATE_CHAT,
                Permission.VIEW_ANALYTICS,
                Permission.MANAGE_USERS,
                Permission.CRISIS_ESCALATION
            ],
            UserRole.FACULTY: [
                Permission.VIEW_CHAT,
                Permission.CREATE_CHAT,
                Permission.VIEW_ANALYTICS
            ]
        }
        
    def has_permission(self, user_role: UserRole, permission: Permission) -> bool:
        """Check if user has specific permission"""
        return permission in self.role_permissions.get(user_role, [])
        
    def get_user_permissions(self, user_role: UserRole) -> List[Permission]:
        """Get all permissions for a user role"""
        return self.role_permissions.get(user_role, [])
```

## Supabase Integration (PostgreSQL)

### Database Schema
```sql
-- users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    saml_id VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'student',
    university VARCHAR(255),
    department VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- chat_sessions table
CREATE TABLE chat_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id),
    session_id VARCHAR(255) UNIQUE NOT NULL,
    language VARCHAR(10) NOT NULL,
    is_crisis BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ended_at TIMESTAMP WITH TIME ZONE
);

-- messages table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES chat_sessions(id),
    user_message TEXT,
    bot_response TEXT,
    sources JSONB,
    is_crisis BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- feedback table
CREATE TABLE feedback (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES chat_sessions(id),
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    helpful BOOLEAN,
    feedback_text TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- crisis_escalations table
CREATE TABLE crisis_escalations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES chat_sessions(id),
    crisis_type VARCHAR(50) NOT NULL,
    escalation_method VARCHAR(50),
    emergency_contact VARCHAR(50),
    resolved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE
);
```

### Supabase Client
```python
# database/supabase_client.py
import os
from supabase import create_client, Client
from typing import Dict, List, Optional

class SupabaseManager:
    def __init__(self):
        self.supabase: Client = create_client(
            os.environ.get("SUPABASE_URL"),
            os.environ.get("SUPABASE_KEY")
        )
        
    async def create_user(self, saml_data: Dict) -> Dict:
        """Create new user from SAML data"""
        user_data = {
            'saml_id': saml_data['user_id'],
            'email': saml_data['attributes'].get('email', ''),
            'name': saml_data['attributes'].get('name', ''),
            'role': saml_data['attributes'].get('role', 'student'),
            'university': saml_data['attributes'].get('university', ''),
            'department': saml_data['attributes'].get('department', '')
        }
        
        result = self.supabase.table('users').insert(user_data).execute()
        return result.data[0] if result.data else None
        
    async def create_chat_session(self, user_id: str, session_id: str, 
                                 language: str, is_crisis: bool = False) -> Dict:
        """Create new chat session"""
        session_data = {
            'user_id': user_id,
            'session_id': session_id,
            'language': language,
            'is_crisis': is_crisis
        }
        
        result = self.supabase.table('chat_sessions').insert(session_data).execute()
        return result.data[0] if result.data else None
        
    async def save_message(self, session_id: str, user_message: str, 
                          bot_response: str, sources: List[Dict], 
                          is_crisis: bool = False) -> Dict:
        """Save chat message"""
        message_data = {
            'session_id': session_id,
            'user_message': user_message,
            'bot_response': bot_response,
            'sources': sources,
            'is_crisis': is_crisis
        }
        
        result = self.supabase.table('messages').insert(message_data).execute()
        return result.data[0] if result.data else None
        
    async def save_feedback(self, session_id: str, rating: int, 
                           helpful: bool, feedback_text: Optional[str] = None) -> Dict:
        """Save user feedback"""
        feedback_data = {
            'session_id': session_id,
            'rating': rating,
            'helpful': helpful,
            'feedback_text': feedback_text
        }
        
        result = self.supabase.table('feedback').insert(feedback_data).execute()
        return result.data[0] if result.data else None
        
    async def log_crisis_escalation(self, session_id: str, crisis_type: str,
                                   escalation_method: str, emergency_contact: str) -> Dict:
        """Log crisis escalation"""
        escalation_data = {
            'session_id': session_id,
            'crisis_type': crisis_type,
            'escalation_method': escalation_method,
            'emergency_contact': emergency_contact
        }
        
        result = self.supabase.table('crisis_escalations').insert(escalation_data).execute()
        return result.data[0] if result.data else None
```

## Mixpanel Analytics (IP Anonymized)

### Analytics Configuration
```python
# analytics/mixpanel_client.py
import mixpanel
import hashlib
from typing import Dict, Any

class AnalyticsManager:
    def __init__(self):
        self.mp = mixpanel.Mixpanel(os.environ.get("MIXPANEL_TOKEN"))
        
    def anonymize_ip(self, ip_address: str) -> str:
        """Anonymize IP address for privacy"""
        return hashlib.sha256(ip_address.encode()).hexdigest()[:16]
        
    def track_event(self, event_name: str, properties: Dict[str, Any], 
                   user_id: str = None, ip_address: str = None):
        """Track event with anonymized data"""
        # Anonymize sensitive data
        safe_properties = {
            'language': properties.get('language'),
            'is_crisis': properties.get('is_crisis'),
            'session_duration': properties.get('session_duration'),
            'message_count': properties.get('message_count'),
            'feedback_rating': properties.get('feedback_rating'),
            'anonymized_ip': self.anonymize_ip(ip_address) if ip_address else None
        }
        
        # Remove None values
        safe_properties = {k: v for k, v in safe_properties.items() if v is not None}
        
        if user_id:
            self.mp.track(user_id, event_name, safe_properties)
        else:
            self.mp.track('anonymous', event_name, safe_properties)
            
    def track_chat_started(self, language: str, user_id: str = None, ip_address: str = None):
        """Track chat session start"""
        self.track_event('Chat Started', {
            'language': language
        }, user_id, ip_address)
        
    def track_message_sent(self, language: str, is_crisis: bool, 
                          user_id: str = None, ip_address: str = None):
        """Track message sent"""
        self.track_event('Message Sent', {
            'language': language,
            'is_crisis': is_crisis
        }, user_id, ip_address)
        
    def track_crisis_detected(self, crisis_type: str, escalation_method: str,
                             user_id: str = None, ip_address: str = None):
        """Track crisis detection"""
        self.track_event('Crisis Detected', {
            'crisis_type': crisis_type,
            'escalation_method': escalation_method
        }, user_id, ip_address)
        
    def track_feedback_submitted(self, rating: int, helpful: bool,
                                user_id: str = None, ip_address: str = None):
        """Track feedback submission"""
        self.track_event('Feedback Submitted', {
            'feedback_rating': rating,
            'helpful': helpful
        }, user_id, ip_address)
```

## Implementation Timeline

### Phase 2.1 (Months 1-2): Voice Integration
- [ ] Implement Whisper voice input
- [ ] Add pyttsx3 voice output
- [ ] Create voice UI controls
- [ ] Test voice accuracy and latency
- [ ] Add voice language detection

### Phase 2.2 (Months 3-4): Authentication & RBAC
- [ ] Implement SAML SSO
- [ ] Create role-based access control
- [ ] Add user management interface
- [ ] Implement session management
- [ ] Test security protocols

### Phase 2.3 (Months 5-6): Database & Analytics
- [ ] Set up Supabase PostgreSQL
- [ ] Implement data persistence
- [ ] Add Mixpanel analytics
- [ ] Create admin dashboard
- [ ] Implement data export features

### Phase 2.4 (Months 7-8): Advanced Features
- [ ] Add crisis escalation workflows
- [ ] Implement counselor dashboard
- [ ] Create reporting system
- [ ] Add advanced analytics
- [ ] Performance optimization

## Security Considerations

### Data Privacy
- All PII is anonymized before analytics
- IP addresses are hashed
- User consent for data collection
- GDPR compliance measures

### Authentication Security
- SAML certificate validation
- Session timeout management
- Role-based access enforcement
- Audit logging for admin actions

### Crisis Escalation Security
- Encrypted crisis data storage
- Secure emergency contact handling
- Counselor notification system
- Incident response protocols

## Performance Optimization

### Caching Strategy
- Redis for session caching
- CDN for static assets
- Database query optimization
- Vector search caching

### Scalability
- Horizontal scaling with load balancers
- Database read replicas
- Microservices architecture
- Container orchestration with Kubernetes

## Monitoring & Alerting

### Health Checks
- API endpoint monitoring
- Database connectivity checks
- Crisis detection system status
- Emergency contact verification

### Alerting
- Crisis escalation alerts
- System performance alerts
- Security incident alerts
- User feedback alerts 