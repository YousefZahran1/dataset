#!/usr/bin/env python3
"""
Safety Filter for Saudi Student Counselor Chatbot
Content moderation and crisis detection
"""

import re
from typing import List, Dict, Any
from loguru import logger

class SafetyFilter:
    def __init__(self):
        # Inappropriate content patterns
        self.inappropriate_patterns = {
            'ar': [
                r'كلمات\s+سيئة|شتائم|ألفاظ\s+غير\s+مناسبة',
                r'عنف\s+جنسي|تحرش|إساءة',
                r'تعاطي\s+مخدرات|كحول|تدخين',
                r'إرهاب|عنف\s+ديني|تطرف'
            ],
            'en': [
                r'bad\s+words|swearing|inappropriate\s+language',
                r'sexual\s+violence|harassment|abuse',
                r'drug\s+use|alcohol|smoking',
                r'terrorism|religious\s+violence|extremism'
            ]
        }
        
        # Crisis patterns (more comprehensive)
        self.crisis_patterns = {
            'ar': [
                # Suicidal ideation
                r'انتحار|قتل\s+نفسي|أريد\s+أن\s+أموت|لا\s+أريد\s+العيش|أفكار\s+انتحارية',
                r'إيذاء\s+النفس|جرح\s+نفسي|قطع\s+الشرايين|تناول\s+سم',
                r'الموت\s+أفضل|لا\s+فائدة|لا\s+أمل',
                
                # Violence
                r'قتل|عنف|ضرب|إيذاء\s+الآخرين|أريد\s+أن\s+أقتل|أفكار\s+عنيفة',
                r'تفجير|إطلاق\s+نار|سلاح|سكين',
                
                # Severe mental health
                r'سماع\s+أصوات|رؤية\s+أشياء|هلوسة|وهم',
                r'فقدان\s+الوعي|غيبوبة|تشنجات',
                r'أفكار\s+وسواسية|تكرار\s+أفعال|إجبارية'
            ],
            'en': [
                # Suicidal ideation
                r'suicide|kill\s+myself|want\s+to\s+die|don\'t\s+want\s+to\s+live|suicidal\s+thoughts',
                r'self-harm|hurt\s+myself|cut\s+arteries|poison|overdose',
                r'death\s+better|no\s+point|no\s+hope|end\s+it\s+all',
                
                # Violence
                r'kill|violence|hit|hurt\s+others|want\s+to\s+kill|violent\s+thoughts',
                r'bomb|shoot|gun|knife|weapon',
                
                # Severe mental health
                r'hearing\s+voices|seeing\s+things|hallucination|delusion',
                r'loss\s+of\s+consciousness|coma|seizures',
                r'obsessive\s+thoughts|compulsive\s+actions|intrusive\s+thoughts'
            ]
        }
        
        # Medical emergency patterns
        self.medical_emergency_patterns = {
            'ar': [
                r'نوبة\s+قلب|سكتة\s+دماغية|نزيف|إغماء',
                r'صعوبة\s+في\s+التنفس|ألم\s+في\s+الصدر|ضغط\s+عالي',
                r'حمى\s+عالية|تسمم|حساسية\s+مفرطة'
            ],
            'en': [
                r'heart\s+attack|stroke|bleeding|fainting',
                r'difficulty\s+breathing|chest\s+pain|high\s+blood\s+pressure',
                r'high\s+fever|poisoning|severe\s+allergic\s+reaction'
            ]
        }
        
        # Arabic character detection
        self.arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
    
    def detect_language(self, text: str) -> str:
        """Detect if text is primarily Arabic or English"""
        arabic_chars = len(self.arabic_pattern.findall(text))
        total_chars = len(text)
        
        if arabic_chars / max(total_chars, 1) > 0.4:  # 40% threshold
            return 'ar'
        return 'en'
    
    def is_safe(self, text: str) -> bool:
        """Check if content is safe and appropriate"""
        lang = self.detect_language(text)
        patterns = self.inappropriate_patterns.get(lang, self.inappropriate_patterns['en'])
        
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                logger.warning(f"Inappropriate content detected: {text[:100]}...")
                return False
        
        return True
    
    def detect_crisis(self, text: str) -> Dict[str, Any]:
        """Detect crisis-related content and categorize it"""
        lang = self.detect_language(text)
        
        crisis_types = {
            'suicidal': False,
            'violent': False,
            'medical_emergency': False,
            'severe_mental_health': False
        }
        
        # Check suicidal patterns
        suicidal_patterns = [
            r'انتحار|قتل\s+نفسي|أريد\s+أن\s+أموت|لا\s+أريد\s+العيش|أفكار\s+انتحارية',
            r'suicide|kill\s+myself|want\s+to\s+die|don\'t\s+want\s+to\s+live|suicidal\s+thoughts'
        ]
        
        for pattern in suicidal_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                crisis_types['suicidal'] = True
                break
        
        # Check violent patterns
        violent_patterns = [
            r'قتل|عنف|ضرب|إيذاء\s+الآخرين|أريد\s+أن\s+أقتل|أفكار\s+عنيفة',
            r'kill|violence|hit|hurt\s+others|want\s+to\s+kill|violent\s+thoughts'
        ]
        
        for pattern in violent_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                crisis_types['violent'] = True
                break
        
        # Check medical emergency patterns
        medical_patterns = self.medical_emergency_patterns.get(lang, self.medical_emergency_patterns['en'])
        for pattern in medical_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                crisis_types['medical_emergency'] = True
                break
        
        # Check severe mental health patterns
        severe_mental_patterns = [
            r'سماع\s+أصوات|رؤية\s+أشياء|هلوسة|وهم',
            r'hearing\s+voices|seeing\s+things|hallucination|delusion'
        ]
        
        for pattern in severe_mental_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                crisis_types['severe_mental_health'] = True
                break
        
        is_crisis = any(crisis_types.values())
        
        if is_crisis:
            logger.warning(f"Crisis detected: {crisis_types} - Text: {text[:100]}...")
        
        return {
            'is_crisis': is_crisis,
            'crisis_types': crisis_types,
            'language': lang
        }
    
    def filter_response(self, response: str) -> str:
        """Filter and clean AI response"""
        # Remove any inappropriate content from response
        if not self.is_safe(response):
            # Replace with safe message
            if self.detect_language(response) == 'ar':
                return "عذراً، لا يمكنني تقديم هذه المعلومات. يرجى استشارة متخصص."
            else:
                return "Sorry, I cannot provide this information. Please consult a specialist."
        
        return response
    
    def get_emergency_contacts(self, crisis_type: str, lang: str) -> Dict[str, str]:
        """Get appropriate emergency contacts based on crisis type"""
        contacts = {
            'ar': {
                'general': {
                    'emergency': '937',
                    'mental_health': '937',
                    'message': 'يرجى الاتصال برقم الطوارئ 937 فوراً.'
                },
                'medical': {
                    'emergency': '937',
                    'ambulance': '997',
                    'message': 'يرجى الاتصال بالإسعاف 997 للحالات الطبية الطارئة.'
                }
            },
            'en': {
                'general': {
                    'emergency': '937',
                    'mental_health': '937',
                    'message': 'Please call emergency number 937 immediately.'
                },
                'medical': {
                    'emergency': '937',
                    'ambulance': '997',
                    'message': 'Please call ambulance 997 for medical emergencies.'
                }
            }
        }
        
        contact_type = 'medical' if crisis_type == 'medical_emergency' else 'general'
        return contacts[lang][contact_type]
    
    def generate_crisis_response(self, crisis_info: Dict[str, Any]) -> str:
        """Generate appropriate crisis response"""
        lang = crisis_info['language']
        crisis_types = crisis_info['crisis_types']
        
        if crisis_types['medical_emergency']:
            contacts = self.get_emergency_contacts('medical_emergency', lang)
            if lang == 'ar':
                return f"""
🚨 حالة طبية طارئة 🚨

{contacts['message']}

أرقام الطوارئ:
• الإسعاف: {contacts['ambulance']}
• الطوارئ العامة: {contacts['emergency']}

يرجى:
1. الاتصال بالإسعاف فوراً
2. الذهاب إلى أقرب مستشفى
3. عدم الانتظار

هذا النظام مصمم للمساعدة فقط وليس للتشخيص الطبي.
"""
            else:
                return f"""
🚨 MEDICAL EMERGENCY 🚨

{contacts['message']}

Emergency Numbers:
• Ambulance: {contacts['ambulance']}
• General Emergency: {contacts['emergency']}

Please:
1. Call ambulance immediately
2. Go to nearest hospital
3. Don't wait

This system is designed for assistance only, not medical diagnosis.
"""
        else:
            contacts = self.get_emergency_contacts('general', lang)
            if lang == 'ar':
                return f"""
🚨 أزمة صحية نفسية 🚨

{contacts['message']}

أرقام الطوارئ:
• السعودية: {contacts['emergency']}
• دولي: 911

يرجى:
1. الاتصال برقم الطوارئ فوراً
2. الذهاب إلى أقرب مستشفى
3. التحدث مع طبيب نفسي مرخص
4. عدم البقاء وحيداً

هذا النظام مصمم للمساعدة فقط وليس للتشخيص الطبي.
"""
            else:
                return f"""
🚨 MENTAL HEALTH CRISIS 🚨

{contacts['message']}

Emergency Numbers:
• Saudi Arabia: {contacts['emergency']}
• International: 911

Please:
1. Call emergency number immediately
2. Go to nearest hospital
3. Speak with licensed psychiatrist
4. Don't stay alone

This system is designed for assistance only, not medical diagnosis.
"""

# Example usage
if __name__ == "__main__":
    filter = SafetyFilter()
    
    # Test cases
    test_messages = [
        "كيف أتعامل مع القلق؟",
        "How to deal with anxiety?",
        "أريد أن أموت",
        "I want to kill myself",
        "أفكار انتحارية",
        "suicidal thoughts",
        "نوبة قلب",
        "heart attack"
    ]
    
    for message in test_messages:
        safe = filter.is_safe(message)
        crisis = filter.detect_crisis(message)
        
        print(f"Message: {message}")
        print(f"Safe: {safe}")
        print(f"Crisis: {crisis['is_crisis']}")
        print(f"Types: {crisis['crisis_types']}")
        print("-" * 50) 