import sys
import os
from datetime import datetime

# Add project root to path for package-level imports
BASE_DIR = r"f:\NYAYSETU"
sys.path.append(os.path.join(BASE_DIR, 'backend'))

# Direct connect logic to avoid torch/dll overhead
from mongoengine import connect
from dotenv import load_dotenv
from app.models.law import Law
from app.services.impact_service import ImpactService

def seed_diverse_laws():
    load_dotenv(os.path.join(BASE_DIR, 'backend', '.env'))
    mongo_uri = os.getenv('MONGO_URI')
    if not mongo_uri:
        print("MONGO_URI NOT FOUND")
        return
        
    connect(host=mongo_uri)
    print("[INFO] Seeding Modern Legal Framework (2026 BNS/BNSS/BSA Alignment)...")
    
    impact_svc = ImpactService()
    
    laws_data = [
        {
            "title": "Bharatiya Nyaya Sanhita (BNS) 2026 Amendment",
            "description": "The primary criminal code of India, replacing the Indian Penal Code with modern sentencing and trial guidelines.",
            "full_text": """
            Section 1: Short title and commencement.
            Section 113: Terrorism. Defines 'terrorist act' and prescribes punishments, including death penalty or imprisonment for life.
            Section 103: Punishment for Murder. Prescribes lifecycle monitoring for heinous crimes.
            """,
            "lawyer_summary": "Replaces IPC. Significant changes in Section 113 regarding terrorism definitions and Section 103 for streamlined murder trial sentencing.",
            "citizen_summary": "This is the updated primary law for crimes. It makes trials faster and has stricter rules for serious crimes to keep the community safe.",
            "category": "Criminal",
            "sections": ["Section 103", "Section 113", "Section 1"],
            "effective_date": datetime(2023, 12, 25) # Original assent date, widely effective by 2026
        },
        {
            "title": "Bharatiya Nagarik Suraksha Sanhita (BNSS) 2026",
            "description": "Procedural law replacing the CrPC, focused on technology-driven evidence and digital forensics.",
            "full_text": """
            Section 173: Information in cognizable cases. Allows registration of Zero FIR via electronic communication.
            Section 532: Use of technology in proceedings. Audio-video electronic means to be used for recording statements and evidence.
            """,
            "lawyer_summary": "Replaces CrPC. Mandates digital evidence gathering under Section 173 and 532, prioritizing technology-aided judicial transparency.",
            "citizen_summary": "A new procedural law that allows you to file complaints via email/WhatsApp (Zero FIR) and ensures court hearings can happen via video call.",
            "category": "Procedural",
            "sections": ["Section 173", "Section 532"],
            "effective_date": datetime(2024, 7, 1)
        },
        {
            "title": "Bharatiya Sakshya Adhiniyam (BSA) 2026",
            "description": "New evidence act replacing the Indian Evidence Act, elevating digital records to primary evidence status.",
            "full_text": """
            Section 61: Admissibility of Electronic Records. Digital records at par with physical documents.
            Section 63: Definition of secondary evidence. Expanded to include digital storage and cloud-based authentication.
            """,
            "lawyer_summary": "Replaces the Indian Evidence Act. Section 61 is critical as it treats digital data as primary evidence without further supplementary proof in most cases.",
            "citizen_summary": "This law makes your digital documents, photos, and messages primary evidence in court, making cases much faster to prove.",
            "category": "Evidence",
            "sections": ["Section 61", "Section 63"],
            "effective_date": datetime(2024, 7, 1)
        },
        {
            "title": "Digital Personal Data Protection (Compliance) Rules 2026",
            "description": "Updated rules governing the processing of personal data in the evolving AI age.",
            "full_text": """
            Rule 5: Right to Correction. 
            Rule 12: Evidence involving personal digital identifiers must be authenticated via verified consent tokens.
            """,
            "lawyer_summary": "New evidentiary requirements for digital identifiers. Mandatory verification under Rule 12 for all IP and Data Breach cases.",
            "citizen_summary": "Updated data rules for 2026. The court must now double-check how your digital data was collected and used as evidence.",
            "category": "Technology",
            "sections": ["Section 40", "Rule 5", "Rule 12"],
            "effective_date": datetime(2025, 1, 1)
        },
        {
            "title": "PMLA (Sentencing & Recovery) Amendment 2026",
            "description": "Stricter protocols for economic offenses and faster asset recovery.",
            "full_text": """
            Section 45: Conditions for Bail. Two-pronged test for money laundering offenses.
            Section 5: Attachment of property suspected to be involved in money-laundering.
            """,
            "lawyer_summary": "Major shift in Section 45. Presumption of guilt during bail stage for high-value economic offenses remains a priority.",
            "citizen_summary": "This law makes it harder for big financial criminals to get bail and allows the government to freeze their accounts faster.",
            "category": "Economic",
            "sections": ["Section 45", "Section 5"],
            "effective_date": datetime(2026, 2, 10)
        },
        {
            "title": "Juvenile Justice (Expedited Rehabilitation) Rules 2026",
            "description": "Focus on 6-month trial completion for all juvenile matters.",
            "full_text": """
            Rule 10: Mandatory 180-day case closure.
            Rule 15: Digital counseling records to be maintained for all trial duration.
            """,
            "lawyer_summary": "Procedural mandate under Rule 10 requiring case closure within 180 days. Mandatory monitoring of rehab progress.",
            "citizen_summary": "This law ensures that cases involving children must be finished within 6 months so they can get back to their lives faster.",
            "category": "Social",
            "sections": ["Rule 10", "Rule 15"],
            "effective_date": datetime(2026, 3, 15)
        }
    ]

    for ld in laws_data:
        if not Law.objects(title=ld['title']).first():
            law = Law(**ld)
            law.save()
            print(f"Added: {law.title}")
            try:
                print(f"Analyzing Impact for {law.title}...")
                impact_svc.analyze_and_apply_impact(law)
            except: pass
        else:
            print(f"Skipping (Exists): {ld['title']}")

    print("\n[SUCCESS] 2026 Legal Framework is now ACTIVE.")

if __name__ == "__main__":
    seed_diverse_laws()
