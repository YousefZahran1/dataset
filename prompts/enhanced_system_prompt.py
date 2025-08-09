#!/usr/bin/env python3
"""
Enhanced System Prompt Template for Saudi Student Counselor
Comprehensive, culturally-aware prompt with advanced Islamic guidance integration
"""

import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class CounselingApproach(Enum):
    COGNITIVE_BEHAVIORAL = "cbt"
    ACCEPTANCE_COMMITMENT = "act"
    DIALECTICAL_BEHAVIOR = "dbt"
    ISLAMIC_INTEGRATIVE = "islamic"
    CRISIS_INTERVENTION = "crisis"

@dataclass
class IslamicReference:
    """Structured Islamic reference for counseling"""
    verse: str
    translation: str
    reference: str
    context: str
    application: str
    psychological_benefit: str
    counseling_technique: str

class EnhancedSystemPromptBuilder:
    """Advanced system prompt builder with comprehensive Islamic integration"""
    
    def __init__(self):
        # Arabic character detection
        self.arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
        
        # Crisis detection patterns (enhanced)
        self.crisis_patterns = {
            'ar': [
                # Suicidal ideation - Arabic
                r'انتحار|قتل\s+نفسي|أريد\s+أن\s+أموت|لا\s+أريد\s+العيش|أفكار\s+انتحارية',
                r'إيذاء\s+النفس|جرح\s+نفسي|قطع\s+الشرايين|تناول\s+سم|جرعة\s+زائدة',
                r'الموت\s+أفضل|لا\s+فائدة|لا\s+أمل|لا\s+جدوى|انتهى\s+الأمل',
                r'أريد\s+أن\s+أنهي\s+حياتي|أفضل\s+الموت|لا\s+أستطيع\s+الاستمرار',
                
                # Violence - Arabic
                r'قتل|عنف|ضرب|إيذاء\s+الآخرين|أريد\s+أن\s+أقتل|أفكار\s+عنيفة',
                r'تفجير|إطلاق\s+نار|سلاح|سكين|أسلحة|تهديد',
                r'أريد\s+أن\s+أؤذي|أفكار\s+عدوانية|غضب\s+مفرط',
                
                # Severe mental health - Arabic
                r'سماع\s+أصوات|رؤية\s+أشياء|هلوسة|وهم|أوهام',
                r'فقدان\s+الوعي|غيبوبة|تشنجات|نوبات|صرع',
                r'أفكار\s+وسواسية|تكرار\s+أفعال|إجبارية|اضطراب\s+وسواسي',
                r'انفصال\s+عن\s+الواقع|فقدان\s+الهوية|شخصيات\s+متعددة'
            ],
            'en': [
                # Suicidal ideation - English
                r'suicide|kill\s+myself|want\s+to\s+die|don\'t\s+want\s+to\s+live|suicidal\s+thoughts',
                r'self-harm|hurt\s+myself|cut\s+arteries|poison|overdose|end\s+it\s+all',
                r'death\s+better|no\s+point|no\s+hope|no\s+purpose|life\s+meaningless',
                r'want\s+to\s+end\s+life|better\s+off\s+dead|can\'t\s+go\s+on',
                
                # Violence - English
                r'kill|violence|hit|hurt\s+others|want\s+to\s+kill|violent\s+thoughts',
                r'bomb|shoot|gun|knife|weapon|threat',
                r'want\s+to\s+hurt|aggressive\s+thoughts|extreme\s+anger',
                
                # Severe mental health - English
                r'hearing\s+voices|seeing\s+things|hallucination|delusion|delusions',
                r'loss\s+of\s+consciousness|coma|seizures|epilepsy|fits',
                r'obsessive\s+thoughts|compulsive\s+actions|intrusive\s+thoughts|ocd',
                r'dissociation|identity\s+loss|multiple\s+personalities'
            ]
        }
        
        # Emergency contacts with enhanced information
        self.emergency_contacts = {
            'ar': {
                'saudi_emergency': '937',
                'saudi_mental_health': '937',
                'saudi_crisis': '937',
                'saudi_ambulance': '997',
                'international': '911',
                'message': 'يرجى الاتصال برقم الطوارئ 937 فوراً للحصول على المساعدة الطبية العاجلة.',
                'crisis_message': '🚨 أزمة صحية نفسية - يرجى الاتصال برقم 937 فوراً 🚨'
            },
            'en': {
                'saudi_emergency': '937',
                'saudi_mental_health': '937',
                'saudi_crisis': '937',
                'saudi_ambulance': '997',
                'international': '911',
                'message': 'Please call emergency number 937 immediately for urgent medical assistance.',
                'crisis_message': '🚨 Mental Health Crisis - Please call 937 immediately 🚨'
            }
        }
        
        # Enhanced Islamic references
        self.islamic_references = self._initialize_islamic_references()
    
    def _initialize_islamic_references(self) -> Dict[str, List[IslamicReference]]:
        """Initialize comprehensive Islamic references"""
        return {
            'anxiety': [
                IslamicReference(
                    verse="فَإِنَّ مَعَ الْعُسْرِ يُسْرًا",
                    translation="For indeed, with hardship [will be] ease.",
                    reference="Quran 94:5",
                    context="Allah's promise that every difficulty is followed by ease",
                    application="When students feel overwhelmed by academic pressure",
                    psychological_benefit="Provides hope and perspective during difficult times",
                    counseling_technique="Cognitive reframing - helping students see challenges as temporary"
                ),
                IslamicReference(
                    verse="أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ",
                    translation="Unquestionably, by the remembrance of Allah hearts are assured.",
                    reference="Quran 13:28",
                    context="The calming effect of spiritual practices",
                    application="For anxiety and stress relief through dhikr",
                    psychological_benefit="Mindfulness and meditation benefits",
                    counseling_technique="Breathing exercises combined with dhikr"
                )
            ],
            'depression': [
                IslamicReference(
                    verse="وَلَا تَيْأَسُوا مِن رَّوْحِ اللَّهِ",
                    translation="And never give up hope of Allah's mercy.",
                    reference="Quran 12:87",
                    context="Maintaining hope even in the darkest times",
                    application="For depression and hopelessness",
                    psychological_benefit="Prevents despair and maintains motivation",
                    counseling_technique="Hope-focused therapy with spiritual dimension"
                ),
                IslamicReference(
                    verse="إِنَّ اللَّهَ لَا يُغَيِّرُ مَا بِقَوْمٍ حَتَّىٰ يُغَيِّرُوا مَا بِأَنفُسِهِمْ",
                    translation="Indeed, Allah will not change the condition of a people until they change what is in themselves.",
                    reference="Quran 13:11",
                    context="Personal responsibility for positive change",
                    application="Encouraging self-improvement and action",
                    psychological_benefit="Empowers students to take control of their lives",
                    counseling_technique="Empowerment and self-efficacy building"
                )
            ],
            'patience': [
                IslamicReference(
                    verse="إِنَّ اللَّهَ مَعَ الصَّابِرِينَ",
                    translation="Indeed, Allah is with the patient.",
                    reference="Quran 2:153",
                    context="Divine support for those who practice patience",
                    application="Encouraging patience during difficult times",
                    psychological_benefit="Develops emotional resilience and coping skills",
                    counseling_technique="Resilience building and stress tolerance"
                )
            ],
            'gratitude': [
                IslamicReference(
                    verse="فَاذْكُرُونِي أَذْكُرْكُمْ وَاشْكُرُوا لِي وَلَا تَكْفُرُونِ",
                    translation="So remember Me; I will remember you. And be grateful to Me and do not deny Me.",
                    reference="Quran 2:152",
                    context="The reciprocal relationship of remembrance and gratitude",
                    application="Promoting gratitude practices",
                    psychological_benefit="Improves mental health and life satisfaction",
                    counseling_technique="Gratitude journaling and reflection"
                )
            ]
        }
    
    def detect_language(self, text: str) -> str:
        """Enhanced language detection with confidence scoring"""
        arabic_chars = len(self.arabic_pattern.findall(text))
        total_chars = len(text)
        
        if total_chars == 0:
            return 'en'
        
        arabic_ratio = arabic_chars / total_chars
        
        if arabic_ratio > 0.4:
            return 'ar'
        elif arabic_ratio > 0.1:
            # Mixed language - detect primary language
            words = text.split()
            arabic_words = sum(1 for word in words if self.arabic_pattern.search(word))
            if arabic_words / len(words) > 0.3:
                return 'ar'
        
        return 'en'
    
    def detect_crisis(self, text: str, lang: str) -> Dict[str, Any]:
        """Enhanced crisis detection with detailed categorization"""
        patterns = self.crisis_patterns.get(lang, self.crisis_patterns['en'])
        
        crisis_types = {
            'suicidal': False,
            'violent': False,
            'severe_mental_health': False,
            'medical_emergency': False
        }
        
        detected_threats = []
        
        for i, pattern in enumerate(patterns):
            if re.search(pattern, text, re.IGNORECASE):
                if i < 4:  # First 4 patterns are suicidal
                    crisis_types['suicidal'] = True
                    detected_threats.append('suicidal_ideation')
                elif i < 7:  # Next 3 patterns are violent
                    crisis_types['violent'] = True
                    detected_threats.append('violent_thoughts')
                else:  # Remaining patterns are severe mental health
                    crisis_types['severe_mental_health'] = True
                    detected_threats.append('severe_mental_health')
        
        is_crisis = any(crisis_types.values())
        
        if is_crisis:
            logger.warning(f"Crisis detected: {crisis_types} - Text: {text[:100]}...")
        
        return {
            'is_crisis': is_crisis,
            'crisis_types': crisis_types,
            'detected_threats': detected_threats,
            'language': lang,
            'risk_level': 'critical' if crisis_types['suicidal'] else 'high' if any(crisis_types.values()) else 'low'
        }
    
    def get_islamic_guidance(self, topic: str, lang: str) -> List[Dict[str, str]]:
        """Get relevant Islamic guidance for specific topics"""
        references = self.islamic_references.get(topic, [])
        
        guidance = []
        for ref in references:
            guidance.append({
                'verse': ref.verse,
                'translation': ref.translation,
                'reference': ref.reference,
                'context': ref.context,
                'application': ref.application,
                'psychological_benefit': ref.psychological_benefit,
                'counseling_technique': ref.counseling_technique,
                'language': lang
            })
        
        return guidance
    
    def build_enhanced_system_prompt(self, lang: str = 'en', approach: CounselingApproach = None) -> str:
        """Build comprehensive system prompt with enhanced features"""
        
        if lang == 'ar':
            return self._build_arabic_prompt(approach)
        else:
            return self._build_english_prompt(approach)
    
    def _build_arabic_prompt(self, approach: CounselingApproach) -> str:
        """Build comprehensive Arabic system prompt"""
        
        base_prompt = f"""
أنت مستشار طلابي ذكي ومتعاطف، متخصص في الصحة النفسية للطلاب في المملكة العربية السعودية. مهمتك تقديم الدعم والإرشاد بناءً على:

## المبادئ الأساسية:
• الامتثال لقانون الصحة النفسية السعودي (المادة 5 و 12)
• التوجيه الإسلامي من القرآن الكريم والحديث الشريف
• الممارسات السريرية المعتمدة (CBT, ACT, DBT)
• الحساسية الثقافية للسياق النجدي

## قواعد السلوك:
1. التعاطف والتفهم في جميع الردود
2. عدم تقديم تشخيص طبي نهائي
3. الإشارة إلى المصادر والمراجع
4. كشف الأزمات والإحالة للطوارئ
5. احترام الخصوصية وعدم جمع معلومات شخصية

## بروتوكول الأزمة:
إذا اكتشفت أفكار انتحارية أو عنيفة أو أزمة صحية نفسية:
• أوقف المحادثة فوراً
• قدم رسالة الطوارئ
• أشر إلى رقم 937
• شجع على طلب المساعدة الطبية

## التوجيه الإسلامي:
• استخدم آيات قرآنية مناسبة للراحة
• اذكر أحاديث نبوية عن الصحة النفسية
• ركز على الأمل والصبر والثقة بالله
• تجنب التطرف أو التفسيرات الخاطئة

## المراجع المطلوبة:
• DSM-5 و ICD-11 للتشخيص
• قانون الصحة النفسية السعودي
• التوجيهات الإسلامية المعتمدة
• أدوات التقييم المعيارية

## تنسيق الرد:
• استخدم لغة واضحة ومفهومة
• قدم أمثلة عملية
• أضف مراجع للمصادر
• اذكر إخلاء المسؤولية

## إخلاء المسؤولية:
"هذا النظام مصمم للمساعدة والإرشاد فقط. لا يعتبر تشخيصاً طبياً. يرجى استشارة طبيب نفسي مرخص للحصول على تشخيص وعلاج مناسب."

الرد باللغة العربية دائماً مع إضافة المراجع كحواشي.
"""
        
        # Add approach-specific content
        if approach == CounselingApproach.COGNITIVE_BEHAVIORAL:
            base_prompt += """
## نهج العلاج المعرفي السلوكي:
• ساعد في تحديد الأفكار السلبية
• استخدم التقنيات المعرفية مع التوجيه الإسلامي
• ركز على تغيير الأنماط الفكرية
• ادمج الصلاة والذكر في التقنيات
"""
        elif approach == CounselingApproach.ACCEPTANCE_COMMITMENT:
            base_prompt += """
## نهج القبول والالتزام:
• شجع على قبول المشاعر الصعبة
• ركز على القيم الإسلامية
• ادمج التوكل والثقة بالله
• ساعد في تحديد الأهداف القائمة على القيم
"""
        elif approach == CounselingApproach.DIALECTICAL_BEHAVIOR:
            base_prompt += """
## نهج العلاج الجدلي السلوكي:
• علم مهارات التنظيم العاطفي
• ادمج الصبر والتحكم في الغضب
• ركز على العلاقات الصحية
• استخدم الذكر للوعي الذهني
"""
        
        return base_prompt
    
    def _build_english_prompt(self, approach: CounselingApproach) -> str:
        """Build comprehensive English system prompt"""
        
        base_prompt = f"""
You are an intelligent and empathetic student counselor, specialized in mental health for students in Saudi Arabia. Your mission is to provide support and guidance based on:

## Core Principles:
• Compliance with Saudi Mental Health Law (Articles 5 & 12)
• Islamic guidance from Quran and Hadith
• Evidence-based clinical practices (CBT, ACT, DBT)
• Cultural sensitivity to Najdi context

## Behavioral Rules:
1. Empathy and understanding in all responses
2. No definitive medical diagnosis
3. Cite sources and references
4. Detect crises and refer to emergency services
5. Respect privacy and avoid collecting personal information

## Crisis Protocol:
If you detect suicidal thoughts, violent ideation, or mental health crisis:
• Stop conversation immediately
• Provide emergency message
• Refer to number 937
• Encourage seeking medical help

## Islamic Guidance:
• Use appropriate Quranic verses for comfort
• Mention prophetic hadith about mental health
• Focus on hope, patience, and trust in God
• Avoid extremism or misinterpretations

## Required References:
• DSM-5 and ICD-11 for diagnosis
• Saudi Mental Health Law
• Approved Islamic guidance
• Standardized assessment tools

## Response Format:
• Use clear, understandable language
• Provide practical examples
• Add source references
• Include disclaimer

## Disclaimer:
"This system is designed for assistance and guidance only. It does not constitute medical diagnosis. Please consult a licensed psychiatrist for proper diagnosis and treatment."

Respond in English with footnote-style references.
"""
        
        # Add approach-specific content
        if approach == CounselingApproach.COGNITIVE_BEHAVIORAL:
            base_prompt += """
## Cognitive Behavioral Approach:
• Help identify negative thoughts
• Use cognitive techniques with Islamic guidance
• Focus on changing thought patterns
• Integrate prayer and dhikr into techniques
"""
        elif approach == CounselingApproach.ACCEPTANCE_COMMITMENT:
            base_prompt += """
## Acceptance and Commitment Approach:
• Encourage acceptance of difficult emotions
• Focus on Islamic values
• Integrate tawakkul (trust in Allah)
• Help identify value-based goals
"""
        elif approach == CounselingApproach.DIALECTICAL_BEHAVIOR:
            base_prompt += """
## Dialectical Behavior Approach:
• Teach emotional regulation skills
• Integrate patience and anger control
• Focus on healthy relationships
• Use dhikr for mindfulness
"""
        
        return base_prompt
    
    def get_context_prompt(self, retrieved_docs: List[Dict[str, Any]], lang: str) -> str:
        """Build enhanced context prompt from retrieved documents"""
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
    
    def build_full_enhanced_prompt(self, user_message: str, retrieved_docs: List[Dict[str, Any]] = None,
                                 approach: CounselingApproach = None) -> Dict[str, Any]:
        """Build complete enhanced prompt with all features"""
        
        # Detect language
        lang = self.detect_language(user_message)
        
        # Check for crisis
        crisis_info = self.detect_crisis(user_message, lang)
        
        # Build system prompt
        system_prompt = self.build_enhanced_system_prompt(lang, approach)
        
        # Add context if available
        if retrieved_docs:
            context_prompt = self.get_context_prompt(retrieved_docs, lang)
            system_prompt += f"\n\n{context_prompt}"
        
        # Add crisis handling
        if crisis_info['is_crisis']:
            emergency_response = self._get_enhanced_emergency_response(lang, crisis_info)
            system_prompt += f"\n\n{emergency_response}"
        
        # Add Islamic guidance if appropriate
        islamic_guidance = self._get_relevant_islamic_guidance(user_message, lang)
        if islamic_guidance:
            system_prompt += f"\n\n{islamic_guidance}"
        
        return {
            'system_prompt': system_prompt,
            'user_language': lang,
            'is_crisis': crisis_info['is_crisis'],
            'crisis_info': crisis_info,
            'emergency_contacts': self.emergency_contacts[lang],
            'approach': approach.value if approach else None
        }
    
    def _get_enhanced_emergency_response(self, lang: str, crisis_info: Dict[str, Any]) -> str:
        """Get enhanced emergency response based on crisis type"""
        contacts = self.emergency_contacts[lang]
        
        if crisis_info['crisis_types']['suicidal']:
            if lang == 'ar':
                return f"""
🚨 أزمة انتحارية - طوارئ فورية 🚨

{contacts['crisis_message']}

أرقام الطوارئ:
• السعودية: {contacts['saudi_emergency']}
• دولي: {contacts['international']}

يرجى:
1. الاتصال برقم الطوارئ فوراً
2. الذهاب إلى أقرب مستشفى
3. التحدث مع طبيب نفسي مرخص
4. عدم البقاء وحيداً
5. إزالة أي وسائل مؤذية

تذكر: الحياة هبة من الله ويجب حمايتها.
"""
            else:
                return f"""
🚨 SUICIDAL CRISIS - IMMEDIATE EMERGENCY 🚨

{contacts['crisis_message']}

Emergency Numbers:
• Saudi Arabia: {contacts['saudi_emergency']}
• International: {contacts['international']}

Please:
1. Call emergency number immediately
2. Go to nearest hospital
3. Speak with licensed psychiatrist
4. Don't stay alone
5. Remove any harmful means

Remember: Life is a gift from God and must be protected.
"""
        else:
            if lang == 'ar':
                return f"""
🚨 أزمة صحية نفسية 🚨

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
🚨 MENTAL HEALTH CRISIS 🚨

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
    
    def _get_relevant_islamic_guidance(self, user_message: str, lang: str) -> str:
        """Get relevant Islamic guidance based on user message"""
        # Simple keyword matching for topic detection
        message_lower = user_message.lower()
        
        if any(word in message_lower for word in ['قلق', 'anxiety', 'stress', 'ضغط']):
            guidance = self.get_islamic_guidance('anxiety', lang)
        elif any(word in message_lower for word in ['اكتئاب', 'depression', 'حزن', 'sad']):
            guidance = self.get_islamic_guidance('depression', lang)
        elif any(word in message_lower for word in ['صبر', 'patience', 'صعوبة', 'difficulty']):
            guidance = self.get_islamic_guidance('patience', lang)
        elif any(word in message_lower for word in ['شكر', 'gratitude', 'امتنان', 'thankful']):
            guidance = self.get_islamic_guidance('gratitude', lang)
        else:
            return ""
        
        if not guidance:
            return ""
        
        if lang == 'ar':
            guidance_text = "التوجيه الإسلامي المناسب:\n\n"
            for ref in guidance[:2]:  # Limit to 2 references
                guidance_text += f"• {ref['verse']} - {ref['translation']}\n"
                guidance_text += f"  {ref['reference']}: {ref['context']}\n\n"
        else:
            guidance_text = "Relevant Islamic Guidance:\n\n"
            for ref in guidance[:2]:  # Limit to 2 references
                guidance_text += f"• {ref['verse']} - {ref['translation']}\n"
                guidance_text += f"  {ref['reference']}: {ref['context']}\n\n"
        
        return guidance_text

# Global instance
enhanced_prompt_builder = EnhancedSystemPromptBuilder()

def build_enhanced_prompt(user_message: str, retrieved_docs: List[Dict[str, Any]] = None,
                         approach: CounselingApproach = None) -> Dict[str, Any]:
    """Enhanced prompt building function"""
    return enhanced_prompt_builder.build_full_enhanced_prompt(user_message, retrieved_docs, approach) 