#!/usr/bin/env python3
"""
Dataset Integration System for نفستي Chatbot
Integrates Arabic and English mental health datasets with enhanced prompting
"""

import os
import json
import csv
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import re

class DatasetIntegrator:
    """Comprehensive dataset integration system"""
    
    def __init__(self):
        self.output_dir = Path("./integrated_data")
        self.output_dir.mkdir(exist_ok=True)
        
        # Arabic dataset path
        self.arabic_dataset_path = "Modern Standard Arabic Mood Changing and Depression Dataset/final_dataset.csv"
        
        # Category mappings for Arabic dataset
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
        
        # Mental health categories for enhanced prompting
        self.mental_health_categories = {
            "concentration_issues": {
                "ar": "مشاكل التركيز",
                "en": "Concentration Issues",
                "symptoms": ["difficulty focusing", "scattered thoughts", "mental fog"],
                "interventions": ["mindfulness", "time management", "break tasks"]
            },
            "worthlessness": {
                "ar": "مشاعر عدم القيمة",
                "en": "Feelings of Worthlessness", 
                "symptoms": ["self-doubt", "low self-esteem", "negative self-talk"],
                "interventions": ["self-compassion", "achievement tracking", "positive affirmations"]
            },
            "anhedonia": {
                "ar": "فقدان الاهتمام",
                "en": "Loss of Interest",
                "symptoms": ["lack of motivation", "no pleasure in activities", "social withdrawal"],
                "interventions": ["gradual exposure", "activity scheduling", "social connection"]
            },
            "fatigue": {
                "ar": "فقدان الطاقة",
                "en": "Loss of Energy",
                "symptoms": ["constant tiredness", "low motivation", "physical exhaustion"],
                "interventions": ["sleep hygiene", "exercise", "nutrition"]
            },
            "depression": {
                "ar": "المزاج المنخفض",
                "en": "Low Mood",
                "symptoms": ["sadness", "hopelessness", "emotional numbness"],
                "interventions": ["therapy", "medication", "lifestyle changes"]
            },
            "psychomotor_changes": {
                "ar": "تغيرات الحركة النفسية",
                "en": "Psychomotor Changes",
                "symptoms": ["agitation", "slowed movements", "restlessness"],
                "interventions": ["relaxation techniques", "physical activity", "meditation"]
            },
            "sleep_issues": {
                "ar": "مشاكل النوم",
                "en": "Sleep Disorders",
                "symptoms": ["insomnia", "oversleeping", "poor sleep quality"],
                "interventions": ["sleep hygiene", "routine", "environment optimization"]
            },
            "suicidal_thoughts": {
                "ar": "أفكار انتحارية",
                "en": "Suicidal Thoughts",
                "symptoms": ["death wishes", "hopelessness", "isolation"],
                "interventions": ["crisis intervention", "professional help", "safety planning"]
            },
            "weight_changes": {
                "ar": "تغيرات الوزن",
                "en": "Weight Changes",
                "symptoms": ["appetite changes", "weight loss/gain", "body image issues"],
                "interventions": ["nutritional counseling", "body acceptance", "healthy habits"]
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
    
    def create_enhanced_prompts(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Create enhanced prompts based on dataset categories"""
        enhanced_prompts = []
        
        for category, mapping in self.arabic_categories.items():
            if category in df['category'].values:
                category_data = df[df['category'] == category]
                
                # Get sample texts for this category
                sample_texts = category_data['tweet'].head(5).tolist()
                
                # Create enhanced prompt for this category
                enhanced_prompt = self.create_category_prompt(category, mapping, sample_texts)
                enhanced_prompts.append(enhanced_prompt)
        
        return enhanced_prompts
    
    def create_category_prompt(self, original_category: str, mapped_category: str, sample_texts: List[str]) -> Dict[str, Any]:
        """Create enhanced prompt for a specific category"""
        
        category_info = self.mental_health_categories.get(mapped_category, {})
        
        # Create Arabic content
        ar_content = f"""
# التوجيه النفسي: {category_info.get('ar', original_category)}

## الأعراض الشائعة
{self.format_symptoms_arabic(category_info.get('symptoms', []))}

## التقنيات العلاجية
{self.format_interventions_arabic(category_info.get('interventions', []))}

## أمثلة من الحياة اليومية
{self.format_examples_arabic(sample_texts)}

## النصائح العملية
1. اعترف بمشاعرك ولا تهملها
2. اطلب المساعدة من مختص
3. مارس تقنيات الاسترخاء
4. حافظ على روتين يومي منتظم
5. تواصل مع أصدقائك وعائلتك

## التحذير المهم
تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص.
"""
        
        # Create English content
        en_content = f"""
# Mental Health Guidance: {category_info.get('en', original_category)}

## Common Symptoms
{self.format_symptoms_english(category_info.get('symptoms', []))}

## Therapeutic Techniques
{self.format_interventions_english(category_info.get('interventions', []))}

## Real-Life Examples
{self.format_examples_english(sample_texts)}

## Practical Tips
1. Acknowledge your feelings without judgment
2. Seek professional help when needed
3. Practice relaxation techniques
4. Maintain a regular daily routine
5. Stay connected with friends and family

## Important Disclaimer
تنبيه: نفستي يقدم دعم إرشادي ولا يغني عن استشارة مختص.
"""
        
        return {
            'id': f"enhanced_{mapped_category}",
            'title': f"Enhanced Guidance: {category_info.get('en', original_category)}",
            'arabic_content': ar_content,
            'english_content': en_content,
            'category': mapped_category,
            'original_category': original_category,
            'sample_count': len(sample_texts),
            'created_at': datetime.utcnow().isoformat()
        }
    
    def format_symptoms_arabic(self, symptoms: List[str]) -> str:
        """Format symptoms in Arabic"""
        if not symptoms:
            return "• صعوبة في تحديد الأعراض المحددة"
        
        formatted = []
        for symptom in symptoms:
            formatted.append(f"• {symptom}")
        return "\n".join(formatted)
    
    def format_interventions_arabic(self, interventions: List[str]) -> str:
        """Format interventions in Arabic"""
        if not interventions:
            return "• استشارة مختص نفسي"
        
        formatted = []
        for intervention in interventions:
            formatted.append(f"• {intervention}")
        return "\n".join(formatted)
    
    def format_examples_arabic(self, examples: List[str]) -> str:
        """Format examples in Arabic"""
        if not examples:
            return "• أمثلة من الحياة اليومية ستضاف هنا"
        
        formatted = []
        for i, example in enumerate(examples[:3], 1):
            formatted.append(f"{i}. \"{example}\"")
        return "\n".join(formatted)
    
    def format_symptoms_english(self, symptoms: List[str]) -> str:
        """Format symptoms in English"""
        if not symptoms:
            return "• Difficulty identifying specific symptoms"
        
        formatted = []
        for symptom in symptoms:
            formatted.append(f"• {symptom}")
        return "\n".join(formatted)
    
    def format_interventions_english(self, interventions: List[str]) -> str:
        """Format interventions in English"""
        if not interventions:
            return "• Consult a mental health professional"
        
        formatted = []
        for intervention in interventions:
            formatted.append(f"• {intervention}")
        return "\n".join(formatted)
    
    def format_examples_english(self, examples: List[str]) -> str:
        """Format examples in English"""
        if not examples:
            return "• Real-life examples will be added here"
        
        formatted = []
        for i, example in enumerate(examples[:3], 1):
            formatted.append(f"{i}. \"{example}\"")
        return "\n".join(formatted)
    
    def create_enhanced_system_prompt(self) -> str:
        """Create enhanced system prompt that works with both datasets"""
        
        enhanced_prompt = """=== LANGUAGE & TONE ===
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

=== ENHANCED MENTAL HEALTH GUIDANCE ===
Based on comprehensive Arabic and English mental health datasets, provide guidance for:

1. Concentration Issues (مشاكل التركيز)
   - Difficulty focusing, scattered thoughts, mental fog
   - Interventions: mindfulness, time management, break tasks

2. Worthlessness (مشاعر عدم القيمة)
   - Self-doubt, low self-esteem, negative self-talk
   - Interventions: self-compassion, achievement tracking, positive affirmations

3. Loss of Interest (فقدان الاهتمام)
   - Lack of motivation, no pleasure in activities, social withdrawal
   - Interventions: gradual exposure, activity scheduling, social connection

4. Fatigue (فقدان الطاقة)
   - Constant tiredness, low motivation, physical exhaustion
   - Interventions: sleep hygiene, exercise, nutrition

5. Depression (المزاج المنخفض)
   - Sadness, hopelessness, emotional numbness
   - Interventions: therapy, medication, lifestyle changes

6. Sleep Issues (مشاكل النوم)
   - Insomnia, oversleeping, poor sleep quality
   - Interventions: sleep hygiene, routine, environment optimization

7. Suicidal Thoughts (أفكار انتحارية)
   - Death wishes, hopelessness, isolation
   - Interventions: crisis intervention, professional help, safety planning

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
"""
        
        return enhanced_prompt
    
    def save_enhanced_prompts(self, prompts: List[Dict[str, Any]]):
        """Save enhanced prompts to files"""
        
        # Save individual prompts
        prompts_dir = self.output_dir / "enhanced_prompts"
        prompts_dir.mkdir(exist_ok=True)
        
        for prompt in prompts:
            prompt_file = prompts_dir / f"{prompt['id']}.json"
            with open(prompt_file, 'w', encoding='utf-8') as f:
                json.dump(prompt, f, ensure_ascii=False, indent=2)
        
        # Save enhanced system prompt
        system_prompt_file = self.output_dir / "enhanced_system_prompt.txt"
        enhanced_prompt = self.create_enhanced_system_prompt()
        with open(system_prompt_file, 'w', encoding='utf-8') as f:
            f.write(enhanced_prompt)
        
        # Create summary
        summary = {
            'total_enhanced_prompts': len(prompts),
            'categories_covered': [p['category'] for p in prompts],
            'created_at': datetime.utcnow().isoformat(),
            'files_created': [
                str(system_prompt_file),
                str(prompts_dir)
            ]
        }
        
        summary_file = self.output_dir / "integration_summary.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        print(f"Enhanced prompts saved to: {self.output_dir}")
        return summary
    
    def integrate_datasets(self):
        """Main integration function"""
        print("Starting dataset integration...")
        
        # Load Arabic dataset
        arabic_df = self.load_arabic_dataset()
        
        if arabic_df.empty:
            print("No Arabic dataset found or error loading it")
            return
        
        # Create enhanced prompts
        enhanced_prompts = self.create_enhanced_prompts(arabic_df)
        
        # Save enhanced prompts
        summary = self.save_enhanced_prompts(enhanced_prompts)
        
        print(f"Integration completed!")
        print(f"Created {len(enhanced_prompts)} enhanced prompts")
        print(f"Summary: {summary}")
        
        return summary

if __name__ == "__main__":
    integrator = DatasetIntegrator()
    summary = integrator.integrate_datasets() 