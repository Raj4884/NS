import sys
import os
from datetime import datetime, timedelta
import random

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app import create_app
from app.models.case import Case
from app.models.law import Law

def seed_comprehensive_cases():
    app = create_app()
    with app.app_context():
        # Clear existing cases
        Case.objects.delete()
        
        print("[*] Creating comprehensive case database...")
        
        case_types = ['Civil', 'Criminal', 'Labour', 'Technology', 'Bail', 'Commercial', 'Family', 'Constitutional']
        courts = [
            ('Supreme Court', 'Supreme Court of India'),
            ('High Court', 'Delhi High Court'),
            ('High Court', 'Bombay High Court'),
            ('High Court', 'Karnataka High Court'),
            ('District Court', 'Delhi District Court'),
            ('District Court', 'Mumbai District Court'),
            ('Session Court', 'Patiala House Court'),
            ('District Court', 'Bangalore District Court'),
        ]
        
        stages = ['Pre-trial', 'Trial', 'Appeal', 'Judgment', 'Execution']
        
        sample_titles = [
            "Workers Union vs. Industrial Conglomerate",
            "Global Tech Solutions vs. Local Innovators Pvt Ltd",
            "Amit Shah (Accused) vs. State",
            "State of Maharashtra vs. Rajesh Kumar",
            "Environmental Protection Agency vs. Factory X",
            "Citizens Group vs. Municipal Corporation",
            "Intellectual Property Dispute - Patent Case",
            "Land Dispute - Property Rights",
            "Consumer Protection vs. Service Provider",
            "Matrimonial Dispute - Alimony Case",
            "Criminal Appeal - Section 377",
            "Bail Application - Drug Trafficking",
            "Commercial Dispute - Contract Breach",
            "Constitutional Challenge - Fundamental Rights",
            "Corporate Merger - Regulatory Approval",
            "Taxation Dispute - Income Tax",
            "Employment Dispute - Wrongful Termination",
            "Medical Negligence Case",
            "Securities Fraud Case",
            "Cyber Crime - Data Breach",
        ]
        
        created_cases = []
        
        for i in range(50):  # Create 50 comprehensive cases
            case_type = random.choice(case_types)
            court_type, court_name = random.choice(courts)
            
            case = Case(
                case_number=f"{random.choice(['CRA', 'CS', 'LCA', 'BA', 'WP', 'AP'])}/{random.randint(100, 999)}/{random.randint(2019, 2024)}",
                title=random.choice(sample_titles),
                description=f"Case involving complex legal matters with significant implications. Filing involved multiple parties and important evidence.",
                case_type=case_type,
                court_type=court_type,
                court_name=court_name,
                urgency=random.choice(['Low', 'Medium', 'High', 'Critical']),
                number_of_evidence=random.randint(2, 150),
                hearing_count=random.randint(1, 20),
                stage=random.choice(stages),
                social_sensitivity=random.randint(0, 10),
                filing_date=datetime.utcnow() - timedelta(days=random.randint(15, 800)),
                status=random.choice(['Pending', 'Processed', 'On Hold']),
                priority_score=random.uniform(30, 95),
            )
            case.save()
            created_cases.append(case)
            print(f"[OK] Created case {i+1}: {case.case_number} - {case.title}")
        
        print(f"\n[OK] Successfully created {len(created_cases)} cases!")
        print(f"[*] Total cases in database: {Case.objects.count()}")

if __name__ == "__main__":
    seed_comprehensive_cases()
