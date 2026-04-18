import os
import sys
from datetime import datetime
from mongoengine import connect
from dotenv import load_dotenv

# Add parent dir to path for imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.models.law import Law
from app.models.case import Case, LawImpact

def seed_impacts():
    load_dotenv()
    mongo_uri = os.getenv('MONGO_URI')
    if not mongo_uri:
        print("❌ MONGO_URI not found in environment!")
        return
    
    connect(host=mongo_uri)
    print(f"✅ Connected to Database")

    # 1. Ensure Statutes Exist with Clean Descriptions
    it_act = Law.objects(title__icontains="Information Technology").first()
    if not it_act:
        it_act = Law(
            title="Information Technology Act, 2026",
            description="The primary law in India dealing with cybercrime and electronic commerce.",
            full_text="An Act to provide legal recognition for transactions carried out by means of electronic data interchange...",
            citizen_summary="This law protects your digital identity and finances. It makes hacking, identity theft, and online fraud serious crimes, ensuring you are safe while using the internet.",
            lawyer_summary="Governs electronic records and digital signatures under Section 3. Categorizes cyber offenses under Sections 66 to 70 including data theft and identity fraud.",
            impact_reasoning="Critical for digital evidence admissibility.",
            category="Cyber Law"
        ).save()
        print(f"⭐ Created Law: {it_act.title}")

    bns_act = Law.objects(title__icontains="Bharatiya Nyaya Sanhita").first()
    if not bns_act:
        bns_act = Law(
            title="Bharatiya Nyaya Sanhita (BNS), 2023",
            description="The primary criminal code of India, replacing the Indian Penal Code.",
            full_text="An Act to consolidate and amend the provisions relating to offences and for matters connected therewith...",
            citizen_summary="This is the main rulebook for criminal justice. it defines crimes and punishments, focusing on protecting individuals and maintaining public order in modern India.",
            lawyer_summary="Replaces the IPC with modernized definitions of organized crime and terrorism. Standardizes punishments for repeat offenders and community service.",
            impact_reasoning="Primary penal framework for all criminal matters.",
            category="Criminal Law"
        ).save()
        print(f"⭐ Created Law: {bns_act.title}")

    # 2. Reset existing links for a clean demo
    it_act.affecting_cases = []
    bns_act.affecting_cases = []
    
    # 3. Target and Link Cases
    print("🔍 Searching for target cases...")
    
    # IT Act Target: Technology/Cyber cases
    tech_cases = Case.objects(title__icontains="Technology").limit(10)
    for c in tech_cases:
        reasoning = "This case involves unauthorized access to electronic systems, which falls directly under Section 66 (Hacking) of the IT Act. The digital evidence gathered is subject to the security standards defined in this statute."
        
        # Add Impact Report to Case
        impact = LawImpact(
            law_id=str(it_act.id),
            precedent_title=it_act.title,
            impact_explanation=reasoning,
            impact_level="High"
        )
        
        # Avoid duplicate reports
        c.impact_reports = [r for r in (c.impact_reports or []) if r.precedent_title != it_act.title]
        c.impact_reports.append(impact)
        c.save()
        
        # Add Case to Law
        it_act.affecting_cases.append(str(c.id))
        print(f"🔗 Linked IT Act to Case: {c.case_number} ({c.title})")

    # BNS Target: Criminal cases
    criminal_cases = Case.objects(title__icontains="Criminal").limit(10)
    for c in criminal_cases:
        reasoning = "The alleged offense is now governed by the updated procedural and penal sections of the BNS. Transitioning from IPC to BNS ensures that the sentencing guidelines are aligned with the 2023 reforms."
        
        # Add Impact Report to Case
        impact = LawImpact(
            law_id=str(bns_act.id),
            precedent_title=bns_act.title,
            impact_explanation=reasoning,
            impact_level="High"
        )
        
        # Avoid duplicate reports
        c.impact_reports = [r for r in (c.impact_reports or []) if r.precedent_title != bns_act.title]
        c.impact_reports.append(impact)
        c.save()
        
        # Add Case to Law
        bns_act.affecting_cases.append(str(c.id))
        print(f"🔗 Linked BNS to Case: {c.case_number} ({c.title})")

    # 4. Final Save Statutes
    it_act.affected_count = len(it_act.affecting_cases)
    it_act.save()
    bns_act.affected_count = len(bns_act.affecting_cases)
    bns_act.save()

    print(f"\n✅ Seeding Complete!")
    print(f"📈 IT Act: {it_act.affected_count} cases linked")
    print(f"📈 BNS: {bns_act.affected_count} cases linked")

if __name__ == "__main__":
    seed_impacts()
