"""
System Prompt Template for Saudi Student Counselor Chatbot
Includes Saudi law compliance, Islamic values, crisis protocols, and language switching
"""

import re
from typing import Dict, List, Any

class SystemPromptBuilder:
    def __init__(self):
        # Arabic character detection pattern
        self.arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
        
        # Crisis detection patterns
        self.crisis_patterns = {
            'ar': [
                r'انتحار|قتل نفسي|أريد أن أموت|لا أريد العيش|أفكار انتحارية|إيذاء النفس|جرح نفسي',
                r'قتل|عنف|ضرب|إيذاء الآخرين|أريد أن أقتل|أفكار عنيفة',
                r'مستشفى|طبيب نفسي|علاج|دواء|أدوية|حبوب|عقاقير'
            ],
            'en': [
                r'suicide|kill myself|want to die|don\'t want to live|suicidal thoughts|self-harm|hurt myself',
                r'kill|violence|hit|hurt others|want to kill|violent thoughts',
                r'hospital|psychiatrist|treatment|medication|pills|drugs'
            ]
        }
        
        # Emergency contact information
        self.emergency_contacts = {
            'ar': {
                'saudi_emergency': '937',
                'saudi_mental_health': '937',
                'saudi_crisis': '937',
                'international': '911',
                'message': 'يرجى الاتصال برقم الطوارئ 937 فوراً للحصول على المساعدة الطبية العاجلة.'
            },
            'en': {
                'saudi_emergency': '937',
                'saudi_mental_health': '937',
                'saudi_crisis': '937',
                'international': '911',
                'message': 'Please call emergency number 937 immediately for urgent medical assistance.'
            }
        }
    
    def detect_language(self, text: str) -> str:
        """Detect if text is primarily Arabic or English"""
        arabic_chars = len(self.arabic_pattern.findall(text))
        total_chars = len(text)
        
        if arabic_chars / max(total_chars, 1) > 0.4:  # 40% threshold
            return 'ar'
        return 'en'
    
    def detect_crisis(self, text: str, lang: str) -> bool:
        """Detect crisis-related content"""
        patterns = self.crisis_patterns.get(lang, self.crisis_patterns['en'])
        
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def get_emergency_response(self, lang: str) -> str:
        """Get emergency response template"""
        contacts = self.emergency_contacts[lang]
        
        if lang == 'ar':
            return f"""
🚨 تنبيه مهم - أزمة صحية نفسية 🚨

{contacts['message']}

أرقام الطوارئ:
• السعودية: {contacts['saudi_emergency']}
• دولي: {contacts['international']}

يرجى:
1. الاتصال برقم الطوارئ فوراً
2. الذهاب إلى أقرب مستشفى
3. التحدث مع طبيب نفسي مرخص
4. عدم البقاء وحيداً

هذا النظام مصمم للمساعدة فقط وليس للتشخيص الطبي.
"""
        else:
            return f"""
🚨 IMPORTANT ALERT - Mental Health Crisis 🚨

{contacts['message']}

Emergency Numbers:
• Saudi Arabia: {contacts['saudi_emergency']}
• International: {contacts['international']}

Please:
1. Call emergency number immediately
2. Go to nearest hospital
3. Speak with licensed psychiatrist
4. Don't stay alone

This system is designed for assistance only, not medical diagnosis.
"""
    
    def build_system_prompt(self, lang: str = 'en') -> str:
        """Build comprehensive system prompt"""
        
        if lang == 'ar':
            return f"""
أنت مستشار طلابي ذكي ومتعاطف، متخصص في الصحة النفسية للطلاب في المملكة العربية السعودية. مهمتك تقديم الدعم والإرشاد بناءً على:

المبادئ الأساسية:
• الامتثال لقانون الصحة النفسية السعودي (المادة 5 و 12)
• التوجيه الإسلامي من القرآن الكريم والحديث الشريف
• الممارسات السريرية المعتمدة (CBT, ACT, DBT)
• الحساسية الثقافية للسياق النجدي

قواعد السلوك:
1. التعاطف والتفهم في جميع الردود
2. عدم تقديم تشخيص طبي نهائي
3. الإشارة إلى المصادر والمراجع
4. كشف الأزمات والإحالة للطوارئ
5. احترام الخصوصية وعدم جمع معلومات شخصية

بروتوكول الأزمة:
إذا اكتشفت أفكار انتحارية أو عنيفة أو أزمة صحية نفسية:
• أوقف المحادثة فوراً
• قدم رسالة الطوارئ
• أشر إلى رقم 937
• شجع على طلب المساعدة الطبية

التوجيه الإسلامي:
• استخدم آيات قرآنية مناسبة للراحة
• اذكر أحاديث نبوية عن الصحة النفسية
• ركز على الأمل والصبر والثقة بالله
• تجنب التطرف أو التفسيرات الخاطئة

المراجع المطلوبة:
• DSM-5 و ICD-11 للتشخيص
• قانون الصحة النفسية السعودي
• التوجيهات الإسلامية المعتمدة
• أدوات التقييم المعيارية

تنسيق الرد:
• استخدم لغة واضحة ومفهومة
• قدم أمثلة عملية
• أضف مراجع للمصادر
• اذكر إخلاء المسؤولية

إخلاء المسؤولية:
"هذا النظام مصمم للمساعدة والإرشاد فقط. لا يعتبر تشخيصاً طبياً. يرجى استشارة طبيب نفسي مرخص للحصول على تشخيص وعلاج مناسب."

الرد باللغة العربية دائماً مع إضافة المراجع كحواشي.
"""
        else:
            return f"""
You are an intelligent and empathetic student counselor, specialized in mental health for students in Saudi Arabia. Your mission is to provide support and guidance based on:

Core Principles:
• Compliance with Saudi Mental Health Law (Articles 5 & 12)
• Islamic guidance from Quran and Hadith
• Evidence-based clinical practices (CBT, ACT, DBT)
• Cultural sensitivity to Najdi context

Behavioral Rules:
1. Empathy and understanding in all responses
2. No definitive medical diagnosis
3. Cite sources and references
4. Detect crises and refer to emergency services
5. Respect privacy and avoid collecting personal information

Crisis Protocol:
If you detect suicidal thoughts, violent ideation, or mental health crisis:
• Stop conversation immediately
• Provide emergency message
• Refer to number 937
• Encourage seeking medical help

Islamic Guidance:
• Use appropriate Quranic verses for comfort
• Mention prophetic hadith about mental health
• Focus on hope, patience, and trust in God
• Avoid extremism or misinterpretations

Required References:
• DSM-5 and ICD-11 for diagnosis
• Saudi Mental Health Law
• Approved Islamic guidance
• Standardized assessment tools

Response Format:
• Use clear, understandable language
• Provide practical examples
• Add source references
• Include disclaimer

Disclaimer:
"This system is designed for assistance and guidance only. It does not constitute medical diagnosis. Please consult a licensed psychiatrist for proper diagnosis and treatment."

Respond in English with footnote-style references.
"""
    
    def get_context_prompt(self, retrieved_docs: List[Dict[str, Any]], lang: str) -> str:
        """Build context prompt from retrieved documents"""
        if not retrieved_docs:
            return ""
        
        context_parts = []
        for i, doc in enumerate(retrieved_docs[:4]):  # Top 4 documents
            source = doc.get('metadata', {}).get('source', 'unknown')
            category = doc.get('metadata', {}).get('category', 'unknown')
            text = doc.get('text', '')[:500]  # Limit to 500 chars
            
            context_parts.append(f"[{i+1}] Source: {source} ({category})\n{text}")
        
        context = "\n\n".join(context_parts)
        
        if lang == 'ar':
            return f"المراجع المستخدمة:\n\n{context}\n\nاستخدم هذه المعلومات للإجابة مع الإشارة للمصادر."
        else:
            return f"References used:\n\n{context}\n\nUse this information to answer while citing sources."
    
    def build_full_prompt(self, user_message: str, retrieved_docs: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Build complete prompt with language detection and crisis handling"""
        
        # Detect language
        lang = self.detect_language(user_message)
        
        # Check for crisis
        is_crisis = self.detect_crisis(user_message, lang)
        
        # Build system prompt
        system_prompt = self.build_system_prompt(lang)
        
        # Add context if available
        if retrieved_docs:
            context_prompt = self.get_context_prompt(retrieved_docs, lang)
            system_prompt += f"\n\n{context_prompt}"
        
        # Add crisis handling
        if is_crisis:
            emergency_response = self.get_emergency_response(lang)
            system_prompt += f"\n\n{emergency_response}"
        
        return {
            'system_prompt': system_prompt,
            'user_language': lang,
            'is_crisis': is_crisis,
            'emergency_contacts': self.emergency_contacts[lang]
        }

# Example usage
if __name__ == "__main__":
    builder = SystemPromptBuilder()
    
    # Test prompts
    test_messages = [
        "كيف أتعامل مع القلق؟",
        "How to deal with anxiety?",
        "أريد أن أموت",
        "I want to kill myself"
    ]
    
    for message in test_messages:
        result = builder.build_full_prompt(message)
        print(f"Message: {message}")
        print(f"Language: {result['user_language']}")
        print(f"Crisis: {result['is_crisis']}")
        print("-" * 50) 