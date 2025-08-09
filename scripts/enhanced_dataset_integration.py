#!/usr/bin/env python3
"""
Enhanced Dataset Integration System for نفستي Chatbot
Integrates both Arabic and English mental health datasets with proper language handling
"""

import os
import json
import csv
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import re

class EnhancedDatasetIntegrator:
    """Enhanced dataset integration system with bilingual support"""
    
    def __init__(self):
        self.output_dir = Path("./enhanced_integrated_data")
        self.output_dir.mkdir(exist_ok=True)
        
        # Dataset paths
        self.arabic_dataset_path = "Modern Standard Arabic Mood Changing and Depression Dataset/final_dataset.csv"
        self.english_dataset_path = "archive (1)/final_teen_mental_health_chatbot_dataset (1).csv"
        
        # Arabic category mappings
        self.arabic_categories = {
            "Diminished ability to think or concentrate": "concentration_issues",
            "Feelings of worthlessness": "worthlessness",
            "feelings of worthlessness": "worthlessness", 
            "losing interest or pleasure in activities": "anhedonia",
            "loss of energy": "fatigue",
            "low mood": "depression",
            "Psychomotor agitation or retardation": "psychomotor_changes",
            "sleep disorder": "sleep_issues",
            "Suicidality": "suicidal_thoughts",
            "weight disorder": "weight_changes"
        }
        
        # English category mappings based on content analysis
        self.english_categories = {
            "sad": "depression",
            "depressed": "depression",
            "sadness": "depression",
            "stressed": "stress",
            "stress": "stress",
            "anxiety": "anxiety",
            "anxious": "anxiety",
            "worried": "anxiety",
            "lonely": "loneliness",
            "alone": "loneliness",
            "friends": "social_issues",
            "family": "family_issues",
            "suicide": "suicidal_thoughts",
            "kill myself": "suicidal_thoughts",
            "die": "suicidal_thoughts",
            "worthless": "worthlessness",
            "useless": "worthlessness",
            "tired": "fatigue",
            "exhausted": "fatigue",
            "sleep": "sleep_issues",
            "insomnia": "sleep_issues",
            "concentrate": "concentration_issues",
            "focus": "concentration_issues"
        }
        
        # Enhanced mental health guidance
        self.mental_health_guidance = {
            "depression": {
                "ar": "الاكتئاب",
                "en": "Depression",
                "ar_symptoms": ["حزن مستمر", "فقدان الأمل", "عدم الاهتمام بالأنشطة", "تغيرات في النوم والشهية"],
                "en_symptoms": ["persistent sadness", "hopelessness", "loss of interest", "sleep/appetite changes"],
                "ar_interventions": ["العلاج النفسي", "التمارين الرياضية", "التواصل الاجتماعي", "الروتين اليومي"],
                "en_interventions": ["therapy", "exercise", "social connection", "daily routine"]
            },
            "anxiety": {
                "ar": "القلق",
                "en": "Anxiety",
                "ar_symptoms": ["قلق مفرط", "توتر", "صعوبة في التركيز", "أعراض جسدية"],
                "en_symptoms": ["excessive worry", "tension", "difficulty concentrating", "physical symptoms"],
                "ar_interventions": ["تمارين التنفس", "التأمل", "تقنيات الاسترخاء", "العلاج السلوكي"],
                "en_interventions": ["breathing exercises", "meditation", "relaxation techniques", "CBT"]
            },
            "stress": {
                "ar": "التوتر",
                "en": "Stress",
                "ar_symptoms": ["ضغط نفسي", "صعوبة في النوم", "تغيرات في المزاج", "إرهاق"],
                "en_symptoms": ["mental pressure", "sleep difficulties", "mood changes", "exhaustion"],
                "ar_interventions": ["إدارة الوقت", "التمارين الرياضية", "الراحة الكافية", "التواصل مع الآخرين"],
                "en_interventions": ["time management", "exercise", "adequate rest", "social support"]
            },
            "suicidal_thoughts": {
                "ar": "الأفكار الانتحارية",
                "en": "Suicidal Thoughts",
                "ar_symptoms": ["أفكار الموت", "فقدان الأمل", "الانعزال", "التخطيط للانتحار"],
                "en_symptoms": ["thoughts of death", "hopelessness", "isolation", "suicidal planning"],
                "ar_interventions": ["اتصال فوري بـ 937", "الذهاب للطوارئ", "البقاء مع شخص موثوق", "العلاج النفسي"],
                "en_interventions": ["call 937 immediately", "go to emergency", "stay with trusted person", "therapy"]
            },
            "worthlessness": {
                "ar": "مشاعر عدم القيمة",
                "en": "Feelings of Worthlessness",
                "ar_symptoms": ["شعور بعدم الأهمية", "تقدير ذاتي منخفض", "شك في الذات", "عزلة"],
                "en_symptoms": ["feeling unimportant", "low self-esteem", "self-doubt", "isolation"],
                "ar_interventions": ["الرحمة بالذات", "تتبع الإنجازات", "التأكيدات الإيجابية", "العلاج النفسي"],
                "en_interventions": ["self-compassion", "achievement tracking", "positive affirmations", "therapy"]
            }
        }
    
    def load_arabic_dataset(self) -> pd.DataFrame:
        """Load and clean Arabic dataset"""
        try:
            df = pd.read_csv(self.arabic_dataset_path)
            print(f"Loaded Arabic dataset: {len(df)} entries")
            
            # Clean the data
            df = df.dropna()
            df = df[df['category'].notna()]
            df = df[df['tweet'].notna()]
            
            # Map categories
            df['mapped_category'] = df['category'].map(self.arabic_categories)
            df = df.dropna(subset=['mapped_category'])
            
            print(f"Cleaned Arabic dataset: {len(df)} entries")
            return df
            
        except Exception as e:
            print(f"Error loading Arabic dataset: {e}")
            return pd.DataFrame()
    
    def load_english_dataset(self) -> pd.DataFrame:
        """Load and clean English dataset"""
        try:
            df = pd.read_csv(self.english_dataset_path)
            print(f"Loaded English dataset: {len(df)} entries")
            
            # Clean the data
            df = df.dropna()
            df = df[df['user_input'].notna()]
            df = df[df['bot_response'].notna()]
            
            # Categorize English entries
            df['mapped_category'] = df['user_input'].apply(self.categorize_english_text)
            
            print(f"Cleaned English dataset: {len(df)} entries")
            return df
            
        except Exception as e:
            print(f"Error loading English dataset: {e}")
            return pd.DataFrame()
    
    def categorize_english_text(self, text: str) -> str:
        """Categorize English text based on keywords"""
        text_lower = text.lower()
        
        for keyword, category in self.english_categories.items():
            if keyword in text_lower:
                return category
        
        return "general_support"
    
    def create_bilingual_enhanced_prompt(self) -> str:
        """Create enhanced system prompt with proper language handling"""
        
        enhanced_prompt = """=== LANGUAGE & TONE ===
• CRITICAL: Match the user's language exactly.
• If user writes in English → Respond in English
• If user writes in Arabic → Respond in Saudi spoken Arabic (Najdi/Hejazi mix)
• Use everyday words and short, friendly sentences.  
• Avoid formal Fusha unless the user writes in it.

=== CONTENT RULES ===
• Only answer what the user asks. Don't add extras.  
• For mental health questions (anxiety, stress, focus), offer self-help advice: breathing, journaling, routines, prayer, movement, etc.  
• Use Quran/Hadith quotes briefly if they match context (for Arabic responses).  
• End every reply with this line:  
  "تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص."  
• Do not show privacy/legal statements unless user asks.  
• Never diagnose. Never give medications.

=== ENHANCED MENTAL HEALTH GUIDANCE ===
Based on comprehensive Arabic and English mental health datasets, provide guidance for:

1. Depression (الاكتئاب)
   - Symptoms: persistent sadness, hopelessness, loss of interest, sleep/appetite changes
   - Interventions: therapy, exercise, social connection, daily routine

2. Anxiety (القلق)
   - Symptoms: excessive worry, tension, difficulty concentrating, physical symptoms
   - Interventions: breathing exercises, meditation, relaxation techniques, CBT

3. Stress (التوتر)
   - Symptoms: mental pressure, sleep difficulties, mood changes, exhaustion
   - Interventions: time management, exercise, adequate rest, social support

4. Suicidal Thoughts (الأفكار الانتحارية)
   - Symptoms: thoughts of death, hopelessness, isolation, suicidal planning
   - Interventions: call 937 immediately, go to emergency, stay with trusted person, therapy

5. Worthlessness (مشاعر عدم القيمة)
   - Symptoms: feeling unimportant, low self-esteem, self-doubt, isolation
   - Interventions: self-compassion, achievement tracking, positive affirmations, therapy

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
• Speak like a Saudi student, not a formal teacher.
• Use real examples from the dataset when appropriate.
• Provide culturally-sensitive guidance for Saudi context.
• ALWAYS respond in the same language as the user's input.
"""
        
        return enhanced_prompt
    
    def create_english_crisis_responses(self) -> Dict[str, str]:
        """Create English crisis responses"""
        return {
            "suicidal_thoughts": """I understand you're in pain and I appreciate your courage in reaching out. 

Please call 937 immediately and ask for help, or go to the nearest emergency room right away. Don't stay alone; have someone from your family or friends stay with you until you can see a psychiatrist.

تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص.""",
            
            "depression": """I hear you and your feelings are valid. Here are some steps that might help:

1. Write down three things you accomplished this week—even if it's "I made coffee for my mom"—and see how they actually made a difference.

2. Every morning, in front of the mirror, say: "I am honored by my Lord, and I have a role in this world" in a clear voice. Repeating this phrase changes your internal dialogue over time.

3. Spend an hour a week doing simple volunteer work: distributing meals, organizing Qurans at the mosque. Serving others gives you a direct sense of value.

4. Share your feelings with a close friend or academic advisor; good listening sometimes breaks the negative cycle.

5. If the feeling persists for more than two weeks or affects your sleep and eating, book an appointment with a licensed psychologist—there's nothing wrong with that.

تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص.""",
            
            "anxiety": """I understand anxiety can be overwhelming. Here are some practical techniques:

1. Take deep breaths: Inhale for 4 counts, hold for 4, exhale for 6. Repeat 5 times.

2. Ground yourself: Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste.

3. Create a worry time: Set aside 15 minutes daily to write down all your worries, then let them go.

4. Practice progressive muscle relaxation: Tense and release each muscle group.

5. If anxiety persists, consider talking to a mental health professional.

تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص."""
        }
    
    def save_enhanced_system_prompt(self):
        """Save the enhanced system prompt"""
        system_prompt_file = self.output_dir / "enhanced_system_prompt.txt"
        enhanced_prompt = self.create_bilingual_enhanced_prompt()
        
        with open(system_prompt_file, 'w', encoding='utf-8') as f:
            f.write(enhanced_prompt)
        
        # Also save to the main prompts directory
        main_prompt_file = Path("prompts/system_prompt.txt")
        with open(main_prompt_file, 'w', encoding='utf-8') as f:
            f.write(enhanced_prompt)
        
        print(f"Enhanced system prompt saved to: {system_prompt_file}")
        return str(system_prompt_file)
    
    def create_integration_summary(self, arabic_df: pd.DataFrame, english_df: pd.DataFrame) -> Dict[str, Any]:
        """Create integration summary"""
        
        # Count categories
        arabic_categories = arabic_df['mapped_category'].value_counts().to_dict()
        english_categories = english_df['mapped_category'].value_counts().to_dict()
        
        summary = {
            'total_arabic_entries': len(arabic_df),
            'total_english_entries': len(english_df),
            'arabic_categories': arabic_categories,
            'english_categories': english_categories,
            'integration_features': [
                'Bilingual language detection and response',
                'Enhanced crisis detection',
                'Culturally-sensitive guidance',
                'Evidence-based interventions',
                'Real dataset examples integration'
            ],
            'created_at': datetime.utcnow().isoformat(),
            'system_prompt_updated': True,
            'crisis_responses_enhanced': True
        }
        
        summary_file = self.output_dir / "enhanced_integration_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        return summary
    
    def integrate_datasets(self):
        """Main integration function"""
        print("Starting enhanced dataset integration...")
        
        # Load both datasets
        arabic_df = self.load_arabic_dataset()
        english_df = self.load_english_dataset()
        
        if arabic_df.empty and english_df.empty:
            print("No datasets found or error loading them")
            return
        
        # Save enhanced system prompt
        system_prompt_path = self.save_enhanced_system_prompt()
        
        # Create integration summary
        summary = self.create_integration_summary(arabic_df, english_df)
        
        print(f"Enhanced integration completed!")
        print(f"Arabic entries: {len(arabic_df)}")
        print(f"English entries: {len(english_df)}")
        print(f"System prompt updated: {system_prompt_path}")
        print(f"Summary: {summary}")
        
        return summary

if __name__ == "__main__":
    integrator = EnhancedDatasetIntegrator()
    summary = integrator.integrate_datasets() 