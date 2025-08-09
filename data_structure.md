# Data Inventory & Folder Scheme

## Directory Structure
```
./data/
├── clinical/
│   ├── ar_dsm5_clinical_diagnostic_v5.pdf
│   ├── en_dsm5_clinical_diagnostic_v5.pdf
│   ├── ar_icd11_mental_behavioral_v2023.pdf
│   └── en_icd11_mental_behavioral_v2023.pdf
├── legal/
│   ├── ar_saudi_mental_health_law_v2023.pdf
│   ├── en_saudi_mental_health_law_v2023.pdf
│   ├── ar_medical_practice_regulations_v2023.pdf
│   └── en_medical_practice_regulations_v2023.pdf
├── cultural/
│   ├── ar_islamic_mental_health_guidance_v2023.pdf
│   ├── en_islamic_mental_health_guidance_v2023.pdf
│   ├── ar_najdi_cultural_context_v2023.pdf
│   └── en_najdi_cultural_context_v2023.pdf
└── assessments/
    ├── ar_phq9_assessment_v2023.pdf
    ├── en_phq9_assessment_v2023.pdf
    ├── ar_gad7_assessment_v2023.pdf
    ├── en_gad7_assessment_v2023.pdf
    ├── ar_dass21_assessment_v2023.pdf
    ├── en_dass21_assessment_v2023.pdf
    ├── ar_auditc_assessment_v2023.pdf
    └── en_auditc_assessment_v2023.pdf
```

## File Naming Convention
Format: `<lang>_<source>_<category>_<version>.pdf`

- `lang`: ar (Arabic), en (English)
- `source`: dsm5, icd11, saudi_mental_health_law, etc.
- `category`: clinical, legal, cultural, assessment
- `version`: v2023, v5, etc.

## CSV Metadata Schema
```csv
id,filename,source,category,language,version,upload_date,file_size_mb,chunk_count,last_processed
1,ar_dsm5_clinical_diagnostic_v5.pdf,dsm5,clinical,ar,v5,2024-01-15,45.2,1200,2024-01-15T10:30:00Z
2,en_dsm5_clinical_diagnostic_v5.pdf,dsm5,clinical,en,v5,2024-01-15,42.8,1180,2024-01-15T10:30:00Z
3,ar_saudi_mental_health_law_v2023.pdf,saudi_mental_health_law,legal,ar,v2023,2024-01-15,8.5,200,2024-01-15T10:30:00Z
4,en_saudi_mental_health_law_v2023.pdf,saudi_mental_health_law,legal,en,v2023,2024-01-15,7.2,180,2024-01-15T10:30:00Z
5,ar_islamic_mental_health_guidance_v2023.pdf,islamic_guidance,cultural,ar,v2023,2024-01-15,12.3,350,2024-01-15T10:30:00Z
6,en_islamic_mental_health_guidance_v2023.pdf,islamic_guidance,cultural,en,v2023,2024-01-15,11.8,340,2024-01-15T10:30:00Z
7,ar_phq9_assessment_v2023.pdf,phq9,assessment,ar,v2023,2024-01-15,2.1,50,2024-01-15T10:30:00Z
8,en_phq9_assessment_v2023.pdf,phq9,assessment,en,v2023,2024-01-15,1.9,45,2024-01-15T10:30:00Z
```

## Document Categories
- **Clinical**: DSM-5, ICD-11, diagnostic criteria
- **Legal**: Saudi Mental Health Law, medical practice regulations
- **Cultural**: Islamic guidance, Najdi cultural context
- **Assessments**: PHQ-9, GAD-7, DASS-21, AUDIT-C 